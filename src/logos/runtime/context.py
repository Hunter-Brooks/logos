"""Typed execution results and the Phase 3 runtime API."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Mapping

from ..diagnostics import Diagnostic, DiagnosticError
from ..language.ir import Program
from ..simulation.model import WorldState
from .authority import ACTORS, Actor, actor_named
from .scheduler import ActiveJob, StepResult, advance


@dataclass(frozen=True, slots=True)
class RuntimeValue:
    type_name: str
    value: Decimal | bool | str
    unit: str | None = None
    path: str | None = None
    tick: int | None = None


@dataclass(frozen=True, slots=True)
class ControlEvent:
    operation: str
    actor: str
    path: str
    previous: Decimal | None
    requested: Decimal
    predicted: Decimal | None = None
    remaining_divergence: Decimal | None = None


@dataclass(frozen=True, slots=True)
class JobEvent:
    operation: str
    actor: str
    job_id: str


@dataclass(frozen=True, slots=True)
class ExecutionResult:
    world: WorldState
    observations: tuple[RuntimeValue, ...] = ()
    diagnostics: tuple[Diagnostic, ...] = ()
    events: tuple[ControlEvent, ...] = ()
    jobs: tuple[ActiveJob, ...] = ()
    job_events: tuple[JobEvent, ...] = ()

    @property
    def success(self) -> bool:
        return not self.diagnostics


def execute(
    program: Program,
    world: WorldState,
    actor: str | Actor = "caretaker",
    jobs: tuple[ActiveJob, ...] = (),
    actors: Mapping[str, Actor] = ACTORS,
) -> ExecutionResult:
    from .executor import run_program

    return run_program(program, world, actor, jobs, actors)


def compile_and_execute(
    source: str,
    world: WorldState,
    actor: str | Actor = "caretaker",
    jobs: tuple[ActiveJob, ...] = (),
    actors: Mapping[str, Actor] = ACTORS,
) -> ExecutionResult:
    try:
        from .executor import compile_source

        program = compile_source(source, world)
        if isinstance(actor, str):
            actor_named(actor)
    except DiagnosticError as exc:
        return ExecutionResult(world=world, diagnostics=exc.diagnostics)
    return execute(program, world, actor, jobs, actors)


def step_runtime(
    world: WorldState,
    jobs: tuple[ActiveJob, ...] = (),
    ticks: int = 1,
    actors: Mapping[str, Actor] = ACTORS,
) -> StepResult:
    try:
        return advance(world, jobs, actors, ticks)
    except DiagnosticError:
        raise
