"""Read-only evaluation plus Phase 3 controls and reconciliation."""

from __future__ import annotations

from decimal import Decimal
from typing import Mapping

from ..diagnostics import Diagnostic, DiagnosticError
from ..language.checker import check
from ..language import ir
from ..language.lexer import tokenize
from ..language.parser import parse
from ..simulation.model import DomainNotOnlineError, WorldState, quantize
from .authority import ACTORS, Actor, actor_named, authorize
from .controls import replace_control, validate_control
from .context import ControlEvent, ExecutionResult, JobEvent, RuntimeValue
from .planner import reconcile
from .scheduler import ActiveJob, CapturedValue


def compile_source(source: str, world: WorldState | None = None) -> ir.Program:
    """Parse, fully check, and lower source before runtime effects."""
    return check(parse(tokenize(source)), world)


class _Evaluator:
    def __init__(self, world: WorldState, actor: Actor):
        self.world = world
        self.actor = actor
        self.bindings: dict[str, RuntimeValue] = {}

    def evaluate(self, expression: ir.Expression) -> RuntimeValue:
        if isinstance(expression, ir.Number):
            return RuntimeValue(
                expression.result_type.display(),
                expression.value,
                expression.unit,
                tick=self.world.tick,
            )
        if isinstance(expression, ir.Bool):
            return RuntimeValue("Boolean", expression.value, tick=self.world.tick)
        if isinstance(expression, ir.Name):
            return self.bindings[expression.name]
        if isinstance(expression, ir.Domain):
            authorize(self.actor, expression.path, write=False, span=expression.span)
            self.world.domain(expression.path)
            return RuntimeValue(
                "Domain", expression.path, path=expression.path, tick=self.world.tick
            )
        if isinstance(expression, ir.Witness):
            authorize(self.actor, expression.path, write=False, span=expression.span)
            if self.world.observation_obscured(expression.path):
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
                observation = self.world.witness(expression.path)
            except DomainNotOnlineError as exc:
                raise DiagnosticError(
                    [Diagnostic("E_OFFLINE", "node is offline", expression.span, expression.path)]
                ) from exc
            return RuntimeValue(
                expression.result_type.display(),
                observation.value,
                observation.unit,
                expression.path,
                observation.tick,
            )
        if isinstance(expression, ir.Recall):
            return self._recall(expression)
        if isinstance(expression, ir.Unary):
            operand = self.evaluate(expression.operand)
            if not isinstance(operand.value, Decimal):
                raise RuntimeError("checker admitted nonnumeric unary operation")
            return RuntimeValue(
                expression.result_type.display(),
                -operand.value,
                operand.unit,
                operand.path,
                operand.tick,
            )
        if isinstance(expression, ir.Binary):
            return self._binary(expression)
        raise RuntimeError(f"unsupported IR expression {type(expression).__name__}")

    def _binary(self, expression: ir.Binary) -> RuntimeValue:
        left = self.evaluate(expression.left)
        right = self.evaluate(expression.right)
        if not isinstance(left.value, Decimal) or not isinstance(right.value, Decimal):
            raise RuntimeError("checker admitted nonnumeric arithmetic")
        if expression.operator == "+":
            result = left.value + right.value
        elif expression.operator == "-":
            result = left.value - right.value
        elif expression.operator == "*":
            result = left.value * right.value
        elif expression.operator == "/":
            if right.value == 0:
                raise DiagnosticError(
                    [Diagnostic("E_TYPE", "division by zero", expression.span)]
                )
            result = left.value / right.value
        else:
            raise RuntimeError(f"unknown operator {expression.operator}")
        return RuntimeValue(
            expression.result_type.display(),
            result,
            expression.result_type.unit,
            tick=self.world.tick,
        )

    def _recall(self, expression: ir.Recall) -> RuntimeValue:
        authorize(self.actor, expression.path, write=False, span=expression.span)
        parts = expression.path.split(".")
        domain = self.world.domain(".".join(parts[:2]))
        if not domain.archive.online:
            raise DiagnosticError(
                [
                    Diagnostic(
                        "E_OFFLINE",
                        "Archive node is offline",
                        expression.span,
                        expression.path,
                    )
                ]
            )
        if domain.archive_availability < Decimal("0.5"):
            raise DiagnosticError(
                [
                    Diagnostic(
                        "E_REFERENCE",
                        "Archive availability is below the retrieval threshold",
                        expression.span,
                        expression.path,
                    )
                ]
            )
        reference = next(
            (
                item
                for item in self.world.references
                if item.epoch_id == expression.epoch
                and item.domain_id == ".".join(parts[:2])
            ),
            None,
        )
        if reference is None:
            raise DiagnosticError(
                [
                    Diagnostic(
                        "E_REFERENCE",
                        f"reference {expression.epoch} is unavailable",
                        expression.span,
                        expression.path,
                    )
                ]
            )
        field_name = parts[3]
        if field_name not in reference.fields:
            raise DiagnosticError(
                [
                    Diagnostic(
                        "E_REFERENCE",
                        "epoch does not contain that field",
                        expression.span,
                        expression.path,
                    )
                ]
            )
        if reference.integrity < Decimal("0.5"):
            raise DiagnosticError(
                [
                    Diagnostic(
                        "E_REFERENCE",
                        "reference integrity is below the retrieval threshold",
                        expression.span,
                        expression.path,
                    )
                ]
            )
        values = {
            ("firmament", "pressure"): (reference.pressure, "kPa"),
            ("firmament", "temperature"): (reference.temperature, "K"),
            ("deep", "stress"): (reference.stress, "SU"),
        }
        key = tuple(parts[2:])
        if key not in values:
            raise DiagnosticError(
                [
                    Diagnostic(
                        "E_REFERENCE",
                        "epoch does not contain that observation",
                        expression.span,
                        expression.path,
                    )
                ]
            )
        value, unit = values[key]
        return RuntimeValue(
            expression.result_type.display(),
            value,
            unit,
            expression.path,
            0,
        )

    def stored(self, value: RuntimeValue) -> RuntimeValue:
        if isinstance(value.value, Decimal):
            return RuntimeValue(
                value.type_name,
                quantize(value.value),
                value.unit,
                value.path,
                self.world.tick,
            )
        return value


def run_program(
    program: ir.Program,
    world: WorldState,
    actor: str | Actor,
    jobs: tuple[ActiveJob, ...] = (),
    actors: Mapping[str, Actor] = ACTORS,
) -> ExecutionResult:
    try:
        resolved_actor = actors.get(actor) if isinstance(actor, str) else actor
        if resolved_actor is None:
            raise DiagnosticError([Diagnostic("E_AUTH", f"unknown actor {actor!r}")])
    except DiagnosticError as exc:
        return ExecutionResult(world, diagnostics=exc.diagnostics, jobs=jobs)
    evaluator = _Evaluator(world, resolved_actor)
    observations: list[RuntimeValue] = []
    events: list[ControlEvent] = []
    job_events: list[JobEvent] = []
    active_jobs = list(jobs)
    for instruction in program.instructions:
        try:
            if isinstance(instruction, ir.Let):
                evaluator.bindings[instruction.name] = evaluator.stored(
                    evaluator.evaluate(instruction.value)
                )
                continue
            if isinstance(instruction, ir.Inspect):
                value = evaluator.stored(
                    evaluator.evaluate(instruction.value)
                )
                observations.append(value)
                continue
            if isinstance(instruction, ir.Channel):
                value = evaluator.stored(evaluator.evaluate(instruction.value))
                assert isinstance(value.value, Decimal)
                authorize(
                    resolved_actor,
                    instruction.target,
                    write=True,
                    span=instruction.span,
                )
                amount = quantize(value.value)
                validate_control(
                    evaluator.world,
                    instruction.target,
                    amount,
                    span=instruction.span,
                )
                previous = evaluator.world.witness(instruction.target).value
                assert isinstance(previous, Decimal)
                evaluator.world = replace_control(
                    evaluator.world, instruction.target, amount
                )
                events.append(
                    ControlEvent(
                        "CHANNEL",
                        resolved_actor.name,
                        instruction.target,
                        previous,
                        amount,
                    )
                )
                continue
            if isinstance(instruction, ir.Attune):
                value = evaluator.stored(evaluator.evaluate(instruction.value))
                assert isinstance(value.value, Decimal)
                authorize(
                    resolved_actor,
                    instruction.target,
                    write=True,
                    span=instruction.span,
                )
                amount = quantize(value.value)
                validate_control(
                    evaluator.world,
                    instruction.target,
                    amount,
                    span=instruction.span,
                )
                previous = evaluator.world.witness(instruction.target).value
                assert isinstance(previous, Decimal)
                evaluator.world = replace_control(
                    evaluator.world, instruction.target, amount
                )
                events.append(
                    ControlEvent(
                        "ATTUNE",
                        resolved_actor.name,
                        instruction.target,
                        previous,
                        amount,
                    )
                )
                continue
            if isinstance(instruction, ir.Reconcile):
                value = evaluator.stored(evaluator.evaluate(instruction.value))
                assert isinstance(value.value, Decimal)
                authorize(
                    resolved_actor,
                    instruction.target,
                    write=True,
                    span=instruction.span,
                )
                plan = reconcile(
                    evaluator.world,
                    instruction.target,
                    quantize(value.value),
                    span=instruction.span,
                )
                evaluator.world = replace_control(
                    evaluator.world, plan.control_path, plan.allocation
                )
                events.append(
                    ControlEvent(
                        "RECONCILE",
                        resolved_actor.name,
                        instruction.target,
                        plan.previous_allocation,
                        plan.allocation,
                        plan.predicted_value,
                        plan.remaining_divergence,
                    )
                )
                continue
            if isinstance(instruction, ir.Sustain):
                if any(job.job_id == instruction.name for job in active_jobs):
                    raise DiagnosticError(
                        [Diagnostic("E_JOB", f"job {instruction.name!r} already exists", instruction.span)]
                    )
                if len(active_jobs) >= 100:
                    raise DiagnosticError(
                        [Diagnostic("E_LIMIT", "active job limit exceeded", instruction.span)]
                    )
                _authorize_job(resolved_actor, instruction)
                captured = {
                    name: CapturedValue(
                        value.type_name,
                        value.value,
                        value.unit,
                        value.path,
                        value.tick,
                    )
                    for name, value in evaluator.bindings.items()
                }
                active_jobs.append(
                    ActiveJob(
                        job_id=instruction.name,
                        owner=resolved_actor.name,
                        priority=resolved_actor.priority,
                        every=instruction.every,
                        registered_tick=evaluator.world.tick,
                        expires_tick=evaluator.world.tick + instruction.duration,
                        body=instruction.body,
                        guard=instruction.guard,
                        bindings=captured,
                    )
                )
                job_events.append(JobEvent("REGISTERED", resolved_actor.name, instruction.name))
                continue
            if isinstance(instruction, ir.Release):
                matching = next(
                    (job for job in active_jobs if job.job_id == instruction.name),
                    None,
                )
                if matching is None:
                    raise DiagnosticError(
                        [Diagnostic("E_JOB", f"unknown active job {instruction.name!r}", instruction.span)]
                    )
                if (
                    matching.owner != resolved_actor.name
                    and resolved_actor.name != "administrator"
                ):
                    raise DiagnosticError(
                        [Diagnostic("E_AUTH", "job can only be released by its owner or administrator", instruction.span)]
                    )
                active_jobs.remove(matching)
                job_events.append(JobEvent("RELEASED", resolved_actor.name, instruction.name))
                continue
        except DiagnosticError as exc:
            return ExecutionResult(
                evaluator.world,
                tuple(observations),
                exc.diagnostics,
                tuple(events),
                tuple(active_jobs),
                tuple(job_events),
            )
        operation = type(instruction).__name__.upper()
        return ExecutionResult(
            evaluator.world,
            tuple(observations),
            (
                Diagnostic(
                    "E_UNSUPPORTED",
                    f"{operation} is not executable in Phase 3",
                    instruction.span,
                ),
            ),
            tuple(events),
            tuple(active_jobs),
            tuple(job_events),
        )
    return ExecutionResult(
        evaluator.world,
        tuple(observations),
        events=tuple(events),
        jobs=tuple(active_jobs),
        job_events=tuple(job_events),
    )


def _authorize_job(actor: Actor, job: ir.Sustain) -> None:
    for item in job.body:
        if isinstance(item, ir.When):
            _authorize_condition(actor, item.condition)
            for action in item.actions:
                _authorize_action(actor, action)
        else:
            _authorize_action(actor, item)
    if job.guard is not None:
        _authorize_condition(actor, job.guard)


def _authorize_action(actor: Actor, action: ir.Instruction) -> None:
    if isinstance(action, (ir.Channel, ir.Attune, ir.Reconcile)):
        target = action.target
        authorize(actor, target, write=True, span=action.span)
        expressions = (action.value,)
    elif isinstance(action, ir.Inspect):
        expressions = (action.value,)
    else:
        raise DiagnosticError([Diagnostic("E_JOB", "unsupported job action", action.span)])
    for expression in expressions:
        _authorize_expression(actor, expression)


def _authorize_condition(actor: Actor, condition: ir.Condition) -> None:
    for comparison in condition.comparisons:
        _authorize_expression(actor, comparison.left)
        _authorize_expression(actor, comparison.right)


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
