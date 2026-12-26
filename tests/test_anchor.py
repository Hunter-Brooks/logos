from dataclasses import replace
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

from logos import compile_and_execute, create_world, step
from logos.runtime.repository import SCHEMA_VERSION, load, save
from logos.runtime.state import RuntimeState


ROOT = Path(__file__).resolve().parents[1]


class AnchorSimulationTests(unittest.TestCase):
    def test_anchor_defaults_preserve_base_fixtures(self) -> None:
        result = step(create_world())
        domain = result.world.domain("domain.001")
        self.assertEqual(result.events[0].anchor_delivery, Decimal("0"))
        self.assertEqual(result.events[0].anchor_correction, Decimal("0"))
        self.assertEqual(domain.anchor.displacement, Decimal("0.000000"))
        self.assertEqual(domain.firmament.pressure, Decimal("105.320000"))
        self.assertEqual(domain.firmament.temperature, Decimal("289.995000"))
        self.assertEqual(domain.deep.stress, Decimal("29.550000"))

    def test_a39_drift_fixture_accumulates_exact_load(self) -> None:
        result = step(create_world("anchor-drift"))
        event = result.events[0]
        domain = result.world.domain("domain.001")
        self.assertEqual(domain.anchor.displacement, Decimal("4.000000"))
        self.assertEqual(event.anchor_delivery, Decimal("0.000000"))
        self.assertEqual(event.anchor_correction, Decimal("0.000000"))
        self.assertEqual(domain.deep.stress, Decimal("29.550000"))

    def test_a40_allocated_correction_restores_displacement_toward_zero(self) -> None:
        result = compile_and_execute(
            "CHANNEL 2 EU/tick TO domain.001.anchor.allocation;",
            create_world("anchor-drift"),
        )
        before = result.world.domain("domain.001")
        self.assertEqual(before.anchor_correction, Decimal("4.000000"))
        ticked = step(result.world)
        after = ticked.world.domain("domain.001")
        self.assertEqual(ticked.events[0].anchor_delivery, Decimal("2"))
        self.assertEqual(ticked.events[0].anchor_correction, Decimal("4"))
        self.assertEqual(after.anchor.displacement, Decimal("0.000000"))
        self.assertEqual(after.deep.stress, Decimal("29.550000"))

    def test_a41_anchor_competes_for_scarcity_supply(self) -> None:
        base = create_world("scarcity")
        domain = base.domain("domain.001")
        requested = replace(
            base,
            domains=(
                replace(
                    domain,
                    anchor=replace(domain.anchor, allocation=Decimal("20")),
                ),
                *base.domains[1:],
            ),
        )
        event = step(requested).events[0]
        self.assertEqual(event.firmament_delivery, Decimal("12.000000"))
        self.assertEqual(event.deep_delivery, Decimal("12.000000"))
        self.assertEqual(event.anchor_delivery, Decimal("8.000000"))
        self.assertEqual(event.total_delivery, Decimal("32.000000"))

    def test_a42_offline_anchor_has_no_control_or_correction_but_load_advances(self) -> None:
        base = create_world("anchor-drift")
        domain = base.domain("domain.001")
        offline = replace(
            base,
            domains=(
                replace(
                    domain,
                    anchor=replace(
                        domain.anchor,
                        allocation=Decimal("2"),
                        online=False,
                    ),
                ),
                *base.domains[1:],
            ),
        )
        online_status = compile_and_execute(
            "INSPECT WITNESS(domain.001.anchor.online);",
            offline,
        )
        hidden = compile_and_execute(
            "INSPECT WITNESS(domain.001.anchor.displacement);",
            offline,
        )
        blocked = compile_and_execute(
            "CHANNEL 1 EU/tick TO domain.001.anchor.allocation;",
            offline,
        )
        stepped = step(offline)
        self.assertTrue(online_status.success)
        self.assertFalse(online_status.observations[0].value)
        self.assertEqual(hidden.diagnostics[0].code, "E_OFFLINE")
        self.assertEqual(blocked.diagnostics[0].code, "E_OFFLINE")
        self.assertEqual(stepped.events[0].anchor_delivery, Decimal("0"))
        self.assertEqual(stepped.events[0].anchor_correction, Decimal("0"))
        self.assertEqual(
            stepped.world.domain("domain.001").anchor.displacement,
            Decimal("4.000000"),
        )

    def test_displacement_couples_into_later_stress(self) -> None:
        drifting = step(create_world("anchor-drift")).world
        second = step(drifting)
        self.assertEqual(
            second.world.domain("domain.001").anchor.displacement,
            Decimal("8.000000"),
        )
        self.assertEqual(
            second.world.domain("domain.001").deep.stress,
            Decimal("29.126400"),
        )

    def test_displacement_is_bounded_and_bidirectional(self) -> None:
        base = create_world()
        domain = base.domain("domain.001")
        upper = replace(
            base,
            domains=(
                replace(
                    domain,
                    anchor=replace(
                        domain.anchor,
                        displacement=Decimal("99"),
                        load=Decimal("4"),
                    ),
                ),
                *base.domains[1:],
            ),
        )
        lower = replace(
            base,
            domains=(
                replace(
                    domain,
                    anchor=replace(
                        domain.anchor,
                        displacement=Decimal("-99"),
                        load=Decimal("-4"),
                    ),
                ),
                *base.domains[1:],
            ),
        )
        self.assertEqual(
            step(upper).world.domain("domain.001").anchor.displacement,
            Decimal("100.000000"),
        )
        self.assertEqual(
            step(lower).world.domain("domain.001").anchor.displacement,
            Decimal("-100.000000"),
        )

    def test_a43_gu_units_paths_and_channel_type(self) -> None:
        valid = compile_and_execute(
            "INSPECT 2 GU; INSPECT 3 GU/tick;"
            "INSPECT WITNESS(domain.001.anchor.displacement);"
            "INSPECT WITNESS(domain.001.anchor.correction);",
            create_world("anchor-drift"),
        )
        invalid = compile_and_execute(
            "CHANNEL 2 GU/tick TO domain.001.anchor.allocation;",
            create_world(),
        )
        self.assertTrue(valid.success)
        self.assertEqual(
            [item.unit for item in valid.observations],
            ["GU", "GU/tick", "GU", "GU/tick"],
        )
        self.assertEqual(invalid.diagnostics[0].code, "E_UNIT")

    def test_a44_current_schema_persists_anchor_state(self) -> None:
        result = compile_and_execute(
            (ROOT / "examples/11_anchor.logos").read_text(),
            create_world("anchor-drift"),
        )
        state = RuntimeState(result.world)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "world.json"
            save(path, state)
            restored = load(path)
        self.assertEqual(SCHEMA_VERSION, 7)
        self.assertEqual(restored.world, state.world)
        self.assertEqual(
            restored.world.domain("domain.001").anchor.displacement,
            Decimal("0.000000"),
        )
        self.assertEqual(
            restored.world.domain("domain.001").anchor.load,
            Decimal("4.000000"),
        )

    def test_anchor_job_round_trip_remains_executable(self) -> None:
        registered = compile_and_execute(
            "SUSTAIN hold EVERY 1 tick FOR 2 tick { "
            "CHANNEL 2 EU/tick TO domain.001.anchor.allocation; };",
            create_world("anchor-drift"),
        )
        state = RuntimeState(registered.world, registered.jobs)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "world.json"
            save(path, state)
            restored = load(path)
        self.assertEqual(restored.jobs[0].body, state.jobs[0].body)
        self.assertEqual(restored.jobs[0].job_id, "hold")


if __name__ == "__main__":
    unittest.main()
