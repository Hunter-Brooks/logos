from dataclasses import replace
from decimal import Decimal
import unittest

from logos import DomainNotOnlineError, WorldState, create_world, quantize, step


class PhaseOneSimulationTests(unittest.TestCase):
    def test_a01_default_one_tick_fixture(self) -> None:
        result = step(create_world())
        domain = result.world.domain("domain.001")

        self.assertEqual(result.world.tick, 1)
        self.assertEqual(domain.firmament.pressure, Decimal("105.320000"))
        self.assertEqual(domain.firmament.temperature, Decimal("289.995000"))
        self.assertEqual(domain.deep.stress, Decimal("29.550000"))

    def test_a02_independent_runs_are_byte_deterministic(self) -> None:
        left_world = create_world()
        right_world = create_world()
        left_world = step(left_world).world
        right_world = step(right_world).world

        self.assertEqual(
            left_world.canonical_bytes(),
            right_world.canonical_bytes(),
        )
        left = step(left_world)
        right = step(right_world)
        self.assertEqual(left.world.canonical_bytes(), right.world.canonical_bytes())
        self.assertEqual(left.events, right.events)

    def test_a03_scarcity_preserves_requests_and_scales_delivery(self) -> None:
        source = create_world("scarcity")
        event = step(source).events[0]

        self.assertEqual(event.supply, Decimal("32.000000"))
        self.assertEqual(event.firmament_delivery, Decimal("16.000000"))
        self.assertEqual(event.deep_delivery, Decimal("16.000000"))
        self.assertEqual(event.total_delivery, Decimal("32.000000"))
        self.assertEqual(
            source.domain("domain.001").firmament.allocation, Decimal("30.000000")
        )
        self.assertEqual(
            source.domain("domain.001").deep.allocation, Decimal("30.000000")
        )

    def test_a04_offline_consumer_has_no_delivery_but_physics_advances(self) -> None:
        result = step(create_world("disconnected"))
        domain = result.world.domain("domain.002")

        self.assertEqual(result.events[1].firmament_delivery, Decimal("0.000000"))
        self.assertNotEqual(domain.firmament.pressure, Decimal("101.000000"))
        self.assertFalse(
            result.world.witness("domain.002.firmament.online").value
        )
        with self.assertRaises(DomainNotOnlineError):
            result.world.witness("domain.002.firmament.pressure")

    def test_a05_neighbor_pressure_propagates_only_one_hop_per_tick(self) -> None:
        base = create_world()
        modified_domain = replace(
            base.domain("domain.001"),
            firmament=replace(
                base.domain("domain.001").firmament, pressure=Decimal("120")
            ),
        )
        modified = replace(
            base,
            domains=(modified_domain, *tuple(base.domains[1:])),
        )

        base_next = step(base).world
        modified_next = step(modified).world
        self.assertNotEqual(
            base_next.domain("domain.002").firmament.pressure,
            modified_next.domain("domain.002").firmament.pressure,
        )
        self.assertEqual(
            base_next.domain("domain.003").firmament.pressure,
            modified_next.domain("domain.003").firmament.pressure,
        )

    def test_prediction_does_not_mutate_source_state(self) -> None:
        source = create_world()
        before = source.canonical_bytes()

        step(source)

        self.assertEqual(source.canonical_bytes(), before)
        self.assertEqual(source.tick, 0)

    def test_decimal_inputs_are_quantized_half_even_without_floats(self) -> None:
        self.assertEqual(quantize("1.2345665"), Decimal("1.234566"))
        self.assertEqual(quantize("1.2345675"), Decimal("1.234568"))
        with self.assertRaises(TypeError):
            quantize(1.25)  # type: ignore[arg-type]

    def test_domain_insertion_order_and_neighbor_order_are_irrelevant(self) -> None:
        base = create_world()
        reordered = WorldState(
            tick=base.tick,
            domains=tuple(reversed(base.domains)),
            references=tuple(reversed(base.references)),
            adjacency=tuple(tuple(reversed(link)) for link in reversed(base.adjacency)),
        )

        self.assertEqual(
            step(base).world.canonical_bytes(),
            step(reordered).world.canonical_bytes(),
        )

    def test_degraded_sync_uses_fallback_efficiency(self) -> None:
        base_pressure = step(create_world()).world.domain(
            "domain.001"
        ).firmament.pressure
        degraded_pressure = step(create_world("degraded-sync")).world.domain(
            "domain.001"
        ).firmament.pressure

        self.assertGreater(degraded_pressure, base_pressure)

    def test_missing_epoch_fixture_has_no_reference_fallback(self) -> None:
        self.assertEqual(create_world("missing-epoch").references, ())

    def test_one_thousand_ticks_stay_in_physical_bounds(self) -> None:
        world = create_world()
        for _ in range(1000):
            world = step(world).world

        for domain in world.domains:
            self.assertGreaterEqual(domain.firmament.pressure, Decimal("70"))
            self.assertLessEqual(domain.firmament.pressure, Decimal("130"))
            self.assertGreaterEqual(domain.firmament.temperature, Decimal("240"))
            self.assertLessEqual(domain.firmament.temperature, Decimal("340"))
            self.assertGreaterEqual(domain.deep.stress, Decimal("0"))
            self.assertLessEqual(domain.deep.stress, Decimal("100"))

    def test_delivery_is_nonnegative_and_never_exceeds_supply(self) -> None:
        scenarios = ("base", "scarcity", "disconnected", "degraded-sync")
        for scenario in scenarios:
            with self.subTest(scenario=scenario):
                result = step(create_world(scenario))
                for event in result.events:
                    self.assertGreaterEqual(event.firmament_delivery, 0)
                    self.assertGreaterEqual(event.deep_delivery, 0)
                    self.assertLessEqual(event.total_delivery, event.supply)

    def test_cross_domain_feedback_persists_after_first_tick(self) -> None:
        world = create_world()
        direct = step(world).world
        two_hops = step(direct).world

        self.assertNotEqual(
            direct.domain("domain.003").firmament.pressure,
            world.domain("domain.003").firmament.pressure,
        )
        self.assertNotEqual(
            two_hops.domain("domain.003").firmament.pressure,
            direct.domain("domain.003").firmament.pressure,
        )


if __name__ == "__main__":
    unittest.main()
