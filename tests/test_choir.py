from dataclasses import replace
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

from logos import (
    compile_and_execute,
    create_world,
    step,
    step_runtime,
)
from logos.runtime.repository import SCHEMA_VERSION, load, save
from logos.runtime.state import RuntimeState


ROOT = Path(__file__).resolve().parents[1]


class ChoirSimulationTests(unittest.TestCase):
    def test_choir_defaults_preserve_prior_fixtures(self) -> None:
        result = step(create_world())
        domain = result.world.domain("domain.001")
        self.assertEqual(domain.choir.phase, Decimal("0.000000"))
        self.assertEqual(domain.choir_effective_drift, Decimal("0.000000"))
        self.assertEqual(result.world.choir_coherence("domain.001"), Decimal("1"))
        self.assertEqual(result.events[0].choir_delivery, Decimal("0"))
        self.assertEqual(domain.firmament.pressure, Decimal("105.320000"))

    def test_a51_desync_fixture_advances_phase_and_coherence(self) -> None:
        result = step(create_world("choir-desync"))
        world = result.world
        self.assertEqual(
            world.domain("domain.001").choir.phase, Decimal("0.600000")
        )
        self.assertEqual(
            result.events[0].choir_effective_drift, Decimal("0.600000")
        )
        self.assertEqual(
            world.choir_coherence("domain.001"), Decimal("0.400000")
        )
        self.assertEqual(
            world.choir_coherence("domain.002"), Decimal("0.700000")
        )

    def test_a52_energy_reduces_drift_and_restores_coherence(self) -> None:
        partial = compile_and_execute(
            "CHANNEL 2 EU/tick TO domain.001.choir.allocation;",
            create_world("choir-desync"),
        )
        stable = compile_and_execute(
            "CHANNEL 6 EU/tick TO domain.001.choir.allocation;",
            create_world("choir-desync"),
        )
        partial_tick = step(partial.world)
        stable_tick = step(stable.world)
        self.assertEqual(
            partial_tick.world.domain("domain.001").choir.phase,
            Decimal("0.400000"),
        )
        self.assertEqual(
            partial_tick.world.choir_coherence("domain.001"),
            Decimal("0.600000"),
        )
        self.assertEqual(
            stable_tick.world.domain("domain.001").choir.phase,
            Decimal("0.000000"),
        )
        self.assertEqual(
            stable_tick.world.choir_coherence("domain.001"),
            Decimal("1.000000"),
        )

    def test_a53_choir_participates_in_energy_scaling(self) -> None:
        base = create_world("scarcity")
        domain = base.domain("domain.001")
        requested = replace(
            base,
            domains=(
                replace(
                    domain,
                    choir=replace(domain.choir, allocation=Decimal("20")),
                ),
                *base.domains[1:],
            ),
        )
        event = step(requested).events[0]
        self.assertEqual(event.firmament_delivery, Decimal("12.000000"))
        self.assertEqual(event.deep_delivery, Decimal("12.000000"))
        self.assertEqual(event.choir_delivery, Decimal("8.000000"))
        self.assertEqual(event.total_delivery, Decimal("32.000000"))

    def test_a54_offline_choir_is_unreadable_and_uncontrollable(self) -> None:
        base = create_world("choir-desync")
        domain = base.domain("domain.001")
        offline = replace(
            base,
            domains=(
                replace(
                    domain,
                    choir=replace(domain.choir, online=False),
                ),
                *base.domains[1:],
            ),
        )
        hidden = compile_and_execute(
            "INSPECT WITNESS(domain.001.choir.phase);",
            offline,
        )
        status = compile_and_execute(
            "INSPECT WITNESS(domain.001.choir.online);",
            offline,
        )
        blocked = compile_and_execute(
            "CHANNEL 3 EU/tick TO domain.001.choir.allocation;",
            offline,
        )
        stepped = step(offline)
        self.assertEqual(hidden.diagnostics[0].code, "E_OFFLINE")
        self.assertTrue(status.success)
        self.assertFalse(status.observations[0].value)
        self.assertEqual(blocked.diagnostics[0].code, "E_OFFLINE")
        self.assertEqual(offline.choir_coherence("domain.001"), Decimal("0"))
        self.assertEqual(
            stepped.world.domain("domain.001").choir.phase,
            Decimal("0.600000"),
        )

    def test_a55_multi_domain_job_desync_is_atomic(self) -> None:
        source = (
            "SUSTAIN coordinate EVERY 1 tick FOR 2 tick { "
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation; "
            "CHANNEL 30 EU/tick TO domain.002.firmament.allocation; };"
        )
        registered = compile_and_execute(
            source, create_world("choir-desync"), "administrator"
        )
        first = step_runtime(registered.world, registered.jobs)
        second = step_runtime(first.world, first.jobs)
        self.assertTrue(registered.success)
        self.assertEqual(
            first.world.domain("domain.001").firmament.allocation,
            Decimal("40.000000"),
        )
        self.assertEqual(second.diagnostics[0].diagnostic.code, "E_DESYNC")
        self.assertEqual(
            second.world.domain("domain.002").firmament.allocation,
            Decimal("30.000000"),
        )

    def test_single_domain_job_ignores_neighbor_desync(self) -> None:
        registered = compile_and_execute(
            "SUSTAIN local EVERY 1 tick FOR 2 tick { "
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation; };",
            create_world("choir-desync"),
        )
        stepped = step_runtime(registered.world, registered.jobs)
        self.assertTrue(registered.success)
        self.assertEqual(stepped.diagnostics, ())

    def test_job_domain_detection_includes_observations_and_guards(self) -> None:
        source = (
            "SUSTAIN cross EVERY 1 tick FOR 2 tick { "
            "WHEN WITNESS(domain.002.firmament.pressure) >= 0 kPa { "
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation; }; };"
        )
        registered = compile_and_execute(
            source, create_world("choir-desync"), "administrator"
        )
        first = step_runtime(registered.world, registered.jobs)
        second = step_runtime(first.world, first.jobs)
        self.assertEqual(second.diagnostics[0].diagnostic.code, "E_DESYNC")

    def test_a56_current_schema_round_trip_preserves_choir_and_job(self) -> None:
        result = compile_and_execute(
            (ROOT / "examples/13_choir.logos").read_text(),
            create_world("choir-desync"),
        )
        registered = compile_and_execute(
            "SUSTAIN hold EVERY 1 tick FOR 2 tick { "
            "CHANNEL 6 EU/tick TO domain.001.choir.allocation; };",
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
            restored.world.domain("domain.001").choir.drift,
            Decimal("0.600000"),
        )


if __name__ == "__main__":
    unittest.main()
