from dataclasses import replace
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

from logos import compile_and_execute, create_world, step, step_runtime
from logos.runtime.repository import SCHEMA_VERSION, load, save
from logos.runtime.state import RuntimeState


ROOT = Path(__file__).resolve().parents[1]


class LoomSimulationTests(unittest.TestCase):
    def test_loom_defaults_preserve_prior_topology_and_fixture(self) -> None:
        world = create_world()
        first = step(world)
        self.assertTrue(world.link_usable("domain.001", "domain.002"))
        self.assertTrue(world.connected("domain.001", "domain.003"))
        self.assertEqual(first.events[0].loom_delivery, Decimal("0"))
        self.assertEqual(
            first.world.domain("domain.001").loom.integrity,
            Decimal("1.000000"),
        )
        self.assertEqual(
            first.world.domain("domain.001").firmament.pressure,
            Decimal("105.320000"),
        )

    def test_a63_fracture_occurs_after_threshold_tick(self) -> None:
        initial = create_world("loom-fractured")
        first = step(initial)
        second = step(first.world)
        self.assertTrue(initial.link_usable("domain.001", "domain.002"))
        self.assertEqual(
            first.world.domain("domain.002").loom.integrity,
            Decimal("0.450000"),
        )
        self.assertFalse(first.world.link_usable("domain.001", "domain.002"))
        self.assertEqual(
            second.world.domain("domain.002").loom.integrity,
            Decimal("0.400000"),
        )

    def test_a64_energy_restores_link_and_suppresses_fracture(self) -> None:
        restored = compile_and_execute(
            "CHANNEL 1 EU/tick TO domain.002.loom.allocation;",
            create_world("loom-fractured"),
            "administrator",
        )
        stepped = step(restored.world)
        domain = stepped.world.domain("domain.002")
        self.assertEqual(domain.loom.integrity, Decimal("0.550000"))
        self.assertTrue(
            stepped.world.link_usable("domain.001", "domain.002")
        )
        self.assertEqual(stepped.events[1].loom_delivery, Decimal("1.000000"))

    def test_a65_link_removal_changes_pressure_exchange(self) -> None:
        fractured = create_world("loom-fractured")
        first = step(fractured).world
        second = step(first)
        direct = step(create_world()).world
        self.assertNotEqual(
            second.world.domain("domain.001").firmament.pressure,
            step(direct).world.domain("domain.001").firmament.pressure,
        )

    def test_a66_loom_participates_in_energy_scaling(self) -> None:
        base = create_world("scarcity")
        domain = base.domain("domain.001")
        requested = replace(
            base,
            domains=(
                replace(
                    domain,
                    loom=replace(domain.loom, allocation=Decimal("20")),
                ),
                *base.domains[1:],
            ),
        )
        event = step(requested).events[0]
        self.assertEqual(event.firmament_delivery, Decimal("12.000000"))
        self.assertEqual(event.deep_delivery, Decimal("12.000000"))
        self.assertEqual(event.loom_delivery, Decimal("8.000000"))
        self.assertEqual(event.total_delivery, Decimal("32.000000"))

    def test_a67_broken_path_rejects_multi_domain_job_but_not_local_job(self) -> None:
        fractured = step(create_world("loom-fractured")).world
        multi = compile_and_execute(
            "SUSTAIN coordinate EVERY 1 tick FOR 1 tick { "
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation; "
            "CHANNEL 30 EU/tick TO domain.002.firmament.allocation; };",
            fractured,
            "administrator",
        )
        local = compile_and_execute(
            "SUSTAIN local EVERY 1 tick FOR 1 tick { "
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation; };",
            fractured,
        )
        multi_step = step_runtime(multi.world, multi.jobs)
        local_step = step_runtime(local.world, local.jobs)
        self.assertEqual(
            multi_step.diagnostics[0].diagnostic.code, "E_LINK"
        )
        self.assertEqual(local_step.diagnostics, ())

    def test_loom_link_use_also_affects_choir_coherence(self) -> None:
        world = step(create_world("loom-fractured")).world
        self.assertEqual(world.choir_coherence("domain.001"), Decimal("0"))
        self.assertEqual(world.choir_coherence("domain.002"), Decimal("0"))

    def test_offline_loom_breaks_links_and_preserves_phase(self) -> None:
        base = create_world()
        domain = base.domain("domain.002")
        offline = replace(
            base,
            domains=(
                base.domains[0],
                replace(
                    domain,
                    loom=replace(domain.loom, online=False),
                ),
                base.domains[2],
            ),
        )
        hidden = compile_and_execute(
            "INSPECT WITNESS(domain.002.loom.integrity);",
            offline,
            "administrator",
        )
        self.assertEqual(hidden.diagnostics[0].code, "E_OFFLINE")
        self.assertFalse(offline.link_usable("domain.001", "domain.002"))
        self.assertFalse(offline.connected("domain.001", "domain.003"))

    def test_a68_schema_v7_persists_loom_and_job(self) -> None:
        result = compile_and_execute(
            (ROOT / "examples/15_loom.logos").read_text(),
            create_world("loom-fractured"),
            "administrator",
        )
        registered = compile_and_execute(
            "SUSTAIN weave EVERY 1 tick FOR 2 tick { "
            "CHANNEL 1 EU/tick TO domain.002.loom.allocation; };",
            result.world,
            "administrator",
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
            restored.world.domain("domain.002").loom.integrity,
            Decimal("0.500000"),
        )


if __name__ == "__main__":
    unittest.main()
