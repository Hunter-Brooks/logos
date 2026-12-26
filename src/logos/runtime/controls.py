"""Atomic control validation and immutable world updates."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from ..diagnostics import Diagnostic, DiagnosticError
from ..language.tokens import SourceSpan
from ..simulation.model import WorldState, quantize


def split_domain(path: str) -> tuple[str, str, str]:
    parts = path.split(".")
    if len(parts) != 4:
        raise ValueError(f"invalid control path {path!r}")
    return ".".join(parts[:2]), parts[2], parts[3]


def replace_control(world: WorldState, path: str, value: Decimal) -> WorldState:
    domain_id, subsystem, field = split_domain(path)
    domain = world.domain(domain_id)
    if subsystem == "firmament" and field == "allocation":
        domain = replace(
            domain,
            firmament=replace(domain.firmament, allocation=quantize(value)),
        )
    elif subsystem == "deep" and field == "allocation":
        domain = replace(
            domain,
            deep=replace(domain.deep, allocation=quantize(value)),
        )
    elif subsystem == "meridian" and field == "calibration":
        domain = replace(
            domain,
            meridian=replace(domain.meridian, calibration=quantize(value)),
        )
    elif subsystem == "wellspring" and field == "allocation":
        domain = replace(
            domain,
            wellspring=replace(domain.wellspring, allocation=quantize(value)),
        )
    elif subsystem == "anchor" and field == "allocation":
        domain = replace(
            domain,
            anchor=replace(domain.anchor, allocation=quantize(value)),
        )
    elif subsystem == "veil" and field == "allocation":
        domain = replace(
            domain,
            veil=replace(domain.veil, allocation=quantize(value)),
        )
    elif subsystem == "choir" and field == "allocation":
        domain = replace(
            domain,
            choir=replace(domain.choir, allocation=quantize(value)),
        )
    elif subsystem == "archive" and field == "allocation":
        domain = replace(
            domain,
            archive=replace(domain.archive, allocation=quantize(value)),
        )
    elif subsystem == "loom" and field == "allocation":
        domain = replace(
            domain,
            loom=replace(domain.loom, allocation=quantize(value)),
        )
    else:
        raise ValueError(f"path is not a writable control: {path}")
    return replace(
        world,
        domains=tuple(
            domain if item.domain_id == domain_id else item
            for item in world.domains
        ),
    )


def validate_control(
    world: WorldState,
    path: str,
    value: Decimal,
    *,
    span: SourceSpan,
) -> None:
    domain_id, subsystem, field = split_domain(path)
    domain = world.domain(domain_id)
    node = getattr(domain, subsystem)
    if not node.online:
        raise DiagnosticError(
            [Diagnostic("E_OFFLINE", "target node is offline", span, path)]
        )
    if subsystem == "meridian":
        if value < 0 or value > 1:
            raise DiagnosticError(
                [Diagnostic("E_RANGE", "calibration must be in [0, 1]", span, path)]
            )
        return
    if not domain.lattice.online:
        raise DiagnosticError(
            [Diagnostic("E_OFFLINE", "Lattice is offline", span, path)]
        )
    if field != "allocation":
        raise DiagnosticError(
            [Diagnostic("E_TYPE", "target is not an allocation", span, path)]
        )
    if value < 0 or value > domain.lattice.capacity:
        raise DiagnosticError(
            [
                Diagnostic(
                    "E_RANGE",
                    f"allocation must be in [0, {domain.lattice.capacity}]",
                    span,
                    path,
                )
            ]
        )
    firmament = value if subsystem == "firmament" else domain.firmament.allocation
    deep = value if subsystem == "deep" else domain.deep.allocation
    wellspring = (
        value if subsystem == "wellspring" else domain.wellspring.allocation
    )
    anchor = value if subsystem == "anchor" else domain.anchor.allocation
    veil = value if subsystem == "veil" else domain.veil.allocation
    choir = value if subsystem == "choir" else domain.choir.allocation
    archive = value if subsystem == "archive" else domain.archive.allocation
    loom = value if subsystem == "loom" else domain.loom.allocation
    if (
        firmament + deep + wellspring + anchor + veil + choir + archive + loom
        > domain.lattice.available
    ):
        raise DiagnosticError(
            [
                Diagnostic(
                    "E_CAPACITY",
                    f"combined allocation exceeds supply {domain.lattice.available}",
                    span,
                    path,
                )
            ]
        )
