"""Stable diagnostics shared by language and runtime layers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Iterable

if TYPE_CHECKING:
    from .language.tokens import SourceSpan


@dataclass(frozen=True, slots=True)
class Diagnostic:
    code: str
    message: str
    span: SourceSpan | None = None
    path: str | None = None

    def __str__(self) -> str:
        location = ""
        if self.span is not None:
            location = (
                f" at {self.span.start_line}:{self.span.start_column}"
                f"-{self.span.end_line}:{self.span.end_column}"
            )
        suffix = f" [{self.path}]" if self.path else ""
        return f"{self.code}{location}{suffix}: {self.message}"


class DiagnosticError(Exception):
    def __init__(self, diagnostics: Iterable[Diagnostic]):
        self.diagnostics = tuple(diagnostics)
        super().__init__("; ".join(str(item) for item in self.diagnostics))
