from dataclasses import replace
from decimal import Decimal
import unittest

from logos import compile_and_execute, create_world, step_runtime


def register(source: str, world=None, actor="caretaker", jobs=(), actors=None):
    world = world or create_world()
    if actors is None:
        return compile_and_execute(source, world, actor, jobs)
    return compile_and_execute(source, world, actor, jobs, actors)


class SchedulerTests(unittest.TestCase):
    def test_a19_due_dates_and_expiry_are_exact(self) -> None:
        registration = register(
            "SUSTAIN x EVERY 2 tick FOR 5 tick { "
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation; };"
        )
        stepped = step_runtime(registration.world, registration.jobs, 5)
        accepted = [
            event.tick
            for event in stepped.events
            if event.kind == "job_accepted"
        ]
        expired = [
            event.tick
            for event in stepped.events
            if event.kind == "job_expired"
        ]
        self.assertEqual(accepted, [2, 4])
        self.assertEqual(expired, [5])
        self.assertEqual(stepped.jobs, ())
        self.assertEqual(stepped.world.tick, 5)

    def test_a20_false_when_skips_action_but_tick_advances(self) -> None:
        registration = register(
            "SUSTAIN x EVERY 1 tick FOR 2 tick { "
            "WHEN 1 > 2 { CHANNEL 40 EU/tick TO domain.001.firmament.allocation; }; };"
        )
        stepped = step_runtime(registration.world, registration.jobs)
        self.assertEqual(stepped.world.tick, 1)
        self.assertEqual(
            stepped.world.domain("domain.001").firmament.allocation,
            Decimal("30.000000"),
        )
        self.assertEqual(stepped.diagnostics, ())

    def test_a21_equal_priority_conflict_uses_lexical_job_id(self) -> None:
        source = (
            "SUSTAIN beta EVERY 1 tick FOR 1 tick { "
            "CHANNEL 35 EU/tick TO domain.001.firmament.allocation; };"
            "SUSTAIN alpha EVERY 1 tick FOR 1 tick { "
            "CHANNEL 25 EU/tick TO domain.001.firmament.allocation; };"
        )
        result = register(source)
        stepped = step_runtime(result.world, result.jobs)
        self.assertEqual(
            [item.job_id for item in stepped.events if item.kind == "job_accepted"],
            ["alpha"],
        )
        self.assertEqual(stepped.diagnostics[0].diagnostic.code, "E_CONFLICT")
        self.assertEqual(
            stepped.world.domain("domain.001").firmament.allocation,
            Decimal("25.000000"),
        )

    def test_a22_combined_capacity_rejects_later_distinct_write(self) -> None:
        source = (
            "SUSTAIN alpha EVERY 1 tick FOR 1 tick { "
            "CHANNEL 42 EU/tick TO domain.001.firmament.allocation; };"
            "SUSTAIN beta EVERY 1 tick FOR 1 tick { "
            "CHANNEL 35 EU/tick TO domain.001.deep.allocation; };"
        )
        stepped_jobs = register(source)
        stepped = step_runtime(stepped_jobs.world, stepped_jobs.jobs)
        self.assertEqual(stepped.diagnostics[0].diagnostic.code, "E_CAPACITY")
        self.assertEqual(
            stepped.world.domain("domain.001").firmament.allocation,
            Decimal("42.000000"),
        )
        self.assertEqual(
            stepped.world.domain("domain.001").deep.allocation,
            Decimal("30.000000"),
        )

    def test_a23_guard_failure_rejects_job_but_advances_tick(self) -> None:
        result = register(
            "SUSTAIN guarded EVERY 1 tick FOR 2 tick { "
            "CHANNEL 25 EU/tick TO domain.001.firmament.allocation; "
            "} WITH WITNESS(domain.001.lattice.integrity) >= 0.99;"
        )
        stepped = step_runtime(result.world, result.jobs)
        self.assertEqual(stepped.diagnostics[0].diagnostic.code, "E_CONSTRAINT")
        self.assertEqual(stepped.world.tick, 1)
        self.assertEqual(
            stepped.world.domain("domain.001").firmament.allocation,
            Decimal("30.000000"),
        )

    def test_a24_later_candidate_preserves_prior_accepted_guard(self) -> None:
        source = (
            "SUSTAIN alpha EVERY 1 tick FOR 1 tick { "
            "CHANNEL 42 EU/tick TO domain.001.firmament.allocation; "
            "} WITH WITNESS(domain.001.firmament.pressure) <= 105 kPa;"
            "SUSTAIN beta EVERY 1 tick FOR 1 tick { "
            "ATTUNE domain.001.meridian.calibration TO 0.1; };"
        )
        result = register(source)
        stepped = step_runtime(result.world, result.jobs)
        self.assertEqual(stepped.diagnostics[0].diagnostic.code, "E_CONSTRAINT")
        self.assertEqual(
            stepped.world.domain("domain.001").meridian.calibration,
            Decimal("0.900000"),
        )
        self.assertEqual(
            stepped.world.domain("domain.001").firmament.allocation,
            Decimal("42.000000"),
        )

    def test_a25_revoked_owner_rejects_without_removing_job(self) -> None:
        from logos import ACTORS

        result = register(
            "SUSTAIN x EVERY 1 tick FOR 2 tick { "
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation; };"
        )
        revoked = dict(ACTORS)
        revoked.pop("caretaker")
        stepped = step_runtime(result.world, result.jobs, actors=revoked)
        self.assertEqual(stepped.diagnostics[0].diagnostic.code, "E_AUTH")
        self.assertEqual(len(stepped.jobs), 1)
        self.assertEqual(stepped.world.tick, 1)

    def test_a27_release_removes_job_without_reverting_controls(self) -> None:
        registered = register(
            "SUSTAIN x EVERY 1 tick FOR 2 tick { "
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation; };"
        )
        ticked = step_runtime(registered.world, registered.jobs)
        released = compile_and_execute(
            "RELEASE x;", ticked.world, jobs=ticked.jobs
        )
        later = step_runtime(released.world, released.jobs)
        self.assertEqual(released.jobs, ())
        self.assertEqual(
            later.world.domain("domain.001").firmament.allocation,
            Decimal("40.000000"),
        )

    def test_a28_let_captures_old_value_while_witness_is_fresh(self) -> None:
        source = (
            "LET captured = WITNESS(domain.001.firmament.pressure);"
            "SUSTAIN compare EVERY 1 tick FOR 3 tick { "
            "WHEN WITNESS(domain.001.firmament.pressure) < captured { "
            "CHANNEL 40 EU/tick TO domain.001.firmament.allocation; }; };"
        )
        result = register(source)
        first = step_runtime(result.world, result.jobs)
        second = step_runtime(first.world, first.jobs)
        self.assertEqual(
            [event.kind for event in first.events if event.job_id == "compare"],
            ["job_accepted"],
        )
        self.assertEqual(
            [event.kind for event in second.events if event.job_id == "compare"],
            ["job_accepted"],
        )
        self.assertEqual(
            second.world.domain("domain.001").firmament.allocation,
            Decimal("40.000000"),
        )
        self.assertEqual(result.jobs[0].bindings["captured"].value, Decimal("106"))

    def test_read_only_job_observations_publish_only_when_accepted(self) -> None:
        source = (
            "SUSTAIN read EVERY 1 tick FOR 2 tick { "
            "WHEN false == true { "
            "INSPECT WITNESS(domain.001.firmament.pressure); }; };"
        )
        result = register(source)
        stepped = step_runtime(result.world, result.jobs)
        self.assertEqual(stepped.observations, ())

        true_job = register(
            "SUSTAIN read EVERY 1 tick FOR 2 tick { "
            "INSPECT WITNESS(domain.001.firmament.pressure); };"
        )
        stepped = step_runtime(true_job.world, true_job.jobs)
        self.assertEqual(
            stepped.observations[0].value.value, Decimal("106.000000")
        )


if __name__ == "__main__":
    unittest.main()
