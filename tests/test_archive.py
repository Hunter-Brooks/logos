from dataclasses import replace
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

from logos import compile_and_execute, create_world, step, step_runtime
from logos import ArchiveState
from logos.runtime.repository import SCHEMA_VERSION, load, save
from logos.runtime.state import RuntimeState


ROOT = Path(__file__).resolve().parents[1]


class ArchiveSimulationTests(unittest.TestCase):
    def test_archive_defaults_preserve_recall_and_physical_fixture(self) -> None:
        recalled = compile_and_execute(
            "INSPECT RECALL(epoch.714, domain.001.firmament.pressure);",
            create_world(),
        )
        tick = step(create_world())
        self.assertTrue(recalled.success)
        self.assertEqual(recalled.observations[0].value, Decimal("101.000000"))
        self.assertEqual(
            tick.world.domain("domain.001").archive_availability,
            Decimal("1.000000"),
        )
        self.assertEqual(tick.events[0].archive_delivery, Decimal("0"))
        self.assertEqual(
            tick.world.domain("domain.001").firmament.pressure,
            Decimal("105.320000"),
        )

    def test_a57_archive_energy_reaches_availability_threshold(self) -> None:
        without = compile_and_execute(
            "INSPECT RECALL(epoch.714, domain.001.firmament.pressure);",
            create_world("archive-degraded"),
        )
        with_recovery = compile_and_execute(
            "CHANNEL 3 EU/tick TO domain.001.archive.allocation;"
            "INSPECT WITNESS(domain.001.archive.available);",
            create_world("archive-degraded"),
        )
        self.assertEqual(without.diagnostics[0].code, "E_REFERENCE")
        self.assertTrue(with_recovery.success)
        self.assertEqual(
            with_recovery.world.domain("domain.001").archive_availability,
            Decimal("0.500000"),
        )
        self.assertEqual(
            with_recovery.observations[0].value, Decimal("0.500000")
        )

    def test_a58_energy_cannot_repair_corrupt_record(self) -> None:
        result = compile_and_execute(
            "CHANNEL 3 EU/tick TO domain.001.archive.allocation;"
            "INSPECT RECALL(epoch.714, domain.001.firmament.pressure);",
            create_world("archive-degraded"),
        )
        self.assertFalse(result.success)
        self.assertEqual(result.diagnostics[0].code, "E_REFERENCE")
        self.assertIn("integrity", result.diagnostics[0].message)

    def test_recall_succeeds_after_node_energy_when_record_is_intact(self) -> None:
        base = create_world("archive-degraded")
        references = tuple(
            replace(reference, integrity=Decimal("1"))
            if reference.domain_id == "domain.001"
            else reference
            for reference in base.references
        )
        restored_record = replace(base, references=references)
        result = compile_and_execute(
            "CHANNEL 3 EU/tick TO domain.001.archive.allocation;"
            "INSPECT RECALL(epoch.714, domain.001.firmament.pressure);",
            restored_record,
        )
        self.assertTrue(result.success)
        self.assertEqual(result.observations[0].value, Decimal("101.000000"))

    def test_a59_offline_archive_fails_recall_but_online_flag_is_readable(self) -> None:
        base = create_world()
        domain = base.domain("domain.001")
        offline = replace(
            base,
            domains=(
                replace(
                    domain,
                    archive=replace(domain.archive, online=False),
                ),
                *base.domains[1:],
            ),
        )
        recall = compile_and_execute(
            "INSPECT RECALL(epoch.714, domain.001.firmament.pressure);",
            offline,
        )
        status = compile_and_execute(
            "INSPECT WITNESS(domain.001.archive.online);",
            offline,
        )
        control = compile_and_execute(
            "CHANNEL 1 EU/tick TO domain.001.archive.allocation;",
            offline,
        )
        self.assertEqual(recall.diagnostics[0].code, "E_OFFLINE")
        self.assertTrue(status.success)
        self.assertFalse(status.observations[0].value)
        self.assertEqual(control.diagnostics[0].code, "E_OFFLINE")

    def test_a60_archive_participates_in_energy_scaling(self) -> None:
        base = create_world("scarcity")
        domain = base.domain("domain.001")
        requested = replace(
            base,
            domains=(
                replace(
                    domain,
                    archive=replace(domain.archive, allocation=Decimal("20")),
                ),
                *base.domains[1:],
            ),
        )
        event = step(requested).events[0]
        self.assertEqual(event.firmament_delivery, Decimal("12.000000"))
        self.assertEqual(event.deep_delivery, Decimal("12.000000"))
        self.assertEqual(event.archive_delivery, Decimal("8.000000"))
        self.assertEqual(event.total_delivery, Decimal("32.000000"))

    def test_a61_missing_field_and_capacity_are_explicit(self) -> None:
        base = create_world()
        references = tuple(
            replace(reference, fields=frozenset(("temperature", "stress")))
            if reference.domain_id == "domain.001"
            else reference
            for reference in base.references
        )
        missing_field = replace(base, references=references)
        result = compile_and_execute(
            "INSPECT RECALL(epoch.714, domain.001.firmament.pressure);",
            missing_field,
        )
        self.assertEqual(result.diagnostics[0].code, "E_REFERENCE")
        self.assertIn("field", result.diagnostics[0].message)

        with self.assertRaises(ValueError):
            ArchiveState(Decimal("0"), Decimal("1"), 2)

    def test_archive_capacity_rejects_excess_records(self) -> None:
        base = create_world()
        references = base.references + tuple(
            replace(base.references[0], epoch_id=f"epoch.80{index}")
            for index in range(3)
        )
        with self.assertRaises(ValueError):
            replace(base, references=references)

    def test_a62_current_schema_preserves_archive_and_job(self) -> None:
        result = compile_and_execute(
            (ROOT / "examples/14_archive.logos").read_text(),
            create_world("archive-degraded"),
        )
        registered = compile_and_execute(
            "SUSTAIN index EVERY 1 tick FOR 2 tick { "
            "CHANNEL 3 EU/tick TO domain.001.archive.allocation; };",
            result.world,
        )
        state = RuntimeState(registered.world, registered.jobs)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "world.json"
            save(path, state)
            restored = load(path)
        self.assertEqual(SCHEMA_VERSION, 7)
        self.assertEqual(restored.world, state.world)
        self.assertEqual(restored.jobs, state.jobs)
        self.assertEqual(
            restored.world.references[0].integrity, Decimal("0.400000")
        )


if __name__ == "__main__":
    unittest.main()
