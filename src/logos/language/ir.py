"""Versioned typed intermediate representation."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from .tokens import SourceSpan
from .types import LogosType

IR_VERSION = 1


@dataclass(frozen=True, slots=True)
class IRNode:
    span: SourceSpan


@dataclass(frozen=True, slots=True)
class Expression(IRNode):
    result_type: LogosType


@dataclass(frozen=True, slots=True)
class Number(Expression):
    value: Decimal
    unit: str | None


@dataclass(frozen=True, slots=True)
class Bool(Expression):
    value: bool


@dataclass(frozen=True, slots=True)
class Name(Expression):
    name: str


@dataclass(frozen=True, slots=True)
class Unary(Expression):
    operand: Expression


@dataclass(frozen=True, slots=True)
class Binary(Expression):
    operator: str
    left: Expression
    right: Expression


@dataclass(frozen=True, slots=True)
class Witness(Expression):
    path: str


@dataclass(frozen=True, slots=True)
class Recall(Expression):
    epoch: str
    path: str


@dataclass(frozen=True, slots=True)
class Domain(Expression):
    path: str


@dataclass(frozen=True, slots=True)
class Instruction(IRNode):
    pass


@dataclass(frozen=True, slots=True)
class Let(Instruction):
    name: str
    value: Expression


@dataclass(frozen=True, slots=True)
class Inspect(Instruction):
    value: Expression


@dataclass(frozen=True, slots=True)
class Channel(Instruction):
    value: Expression
    target: str


@dataclass(frozen=True, slots=True)
class Attune(Instruction):
    target: str
    value: Expression


@dataclass(frozen=True, slots=True)
class Reconcile(Instruction):
    target: str
    value: Expression


@dataclass(frozen=True, slots=True)
class Release(Instruction):
    name: str


@dataclass(frozen=True, slots=True)
class Comparison(IRNode):
    operator: str
    left: Expression
    right: Expression


@dataclass(frozen=True, slots=True)
class Condition(IRNode):
    comparisons: tuple[Comparison, ...]


@dataclass(frozen=True, slots=True)
class When(IRNode):
    condition: Condition
    actions: tuple[Instruction, ...]


@dataclass(frozen=True, slots=True)
class Sustain(Instruction):
    name: str
    every: int
    duration: int
    body: tuple[Instruction | When, ...]
    guard: Condition | None


@dataclass(frozen=True, slots=True)
class Program(IRNode):
    instructions: tuple[Instruction, ...]
    version: int = IR_VERSION
