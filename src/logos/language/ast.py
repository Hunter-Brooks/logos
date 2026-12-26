"""Immutable syntax tree produced by the parser."""

from __future__ import annotations

from dataclasses import dataclass

from .tokens import SourceSpan


@dataclass(frozen=True, slots=True)
class Node:
    span: SourceSpan


@dataclass(frozen=True, slots=True)
class Path(Node):
    segments: tuple[str, ...]

    @property
    def text(self) -> str:
        return ".".join(self.segments)


@dataclass(frozen=True, slots=True)
class Expression(Node):
    pass


@dataclass(frozen=True, slots=True)
class Literal(Expression):
    text: str
    unit: str | None


@dataclass(frozen=True, slots=True)
class BooleanLiteral(Expression):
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
    path: Path


@dataclass(frozen=True, slots=True)
class Recall(Expression):
    epoch: Path
    path: Path


@dataclass(frozen=True, slots=True)
class Delimit(Expression):
    path: Path


@dataclass(frozen=True, slots=True)
class Statement(Node):
    pass


@dataclass(frozen=True, slots=True)
class Let(Statement):
    name: str
    value: Expression


@dataclass(frozen=True, slots=True)
class Inspect(Statement):
    value: Expression


@dataclass(frozen=True, slots=True)
class Channel(Statement):
    value: Expression
    target: Path


@dataclass(frozen=True, slots=True)
class Attune(Statement):
    target: Path
    value: Expression


@dataclass(frozen=True, slots=True)
class Reconcile(Statement):
    target: Path
    value: Expression


@dataclass(frozen=True, slots=True)
class Release(Statement):
    name: str


@dataclass(frozen=True, slots=True)
class Comparison(Node):
    operator: str
    left: Expression
    right: Expression


@dataclass(frozen=True, slots=True)
class Condition(Node):
    comparisons: tuple[Comparison, ...]


@dataclass(frozen=True, slots=True)
class When(Node):
    condition: Condition
    actions: tuple[Statement, ...]


@dataclass(frozen=True, slots=True)
class Sustain(Statement):
    name: str
    every: int
    duration: int
    body: tuple[Statement | When, ...]
    guard: Condition | None


@dataclass(frozen=True, slots=True)
class Program(Node):
    statements: tuple[Statement, ...]
