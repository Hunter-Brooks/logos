"""Mock local authority profiles used by the MVP runtime."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from ..diagnostics import Diagnostic, DiagnosticError
from ..language.tokens import SourceSpan


@dataclass(frozen=True, slots=True)
class Actor:
    name: str
    read_domains: frozenset[str]
    write_domains: frozenset[str]
    priority: int


_ALL = frozenset(("domain.001", "domain.002", "domain.003"))
ACTORS: Mapping[str, Actor] = {
    "observer": Actor("observer", _ALL, frozenset(), 0),
    "caretaker": Actor("caretaker", frozenset(("domain.001",)), frozenset(("domain.001",)), 10),
    "caretaker_peer": Actor("caretaker_peer", frozenset(("domain.001",)), frozenset(("domain.001",)), 10),
    "administrator": Actor("administrator", _ALL, _ALL, 20),
}


def actor_named(name: str) -> Actor:
    try:
        return ACTORS[name]
    except KeyError as exc:
        raise DiagnosticError([Diagnostic("E_AUTH", f"unknown actor {name!r}")]) from exc


def authorize(
    actor: Actor,
    path: str,
    *,
    write: bool,
    span: SourceSpan | None = None,
) -> None:
    domain_id = ".".join(path.split(".")[:2])
    allowed = actor.write_domains if write else actor.read_domains
    if domain_id not in allowed:
        action = "control" if write else "read"
        raise DiagnosticError(
            [
                Diagnostic(
                    "E_AUTH",
                    f"actor {actor.name!r} cannot {action} this domain",
                    span,
                    path,
                )
            ]
        )
