from dataclasses import replace
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

from logos import compile_and_execute, create_world, step, step_runtime
from logos.runtime.repository import SCHEMA_VERSION, load, save
from logos.runtime.state import RuntimeState


ROOT = Path(__file__).resolve().parents[1]


class VeilSimulationTests(unittest.TestCase):
    def test_veil_defaults_preserve_prior_fixtures(self) -> None:
        result = step(create_world())
        domain = result.world.domain("domain.001")
        self.assertEqual(domain.veil_clarity, Decimal("1.000000"))
        self.assertEqual(result.events[0].veil_delivery, Decimal("0.000000"))
        self.assertEqual(result.events[0].veil_clarity, Decimal("1.000000"))
        self.assertEqual(domain.firmament.pressure, Decimal("105.320000"))

    def test_a45_obscured_fixture_blocks_non_veil_witness(self) -> None:
        result = compile_and_execute(
            "INSPECT WITNESS(domain.001.firmament.pressure);",
            create_world("veil-obscured"),
        )
        self.assertFalse(result.success)
        self.assertEqual(result.diagnostics[0].code, "E_OBSCURED")
        self.assertEqual(result.observations, ())

    def test_a46_energy_recovery_crosses_exact_clarity_threshold(self) -> None:
        blocked = compile_and_execute(
            "CHANNEL 2 EU/tick TO domain.001.veil.allocation;"
            "INSPECT WITNESS(domain.001.firmament.pressure);",
            create_world("veil-obscured"),
        )
        restored = compile_and_execute(
            "CHANNEL 3 EU/tick TO domain.001.veil.allocation;"
            "INSPECT WITNESS(domain.001.firmament.pressure);",
            create_world("veil-obscured"),
        )
        self.assertEqual(blocked.diagnostics[0].code, "E_OBSCURED")
        self.assertTrue(restored.success)
        self.assertEqual(
            restored.world.domain("domain.001").veil_clarity,
            Decimal("0.500000"),
        )
        self.assertEqual(
            restored.observations[0].value, Decimal("106.000000")
        )

    def test_a47_online_flags_and_veil_telemetry_remain_readable(self) -> None:
        result = compile_and_execute(
            "INSPECT WITNESS(domain.001.firmament.online);"
            "INSPECT WITNESS(domain.001.veil.interference);"
            "INSPECT WITNESS(domain.001.veil.clarity);"
            "INSPECT WITNESS(domain.001.veil.online);",
            create_world("veil-obscured"),
        )
        self.assertTrue(result.success)
        self.assertEqual(
            [item.value for item in result.observations],
            [True, Decimal("0.8"), Decimal("0.2"), True],
        )

    def test_recall_is_not_obscured(self) -> None:
        result = compile_and_execute(
            "INSPECT RECALL(epoch.714, domain.001.firmament.pressure);",
            create_world("veil-obscured"),
        )
        self.assertTrue(result.success)
        self.assertEqual(result.observations[0].value, Decimal("101.000000"))

    def test_a48_veil_participates_in_energy_scaling(self) -> None:
        base = create_world("scarcity")
        domain = base.domain("domain.001")
        requested = replace(
            base,
            domains=(
                replace(
                    domain,
                    veil=replace(domain.veil, allocation=Decimal("20")),
                ),
                *base.domains[1:],
            ),
        )
        event = step(requested).events[0]
        self.assertEqual(event.firmament_delivery, Decimal("12.000000"))
        self.assertEqual(event.deep_delivery, Decimal("12.000000"))
        self.assertEqual(event.veil_delivery, Decimal("8.000000"))
        self.assertEqual(event.total_delivery, Decimal("32.000000"))

    def test_a49_offline_veil_cannot_be_controlled_and_has_zero_clarity(self) -> None:
        base = create_world()
        domain = base.domain("domain.001")
        offline = replace(
            base,
            domains=(
                replace(
                    domain,
                    veil=replace(domain.veil, online=False),
                ),
                *base.domains[1:],
            ),
        )
        read = compile_and_execute(
            "INSPECT WITNESS(domain.001.firmament.pressure);",
            offline,
        )
        status = compile_and_execute(
            "INSPECT WITNESS(domain.001.veil.online);",
            offline,
        )
        control = compile_and_execute(
            "CHANNEL 3 EU/tick TO domain.001.veil.allocation;",
            offline,
        )
        self.assertEqual(read.diagnostics[0].code, "E_OBSCURED")
        self.assertTrue(status.success)
        self.assertFalse(status.observations[0].value)
        self.assertEqual(control.diagnostics[0].code, "E_OFFLINE")

    def test_obscured_job_fails_without_partial_writes(self) -> None:
        registered = compile_and_execute(
            "SUSTAIN read_before_write EVERY 1 tick FOR 2 tick { "
            "WHEN WITNESS(domain.001.firmament.pressure) >= 0 kPa { "
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation; }; };",
            create_world("veil-obscured"),
        )
        stepped = step_runtime(registered.world, registered.jobs)
        self.assertEqual(stepped.diagnostics[0].diagnostic.code, "E_OBSCURED")
        self.assertEqual(
            stepped.world.domain("domain.001").firmament.allocation,
            Decimal("30.000000"),
        )

    def test_a50_current_schema_round_trip_preserves_veil(self) -> None:
        result = compile_and_execute(
            (ROOT / "examples/12_veil.logos").read_text(),
            create_world("veil-obscured"),
        )
        state = RuntimeState(result.world)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "world.json"
            save(path, state)
            restored = load(path)
        self.assertEqual(SCHEMA_VERSION, 7)
        self.assertEqual(restored.world, state.world)
        self.assertEqual(
            restored.world.domain("domain.001").veil_clarity,
            Decimal("0.500000"),
        )


if __name__ == "__main__":
    unittest.main()
