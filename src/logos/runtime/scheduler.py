"""Deterministic reactive job admission, validation, and ticking."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from types import MappingProxyType
from typing import Mapping

from ..diagnostics import Diagnostic, DiagnosticError
from ..language import ir
from ..simulation.dynamics import step
from ..simulation.model import DomainNotOnlineError, WorldState
from .authority import Actor, authorize
from .controls import replace_control, validate_control
from .planner import reconcile


@dataclass(frozen=True, slots=True)
class CapturedValue:
    type_name: str
    value: Decimal | bool | str
    unit: str | None = None
    path: str | None = None
    tick: int | None = None


@dataclass(frozen=True, slots=True)
class ActiveJob:
    job_id: str
    owner: str
    priority: int
    every: int
    registered_tick: int
    expires_tick: int
    body: tuple[ir.Instruction | ir.When, ...]
    guard: ir.Condition | None
    bindings: Mapping[str, CapturedValue]

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "bindings", MappingProxyType(dict(self.bindings))
        )

    def due_at(self, tick: int) -> bool:
        return (
            tick > self.registered_tick
            and tick <= self.expires_tick
            and (tick - self.registered_tick) % self.every == 0
        )


@dataclass(frozen=True, slots=True)
class SchedulerDiagnostic:
    tick: int
    job_id: str
    diagnostic: Diagnostic


@dataclass(frozen=True, slots=True)
class SchedulerObservation:
    tick: int
    job_id: str
    value: CapturedValue


@dataclass(frozen=True, slots=True)
class SchedulerEvent:
    tick: int
    kind: str
    job_id: str
    details: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True, slots=True)
class StepResult:
    world: WorldState
    jobs: tuple[ActiveJob, ...]
    events: tuple[SchedulerEvent, ...]
    diagnostics: tuple[SchedulerDiagnostic, ...]
    observations: tuple[SchedulerObservation, ...] = ()


def _value(expression: ir.Expression, world: WorldState, bindings: Mapping[str, CapturedValue]) -> CapturedValue:
    if isinstance(expression, ir.Number):
        return CapturedValue(expression.result_type.display(), expression.value, expression.unit, tick=world.tick)
    if isinstance(expression, ir.Bool):
        return CapturedValue("Boolean", expression.value, tick=world.tick)
    if isinstance(expression, ir.Name):
        return bindings[expression.name]
    if isinstance(expression, ir.Domain):
        world.domain(expression.path)
        return CapturedValue("Domain", expression.path, path=expression.path, tick=world.tick)
    if isinstance(expression, ir.Witness):
        if world.observation_obscured(expression.path):
            raise DiagnosticError(
                [
                    Diagnostic(
                        "E_OBSCURED",
                        "Veil clarity is below the observation threshold",
                        expression.span,
                        expression.path,
                    )
                ]
            )
        try:
            observation = world.witness(expression.path)
        except DomainNotOnlineError as exc:
            raise DiagnosticError([Diagnostic("E_OFFLINE", "node is offline", expression.span, expression.path)]) from exc
        return CapturedValue(expression.result_type.display(), observation.value, observation.unit, expression.path, observation.tick)
    if isinstance(expression, ir.Recall):
        from .executor import _Evaluator
        from .context import RuntimeValue
        actor = Actor("archive", frozenset(("domain.001","domain.002","domain.003")), frozenset(), 0)
        evaluator = _Evaluator(world, actor)
        evaluator.bindings.update(
            {
                name: RuntimeValue(
                    value.type_name,
                    value.value,
                    value.unit,
                    value.path,
                    value.tick,
                )
                for name, value in bindings.items()
            }
        )
        result = evaluator.evaluate(expression)
        return CapturedValue(result.type_name, result.value, result.unit, result.path, result.tick)
    if isinstance(expression, ir.Unary):
        operand = _value(expression.operand, world, bindings)
        if not isinstance(operand.value, Decimal):
            raise RuntimeError("invalid unary operand")
        return CapturedValue(expression.result_type.display(), -operand.value, operand.unit, operand.path, world.tick)
    if isinstance(expression, ir.Binary):
        left = _value(expression.left, world, bindings)
        right = _value(expression.right, world, bindings)
        if not isinstance(left.value, Decimal) or not isinstance(right.value, Decimal):
            raise RuntimeError("invalid arithmetic operand")
        if expression.operator == "+":
            result = left.value + right.value
        elif expression.operator == "-":
            result = left.value - right.value
        elif expression.operator == "*":
            result = left.value * right.value
        elif expression.operator == "/":
            if right.value == 0:
                raise DiagnosticError([Diagnostic("E_TYPE", "division by zero", expression.span)])
            result = left.value / right.value
        else:
            raise RuntimeError(f"unknown operator {expression.operator}")
        return CapturedValue(expression.result_type.display(), result, expression.result_type.unit, tick=world.tick)
    raise TypeError(type(expression).__name__)


def _condition(condition: ir.Condition, world: WorldState, bindings: Mapping[str, CapturedValue]) -> bool:
    for item in condition.comparisons:
        left = _value(item.left, world, bindings).value
        right = _value(item.right, world, bindings).value
        if item.operator == "==":
            result = left == right
        elif item.operator == "!=":
            result = left != right
        elif item.operator == "<":
            result = left < right
        elif item.operator == "<=":
            result = left <= right
        elif item.operator == ">":
            result = left > right
        elif item.operator == ">=":
            result = left >= right
        else:
            raise RuntimeError(item.operator)
        if not result:
            return False
    return True


def _apply_actions(
    actions: tuple[ir.Instruction, ...],
    pre_world: WorldState,
    tentative_world: WorldState,
    job: ActiveJob,
    actors: Mapping[str, Actor],
) -> tuple[dict[str, Decimal], tuple[CapturedValue, ...]]:
    actor = actors.get(job.owner)
    if actor is None:
        raise DiagnosticError([Diagnostic("E_AUTH", f"job owner {job.owner!r} is unavailable")])
    writes: dict[str, Decimal] = {}
    observations: list[CapturedValue] = []
    for action in actions:
        if isinstance(action, ir.Channel):
            value = _value(action.value, pre_world, job.bindings)
            if not isinstance(value.value, Decimal):
                raise RuntimeError("invalid channel value")
            authorize(actor, action.target, write=True, span=action.span)
            validate_control(tentative_world, action.target, value.value, span=action.span)
            _add_write(writes, action.target, value.value, action.span)
        elif isinstance(action, ir.Attune):
            value = _value(action.value, pre_world, job.bindings)
            if not isinstance(value.value, Decimal):
                raise RuntimeError("invalid attune value")
            authorize(actor, action.target, write=True, span=action.span)
            validate_control(tentative_world, action.target, value.value, span=action.span)
            _add_write(writes, action.target, value.value, action.span)
        elif isinstance(action, ir.Reconcile):
            value = _value(action.value, pre_world, job.bindings)
            if not isinstance(value.value, Decimal):
                raise RuntimeError("invalid reconcile value")
            authorize(actor, action.target, write=True, span=action.span)
            plan = reconcile(tentative_world, action.target, value.value, span=action.span)
            _add_write(writes, plan.control_path, plan.allocation, action.span)
        elif isinstance(action, ir.Inspect):
            observations.append(_value(action.value, pre_world, job.bindings))
            continue
        else:
            raise RuntimeError(f"invalid job action {type(action).__name__}")
        for path, amount in writes.items():
            validate_control(tentative_world, path, amount, span=action.span)
            tentative_world = replace_control(tentative_world, path, amount)
    return writes, tuple(observations)


def _add_write(writes: dict[str, Decimal], path: str, value: Decimal, span) -> None:
    if path in writes and writes[path] != value:
        raise DiagnosticError([Diagnostic("E_CONFLICT", "job contains incompatible duplicate writes", span, path)])
    writes[path] = value


def _combined_world(world: WorldState, writes: Mapping[str, Decimal]) -> WorldState:
    result = world
    for path in sorted(writes):
        result = replace_control(result, path, writes[path])
    return result


def advance(
    world: WorldState,
    jobs: tuple[ActiveJob, ...],
    actors: Mapping[str, Actor],
    ticks: int = 1,
) -> StepResult:
    if not 1 <= ticks <= 1000:
        raise DiagnosticError([Diagnostic("E_LIMIT", "step count must be in [1, 1000]")])
    events: list[SchedulerEvent] = []
    diagnostics: list[SchedulerDiagnostic] = []
    observations: list[SchedulerObservation] = []
    current_world = world
    current_jobs = jobs
    for _ in range(ticks):
        next_tick = current_world.tick + 1
        accepted_writes: dict[str, Decimal] = {}
        accepted_guards: list[tuple[ActiveJob, ir.Condition]] = []
        eligible = sorted(
            (job for job in current_jobs if job.due_at(next_tick)),
            key=lambda job: (
                -(actors[job.owner].priority if job.owner in actors else job.priority),
                job.job_id,
            ),
        )
        for job in eligible:
            try:
                actor = actors.get(job.owner)
                if actor is None:
                    raise DiagnosticError([Diagnostic("E_AUTH", f"job owner {job.owner!r} is unavailable")])
                if not _paths_authorized(job, actor):
                    raise DiagnosticError([Diagnostic("E_AUTH", "job paths exceed current authority")])
                involved_domains = _job_domains(job)
                if len(involved_domains) > 1:
                    first = involved_domains[0]
                    disconnected = [
                        domain_id
                        for domain_id in involved_domains[1:]
                        if not current_world.connected(first, domain_id)
                    ]
                    if disconnected:
                        raise DiagnosticError(
                            [
                                Diagnostic(
                                    "E_LINK",
                                    "multi-domain job spans an unusable Loom path",
                                    path=disconnected[0],
                                )
                            ]
                        )
                if len(involved_domains) > 1:
                    incoherent = [
                        domain_id
                        for domain_id in involved_domains
                        if current_world.choir_coherence(domain_id)
                        < Decimal("0.75")
                    ]
                    if incoherent:
                        raise DiagnosticError(
                            [
                                Diagnostic(
                                    "E_DESYNC",
                                    "multi-domain job coherence is below 0.75",
                                    path=incoherent[0],
                                )
                            ]
                        )
                tentative_control_world = _combined_world(current_world, accepted_writes)
                actions: list[ir.Instruction] = []
                for item in job.body:
                    if isinstance(item, ir.When):
                        if _condition(item.condition, current_world, job.bindings):
                            actions.extend(item.actions)
                    else:
                        actions.append(item)
                candidate_writes, candidate_observations = _apply_actions(
                    tuple(actions), current_world, tentative_control_world, job, actors
                )
                for path, value in candidate_writes.items():
                    if path in accepted_writes and accepted_writes[path] != value:
                        raise DiagnosticError([Diagnostic("E_CONFLICT", "control write conflicts with earlier job", path=path)])
                combined = dict(accepted_writes)
                for path, value in candidate_writes.items():
                    combined[path] = value
                projected = step(_combined_world(current_world, combined)).world
                if job.guard is not None and not _condition(job.guard, projected, job.bindings):
                    raise DiagnosticError([Diagnostic("E_CONSTRAINT", "projected job guard failed", job.guard.span)])
                for prior_job, prior_guard in accepted_guards:
                    if not _condition(prior_guard, projected, prior_job.bindings):
                        raise DiagnosticError([Diagnostic("E_CONSTRAINT", f"candidate invalidates guard of {prior_job.job_id}", job.guard.span if job.guard else None)])
                accepted_writes = combined
                if job.guard is not None:
                    accepted_guards.append((job, job.guard))
                observations.extend(
                    SchedulerObservation(next_tick, job.job_id, value)
                    for value in candidate_observations
                )
                events.append(SchedulerEvent(next_tick, "job_accepted", job.job_id, tuple((path, f"{value:.6f}") for path, value in sorted(candidate_writes.items()))))
            except DiagnosticError as exc:
                for diagnostic in exc.diagnostics:
                    diagnostics.append(SchedulerDiagnostic(next_tick, job.job_id, diagnostic))
                events.append(SchedulerEvent(next_tick, "job_rejected", job.job_id))
        controlled = _combined_world(current_world, accepted_writes)
        tick_result = step(controlled)
        current_world = tick_result.world
        for job in current_jobs:
            if job.expires_tick <= next_tick:
                events.append(SchedulerEvent(next_tick, "job_expired", job.job_id))
        current_jobs = tuple(job for job in current_jobs if job.expires_tick > next_tick)
        events.append(
            SchedulerEvent(
                next_tick,
                "tick_advanced",
                "",
                (("tick", str(next_tick)),),
            )
        )
    return StepResult(
        current_world,
        current_jobs,
        tuple(events),
        tuple(diagnostics),
        tuple(observations),
    )


def _paths_authorized(job: ActiveJob, actor: Actor) -> bool:
    try:
        for item in job.body:
            actions = item.actions if isinstance(item, ir.When) else (item,)
            if isinstance(item, ir.When):
                _authorize_condition(actor, item.condition)
            for action in actions:
                if isinstance(action, (ir.Channel, ir.Attune, ir.Reconcile)):
                    authorize(actor, action.target, write=True, span=action.span)
                    _authorize_expression(actor, action.value)
                elif isinstance(action, ir.Inspect):
                    _authorize_expression(actor, action.value)
        if job.guard is not None:
            _authorize_condition(actor, job.guard)
        return True
    except DiagnosticError:
        return False


def _job_domains(job: ActiveJob) -> tuple[str, ...]:
    domains: set[str] = set()
    for item in job.body:
        actions = item.actions if isinstance(item, ir.When) else (item,)
        if isinstance(item, ir.When):
            _condition_domains(item.condition, domains)
        for action in actions:
            if isinstance(action, (ir.Channel, ir.Attune, ir.Reconcile)):
                domains.add(".".join(action.target.split(".")[:2]))
                _expression_domains(action.value, domains)
            elif isinstance(action, ir.Inspect):
                _expression_domains(action.value, domains)
    if job.guard is not None:
        _condition_domains(job.guard, domains)
    return tuple(sorted(domains))


def _condition_domains(condition: ir.Condition, domains: set[str]) -> None:
    for comparison in condition.comparisons:
        _expression_domains(comparison.left, domains)
        _expression_domains(comparison.right, domains)


def _expression_domains(expression: ir.Expression, domains: set[str]) -> None:
    if isinstance(expression, (ir.Witness, ir.Recall)):
        domains.add(".".join(expression.path.split(".")[:2]))
    elif isinstance(expression, ir.Domain):
        domains.add(expression.path)
    elif isinstance(expression, ir.Unary):
        _expression_domains(expression.operand, domains)
    elif isinstance(expression, ir.Binary):
        _expression_domains(expression.left, domains)
        _expression_domains(expression.right, domains)


def _authorize_condition(actor: Actor, condition: ir.Condition) -> None:
    for item in condition.comparisons:
        _authorize_expression(actor, item.left)
        _authorize_expression(actor, item.right)


def _authorize_expression(actor: Actor, expression: ir.Expression) -> None:
    if isinstance(expression, (ir.Witness, ir.Recall)):
        authorize(actor, expression.path, write=False, span=expression.span)
    elif isinstance(expression, ir.Domain):
        authorize(actor, expression.path, write=False, span=expression.span)
    elif isinstance(expression, ir.Unary):
        _authorize_expression(actor, expression.operand)
    elif isinstance(expression, ir.Binary):
        _authorize_expression(actor, expression.left)
        _authorize_expression(actor, expression.right)
