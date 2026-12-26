from dataclasses import replace
from decimal import Decimal
from pathlib import Path
import unittest

from logos import compile_and_execute, create_world, step
from logos.runtime.authority import actor_named


ROOT = Path(__file__).resolve().parents[1]


class DirectControlTests(unittest.TestCase):
    def test_a11_channel_commits_control_without_physical_change(self) -> None:
        world = create_world()
        result = compile_and_execute(
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation;",
            world,
        )

        self.assertTrue(result.success)
        self.assertIsNot(result.world, world)
        self.assertEqual(
            result.world.domain("domain.001").firmament.allocation,
            Decimal("40.000000"),
        )
        self.assertEqual(
            result.world.domain("domain.001").firmament.pressure,
            Decimal("106.000000"),
        )
        self.assertEqual(world.domain("domain.001").firmament.allocation, 30)
        self.assertEqual(result.events[0].previous, Decimal("30.000000"))

    def test_a12_channel_capacity_failure_does_not_mutate(self) -> None:
        world = create_world()
        result = compile_and_execute(
            "CHANNEL 50 EU/tick TO domain.001.firmament.allocation;",
            world,
        )
        self.assertEqual(result.diagnostics[0].code, "E_CAPACITY")
        self.assertIs(result.world, world)
        self.assertEqual(
            result.world.domain("domain.001").firmament.allocation,
            Decimal("30.000000"),
        )

    def test_channel_and_attune_example_commits_all_controls(self) -> None:
        result = compile_and_execute(
            (ROOT / "examples/02_channel.logos").read_text(),
            create_world(),
        )
        domain = result.world.domain("domain.001")
        self.assertTrue(result.success)
        self.assertEqual(domain.deep.allocation, Decimal("18.000000"))
        self.assertEqual(domain.firmament.allocation, Decimal("42.000000"))
        self.assertEqual(domain.meridian.calibration, Decimal("0.950000"))
        self.assertEqual(
            result.observations[0].value,
            Decimal("106.000000"),
        )

    def test_negative_and_capacity_range_are_rejected(self) -> None:
        cases = (
            "CHANNEL -1 EU/tick TO domain.001.firmament.allocation;",
            "CHANNEL 81 EU/tick TO domain.001.firmament.allocation;",
            "ATTUNE domain.001.meridian.calibration TO 1.1;",
        )
        for source in cases:
            with self.subTest(source=source):
                result = compile_and_execute(source, create_world())
                self.assertEqual(result.diagnostics[0].code, "E_RANGE")


class AuthorityAndOfflineTests(unittest.TestCase):
    def test_a13_observer_write_is_rejected(self) -> None:
        result = compile_and_execute(
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation;",
            create_world(),
            "observer",
        )
        self.assertEqual(result.diagnostics[0].code, "E_AUTH")
        self.assertEqual(
            result.world.domain("domain.001").firmament.allocation,
            Decimal("30.000000"),
        )

    def test_a13_caretaker_cannot_read_or_write_other_scope(self) -> None:
        for source in (
            "CHANNEL 20 EU/tick TO domain.002.firmament.allocation;",
            "INSPECT WITNESS(domain.002.firmament.pressure);",
            "INSPECT RECALL(epoch.714, domain.002.firmament.pressure);",
        ):
            with self.subTest(source=source):
                result = compile_and_execute(source, create_world(), "caretaker")
                self.assertEqual(result.diagnostics[0].code, "E_AUTH")

    def test_observer_can_read_and_administrator_has_all_scopes(self) -> None:
        observed = compile_and_execute(
            "INSPECT WITNESS(domain.003.firmament.pressure);",
            create_world(),
            "observer",
        )
        controlled = compile_and_execute(
            "CHANNEL 20 EU/tick TO domain.003.firmament.allocation;",
            create_world(),
            "administrator",
        )
        self.assertTrue(observed.success)
        self.assertTrue(controlled.success)

    def test_actor_object_api_and_unknown_actor(self) -> None:
        actor = actor_named("caretaker_peer")
        self.assertTrue(
            compile_and_execute(
                "ATTUNE domain.001.meridian.calibration TO 0.8;",
                create_world(),
                actor,
            ).success
        )
        self.assertEqual(
            compile_and_execute(
                "INSPECT 1;", create_world(), "unknown"
            ).diagnostics[0].code,
            "E_AUTH",
        )

    def test_a14_offline_firmament_write_and_meridian_attune_fail(self) -> None:
        firmament = compile_and_execute(
            "CHANNEL 20 EU/tick TO domain.002.firmament.allocation;",
            create_world("disconnected"),
            "administrator",
        )
        meridian = compile_and_execute(
            "ATTUNE domain.001.meridian.calibration TO 0.95;",
            create_world("degraded-sync"),
        )
        self.assertEqual(firmament.diagnostics[0].code, "E_OFFLINE")
        self.assertEqual(meridian.diagnostics[0].code, "E_OFFLINE")

    def test_reconcile_offline_lattice_is_rejected(self) -> None:
        base = create_world()
        domain = base.domain("domain.001")
        damaged = replace(
            base,
            domains=(
                replace(domain, lattice=replace(domain.lattice, online=False)),
                *base.domains[1:],
            ),
        )
        result = compile_and_execute(
            "RECONCILE domain.001.firmament.pressure TO 101 kPa;",
            damaged,
        )
        self.assertEqual(result.diagnostics[0].code, "E_OFFLINE")

    def test_attune_does_not_require_lattice_availability(self) -> None:
        base = create_world()
        domain = base.domain("domain.001")
        damaged = replace(
            base,
            domains=(
                replace(domain, lattice=replace(domain.lattice, online=False)),
                *base.domains[1:],
            ),
        )
        result = compile_and_execute(
            "ATTUNE domain.001.meridian.calibration TO 0.8;",
            damaged,
        )
        self.assertTrue(result.success)


class PlannerTests(unittest.TestCase):
    def test_a15_reconcile_changes_only_control_and_improves_prediction(self) -> None:
        result = compile_and_execute(
            (ROOT / "examples/03_reconcile.logos").read_text(),
            create_world(),
        )
        self.assertTrue(result.success)
        event = result.events[0]
        domain = result.world.domain("domain.001")
        self.assertEqual(event.requested, Decimal("42.000000"))
        self.assertEqual(event.predicted, Decimal("104.888000"))
        self.assertEqual(event.remaining_divergence, Decimal("3.888000"))
        self.assertLess(event.remaining_divergence, Decimal("5"))
        self.assertEqual(domain.firmament.pressure, Decimal("106.000000"))
        self.assertEqual(
            step(result.world).world.domain("domain.001").firmament.pressure,
            event.predicted,
        )

    def test_a16_out_of_range_and_unsupported_target(self) -> None:
        too_high = compile_and_execute(
            "RECONCILE domain.001.firmament.pressure TO 131 kPa;",
            create_world(),
        )
        unsupported = compile_and_execute(
            "RECONCILE domain.001.firmament.temperature TO 290 K;",
            create_world(),
        )
        self.assertEqual(too_high.diagnostics[0].code, "E_RANGE")
        self.assertEqual(unsupported.diagnostics[0].code, "E_UNRESOLVABLE")

    def test_current_within_tolerance_keeps_current_allocation(self) -> None:
        result = compile_and_execute(
            "RECONCILE domain.001.firmament.pressure TO 106 kPa;",
            create_world(),
        )
        self.assertTrue(result.success)
        self.assertEqual(result.events[0].previous, Decimal("30.000000"))
        self.assertEqual(result.events[0].requested, Decimal("30.000000"))

    def test_depleted_supply_and_no_improvement_are_explicit(self) -> None:
        result = compile_and_execute(
            "RECONCILE domain.001.firmament.pressure TO 101 kPa;",
            create_world("scarcity"),
        )
        self.assertEqual(result.diagnostics[0].code, "E_UNRESOLVABLE")
        self.assertEqual(result.events, ())

    def test_degraded_meridian_degrades_planning_but_does_not_block(self) -> None:
        result = compile_and_execute(
            "RECONCILE domain.001.firmament.pressure TO 101 kPa;",
            create_world("degraded-sync"),
        )
        self.assertTrue(result.success)
        self.assertEqual(result.events[0].requested, Decimal("42.000000"))
        self.assertLess(result.events[0].remaining_divergence, Decimal("5"))

    def test_planner_candidate_is_deterministic(self) -> None:
        source = "RECONCILE domain.001.deep.stress TO 20 SU;"
        left = compile_and_execute(source, create_world())
        right = compile_and_execute(source, create_world())
        self.assertEqual(left.events, right.events)
        self.assertEqual(
            left.world.canonical_bytes(), right.world.canonical_bytes()
        )


class TransactionTests(unittest.TestCase):
    def test_a17_static_error_prevents_valid_prior_action(self) -> None:
        world = create_world()
        before = world.canonical_bytes()
        result = compile_and_execute(
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation; "
            "INSPECT 1",
            world,
        )
        self.assertEqual(result.diagnostics[0].code, "E_PARSE")
        self.assertEqual(result.events, ())
        self.assertEqual(result.world.canonical_bytes(), before)

    def test_a18_prior_action_commits_when_later_action_fails(self) -> None:
        world = create_world()
        result = compile_and_execute(
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation; "
            "CHANNEL 50 EU/tick TO domain.001.firmament.allocation; "
            "ATTUNE domain.001.meridian.calibration TO 0.95;",
            world,
        )
        self.assertEqual(result.diagnostics[0].code, "E_CAPACITY")
        self.assertEqual(len(result.events), 1)
        self.assertEqual(
            result.world.domain("domain.001").firmament.allocation,
            Decimal("40.000000"),
        )
        self.assertEqual(
            world.domain("domain.001").firmament.allocation,
            Decimal("30.000000"),
        )
        self.assertEqual(
            result.world.domain("domain.001").meridian.calibration,
            Decimal("0.900000"),
        )


if __name__ == "__main__":
    unittest.main()
