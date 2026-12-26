from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from logos import (
    compile_and_execute,
    create_world,
    step_runtime,
)
from logos.diagnostics import DiagnosticError
from logos.runtime.authority import ACTORS
from logos.runtime.repository import (
    MAX_SNAPSHOT_BYTES,
    encode_snapshot,
    load,
    save,
)
from logos.runtime.state import RuntimeState


ROOT = Path(__file__).resolve().parents[1]


class PersistenceTests(unittest.TestCase):
    def test_a26_job_round_trip_matches_uninterrupted_step(self) -> None:
        registered = compile_and_execute(
            "SUSTAIN x EVERY 2 tick FOR 5 tick { "
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation; };",
            create_world(),
        )
        state = RuntimeState(registered.world, registered.jobs)
        direct = step_runtime(state.world, state.jobs, 5, state.actors)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "world.json"
            save(path, state)
            restored = load(path)
            resumed = step_runtime(
                restored.world, restored.jobs, 5, restored.actors
            )
        self.assertEqual(
            direct.world.canonical_bytes(), resumed.world.canonical_bytes()
        )
        self.assertEqual(direct.events, resumed.events)
        self.assertEqual(direct.jobs, resumed.jobs)

    def test_canonical_round_trip_preserves_ir_and_captured_bindings(self) -> None:
        result = compile_and_execute(
            "LET expected = WITNESS(domain.001.firmament.pressure);"
            "SUSTAIN x EVERY 1 tick FOR 3 tick { "
            "WHEN WITNESS(domain.001.firmament.pressure) <= expected { "
            "INSPECT expected; }; };",
            create_world(),
        )
        state = RuntimeState(result.world, result.jobs)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "world.json"
            save(path, state)
            first = path.read_bytes()
            restored = load(path)
            save(path, restored)
            second = path.read_bytes()
        self.assertEqual(first, second)
        self.assertEqual(restored.world, state.world)
        self.assertEqual(restored.jobs, state.jobs)

    def test_a29_rejects_version_unknown_ir_corrupt_and_oversized_files(self) -> None:
        state = RuntimeState(create_world())
        valid = encode_snapshot(state)
        bad_version = dict(valid)
        bad_version["schema_version"] = 999
        old_version = dict(valid)
        old_version["schema_version"] = 1
        previous_version = dict(valid)
        previous_version["schema_version"] = 2
        anchor_version = dict(valid)
        anchor_version["schema_version"] = 3
        veil_version = dict(valid)
        veil_version["schema_version"] = 4
        choir_version = dict(valid)
        choir_version["schema_version"] = 5
        archive_version = dict(valid)
        archive_version["schema_version"] = 6
        corrupt = b"{not-json"
        unknown_ir = json.dumps(
            {
                **valid,
                "jobs": [
                    {
                        "job_id": "x",
                        "owner": "caretaker",
                        "priority": 10,
                        "every": 1,
                        "registered_tick": 0,
                        "expires_tick": 1,
                        "body": [
                            {
                                "kind": "HostExec",
                                "span": [0, 0, 1, 1, 1, 1],
                            }
                        ],
                        "guard": None,
                        "bindings": {},
                    }
                ],
            }
        ).encode()
        cases = (
            json.dumps(bad_version).encode(),
            json.dumps(old_version).encode(),
            json.dumps(previous_version).encode(),
            json.dumps(anchor_version).encode(),
            json.dumps(veil_version).encode(),
            json.dumps(choir_version).encode(),
            json.dumps(archive_version).encode(),
            corrupt,
            unknown_ir,
            b"x" * (MAX_SNAPSHOT_BYTES + 1),
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "world.json"
            for content in cases:
                with self.subTest(size=len(content)):
                    path.write_bytes(content)
                    with self.assertRaises(DiagnosticError) as caught:
                        load(path)
                    self.assertEqual(caught.exception.diagnostics[0].code, "E_STORAGE")

    def test_atomic_save_failure_preserves_previous_snapshot(self) -> None:
        state = RuntimeState(create_world())
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "world.json"
            path.write_text("prior", encoding="utf-8")
            with patch("logos.runtime.repository.os.replace", side_effect=OSError("denied")):
                with self.assertRaises(DiagnosticError):
                    save(path, state)
            self.assertEqual(path.read_text(encoding="utf-8"), "prior")
            self.assertFalse(path.with_name(path.name + ".tmp").exists())

    def test_revoked_owner_round_trips_and_remains_due(self) -> None:
        result = compile_and_execute(
            "SUSTAIN x EVERY 1 tick FOR 2 tick { "
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation; };",
            create_world(),
        )
        revoked = dict(ACTORS)
        revoked.pop("caretaker")
        state = RuntimeState(result.world, result.jobs, revoked)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "world.json"
            save(path, state)
            restored = load(path)
            stepped = step_runtime(restored.world, restored.jobs, actors=restored.actors)
        self.assertEqual(stepped.diagnostics[0].diagnostic.code, "E_AUTH")
        self.assertEqual(len(stepped.jobs), 1)


class CliIntegrationTests(unittest.TestCase):
    def run_cli(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "logos", *arguments],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_a30_documented_init_help_check_run_step_status_workflow(self) -> None:
        help_result = self.run_cli("--help")
        self.assertEqual(help_result.returncode, 0)
        self.assertIn("init", help_result.stdout)
        with tempfile.TemporaryDirectory() as directory:
            world = Path(directory) / "world.json"
            initialized = self.run_cli(
                "init", "--world", str(world), "--json"
            )
            checked = self.run_cli(
                "check",
                str(ROOT / "examples/03_reconcile.logos"),
                "--world",
                str(world),
                "--json",
            )
            executed = self.run_cli(
                "run",
                str(ROOT / "examples/03_reconcile.logos"),
                "--world",
                str(world),
                "--json",
            )
            stepped = self.run_cli(
                "step", "5", "--world", str(world), "--json"
            )
            status = self.run_cli(
                "status", "--world", str(world), "--json"
            )
            duplicate = self.run_cli(
                "init", "--world", str(world), "--json"
            )
        self.assertTrue(all(item.returncode == 0 for item in (initialized, checked, executed, stepped, status)))
        self.assertEqual(json.loads(initialized.stdout)["tick"], 0)
        self.assertTrue(json.loads(executed.stdout)["success"])
        self.assertEqual(json.loads(stepped.stdout)["tick"], 5)
        self.assertEqual(len(json.loads(status.stdout)["domains"]), 3)
        self.assertEqual(duplicate.returncode, 1)

    def test_a31_json_envelope_and_exit_codes_are_stable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            world = Path(directory) / "world.json"
            self.run_cli("init", "--world", str(world))
            invalid = self.run_cli(
                "run",
                str(ROOT / "examples/07_invalid_units.logos"),
                "--world",
                str(world),
                "--json",
            )
            payload = json.loads(invalid.stdout)
            self.assertEqual(invalid.returncode, 2)
            self.assertEqual(invalid.stderr, "")
            self.assertEqual(
                set(payload),
                {"success", "tick", "events", "errors", "observations"},
            )
            self.assertEqual(payload["errors"][0]["code"], "E_UNIT")

    def test_cli_persists_prior_success_when_later_action_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            world = Path(directory) / "world.json"
            source = Path(directory) / "partial.logos"
            self.run_cli("init", "--world", str(world))
            source.write_text(
                "CHANNEL 40 EU/tick TO domain.001.firmament.allocation;"
                "CHANNEL 50 EU/tick TO domain.001.firmament.allocation;",
                encoding="utf-8",
            )
            result = self.run_cli(
                "run", str(source), "--world", str(world), "--json"
            )
            state = load(world)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(
            state.world.domain("domain.001").firmament.allocation,
            Decimal("40.000000"),
        )


class EmergenceTests(unittest.TestCase):
    def test_a32_redistribution_diverges_through_modeled_feedback(self) -> None:
        base = create_world()
        changed = compile_and_execute(
            "CHANNEL 42 EU/tick TO domain.001.firmament.allocation;"
            "CHANNEL 18 EU/tick TO domain.001.deep.allocation;",
            create_world(),
        ).world
        for _ in range(10):
            base = step_runtime(base).world
            changed = step_runtime(changed).world
        base_one = base.domain("domain.001")
        changed_one = changed.domain("domain.001")
        self.assertLess(
            changed_one.firmament.pressure, base_one.firmament.pressure
        )
        self.assertGreater(changed_one.deep.stress, base_one.deep.stress)
        self.assertNotEqual(
            changed.domain("domain.002").firmament.pressure,
            base.domain("domain.002").firmament.pressure,
        )


if __name__ == "__main__":
    unittest.main()
