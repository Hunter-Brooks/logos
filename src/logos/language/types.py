"""Static LOGOS type system."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class TypeKind(Enum):
    SCALAR = auto()
    MEASURE = auto()
    BOOLEAN = auto()
    DOMAIN = auto()
    TICK = auto()


@dataclass(frozen=True, slots=True)
class LogosType:
    kind: TypeKind
    unit: str | None = None

    def __post_init__(self) -> None:
        if self.kind is TypeKind.MEASURE and self.unit is None:
            raise ValueError("measure type requires a unit")
        if self.kind is not TypeKind.MEASURE and self.unit is not None:
            raise ValueError("only measures have units")

    @property
    def numeric(self) -> bool:
        return self.kind in (TypeKind.SCALAR, TypeKind.MEASURE)

    def display(self) -> str:
        if self.kind is TypeKind.MEASURE:
            return f"Measure[{self.unit}]"
        return self.kind.name.title()


SCALAR = LogosType(TypeKind.SCALAR)
BOOLEAN = LogosType(TypeKind.BOOLEAN)
DOMAIN = LogosType(TypeKind.DOMAIN)
