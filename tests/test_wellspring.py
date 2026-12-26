from dataclasses import replace
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

from logos import compile_and_execute, create_world, step
from logos.runtime.repository import SCHEMA_VERSION, load, save
from logos.runtime.state import RuntimeState


ROOT = Path(__file__).resolve().parents[1]


class WellspringSimulationTests(unittest.TestCase):
    def test_wellspring_defaults_preserve_phase_one_exact_fixture(self) -> None:
        result = step(create_world())
        domain = result.world.domain("domain.001")
        self.assertEqual(result.events[0].wellspring_delivery, Decimal("0"))
        self.assertEqual(result.events[0].wellspring_flow, Decimal("0"))
        self.assertEqual(domain.firmament.pressure, Decimal("105.320000"))
        self.assertEqual(domain.firmament.temperature, Decimal("289.995000"))
        self.assertEqual(domain.deep.stress, Decimal("29.550000"))
        self.assertEqual(domain.wellspring.reserve, Decimal("504.000000"))

    def test_a33_exact_delivery_flow_and_reserve_accounting(self) -> None:
        result = compile_and_execute(
            "CHANNEL 10 EU/tick TO domain.001.wellspring.allocation;",
            create_world(),
        )
        before = result.world.domain("domain.001")
        self.assertEqual(before.wellspring_flow, Decimal("20.000000"))
        tick = step(result.world)
        after = tick.world.domain("domain.001")
        self.assertEqual(tick.events[0].wellspring_delivery, Decimal("10"))
        self.assertEqual(tick.events[0].wellspring_flow, Decimal("20"))
        self.assertEqual(after.wellspring.reserve, Decimal("484.000000"))
        self.assertEqual(after.firmament.temperature, Decimal("289.895000"))
        self.assertEqual(after.deep.stress, Decimal("29.250000"))

    def test_a34_flow_lowers_temperature_and_stress_without_named_spell(self) -> None:
        base = step(create_world()).world.domain("domain.001")
        controlled = compile_and_execute(
            "CHANNEL 10 EU/tick TO domain.001.wellspring.allocation;",
            create_world(),
        )
        pumped = step(controlled.world).world.domain("domain.001")
        self.assertLess(pumped.firmament.temperature, base.firmament.temperature)
        self.assertLess(pumped.deep.stress, base.deep.stress)
        self.assertEqual(pumped.firmament.pressure, base.firmament.pressure)

    def test_a35_wellspring_participates_in_energy_scaling(self) -> None:
        base = create_world("scarcity")
        domain = base.domain("domain.001")
        source = replace(
            base,
            domains=(
                replace(
                    domain,
                    wellspring=replace(
                        domain.wellspring, allocation=Decimal("20")
                    ),
                ),
                *base.domains[1:],
            ),
        )
        event = step(source).events[0]
        self.assertEqual(event.firmament_delivery, Decimal("12.000000"))
        self.assertEqual(event.deep_delivery, Decimal("12.000000"))
        self.assertEqual(event.wellspring_delivery, Decimal("8.000000"))
        self.assertEqual(event.total_delivery, Decimal("32.000000"))
        self.assertEqual(event.wellspring_flow, Decimal("16.000000"))

    def test_wellspring_capacity_competes_with_existing_consumers(self) -> None:
        allowed = compile_and_execute(
            "CHANNEL 12 EU/tick TO domain.001.wellspring.allocation;",
            create_world(),
        )
        rejected = compile_and_execute(
            "CHANNEL 13 EU/tick TO domain.001.wellspring.allocation;",
            create_world(),
        )
        self.assertTrue(allowed.success)
        self.assertEqual(rejected.diagnostics[0].code, "E_CAPACITY")

    def test_a36_offline_wellspring_has_no_flow_or_control_but_recharges(self) -> None:
        base = create_world()
        domain = base.domain("domain.001")
        offline = replace(
            base,
            domains=(
                replace(
                    domain,
                    wellspring=replace(
                        domain.wellspring,
                        allocation=Decimal("10"),
                        online=False,
                    ),
                ),
                *base.domains[1:],
            ),
        )
        observed = compile_and_execute(
            "INSPECT WITNESS(domain.001.wellspring.online);",
            offline,
        )
        blocked = compile_and_execute(
            "CHANNEL 5 EU/tick TO domain.001.wellspring.allocation;",
            offline,
        )
        hidden = compile_and_execute(
            "INSPECT WITNESS(domain.001.wellspring.reserve);",
            offline,
        )
        ticked = step(offline)
        self.assertTrue(observed.success)
        self.assertFalse(observed.observations[0].value)
        self.assertEqual(blocked.diagnostics[0].code, "E_OFFLINE")
        self.assertEqual(hidden.diagnostics[0].code, "E_OFFLINE")
        self.assertEqual(ticked.events[0].wellspring_delivery, Decimal("0"))
        self.assertEqual(ticked.events[0].wellspring_flow, Decimal("0"))
        self.assertEqual(
            ticked.world.domain("domain.001").wellspring.reserve,
            Decimal("504.000000"),
        )

    def test_depleted_reserve_limits_flow_and_never_goes_negative(self) -> None:
        base = create_world()
        domain = base.domain("domain.001")
        depleted = replace(
            base,
            domains=(
                replace(
                    domain,
                    wellspring=replace(
                        domain.wellspring,
                        allocation=Decimal("10"),
                        reserve=Decimal("0"),
                        recharge=Decimal("4"),
                    ),
                ),
                *base.domains[1:],
            ),
        )
        result = step(depleted)
        self.assertEqual(result.events[0].wellspring_flow, Decimal("4.000000"))
        self.assertEqual(
            result.world.domain("domain.001").wellspring.reserve,
            Decimal("0.000000"),
        )

    def test_reserve_remains_bounded_over_long_run(self) -> None:
        world = create_world()
        for _ in range(1000):
            world = step(world).world
        for domain in world.domains:
            self.assertGreaterEqual(domain.wellspring.reserve, Decimal("0"))
            self.assertLessEqual(domain.wellspring.reserve, Decimal("1000"))

    def test_a37_unit_and_path_validation_for_wellspring(self) -> None:
        valid = compile_and_execute(
            "INSPECT 5 WU; INSPECT 2 WU/tick;"
            "INSPECT WITNESS(domain.001.wellspring.reserve);"
            "INSPECT WITNESS(domain.001.wellspring.flow);",
            create_world(),
        )
        invalid = compile_and_execute(
            "CHANNEL 5 WU/tick TO domain.001.wellspring.allocation;",
            create_world(),
        )
        self.assertTrue(valid.success)
        self.assertEqual(
            [item.unit for item in valid.observations],
            ["WU", "WU/tick", "WU", "WU/tick"],
        )
        self.assertEqual(invalid.diagnostics[0].code, "E_UNIT")

    def test_a38_current_schema_persists_wellspring_state(self) -> None:
        result = compile_and_execute(
            (ROOT / "examples/10_wellspring.logos").read_text(),
            create_world(),
        )
        state = RuntimeState(result.world)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "world.json"
            save(path, state)
            restored = load(path)
        self.assertEqual(SCHEMA_VERSION, 7)
        self.assertEqual(restored.world, state.world)
        self.assertEqual(
            restored.world.domain("domain.001").wellspring.allocation,
            Decimal("10.000000"),
        )

    def test_wellspring_job_round_trip_remains_executable(self) -> None:
        registered = compile_and_execute(
            "SUSTAIN water EVERY 1 tick FOR 2 tick { "
            "CHANNEL 10 EU/tick TO domain.001.wellspring.allocation; };",
            create_world(),
        )
        state = RuntimeState(registered.world, registered.jobs)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "world.json"
            save(path, state)
            restored = load(path)
        self.assertEqual(restored.jobs[0].body, state.jobs[0].body)
        self.assertEqual(restored.jobs[0].job_id, "water")


if __name__ == "__main__":
    unittest.main()
