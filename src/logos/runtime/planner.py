"""Bounded finite RECONCILE planner using pure one-tick prediction."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from ..diagnostics import Diagnostic, DiagnosticError
from ..language.tokens import SourceSpan
from ..simulation.dynamics import step
from ..simulation.model import WorldState, quantize
from .controls import replace_control, split_domain

TOLERANCE = Decimal("0.1")


@dataclass(frozen=True, slots=True)
class Plan:
    target: str
    control_path: str
    allocation: Decimal
    previous_allocation: Decimal
    predicted_value: Decimal
    target_value: Decimal
    remaining_divergence: Decimal
    within_tolerance: bool


def _field_constraints(
    target: str, span: SourceSpan
) -> tuple[str, Decimal, Decimal, str]:
    domain_id, subsystem, field = split_domain(target)
    if subsystem == "firmament" and field == "pressure":
        return (
            f"{domain_id}.firmament.allocation",
            Decimal("70"),
            Decimal("130"),
            "pressure",
        )
    if subsystem == "deep" and field == "stress":
        return (
            f"{domain_id}.deep.allocation",
            Decimal("0"),
            Decimal("100"),
            "stress",
        )
    raise DiagnosticError(
        [
            Diagnostic(
                "E_UNRESOLVABLE",
                "RECONCILE supports pressure and stress only",
                span,
                path=target,
            )
        ]
    )


def reconcile(
    world: WorldState,
    target: str,
    desired: Decimal,
    *,
    span: SourceSpan,
) -> Plan:
    control_path, lower, upper, field = _field_constraints(target, span)
    domain_id, control_subsystem, _ = split_domain(control_path)
    domain = world.domain(domain_id)
    target_node = getattr(domain, "firmament" if field == "pressure" else "deep")
    if not domain.lattice.online:
        raise DiagnosticError(
            [Diagnostic("E_OFFLINE", "Lattice is offline", span, target)]
        )
    if not target_node.online:
        raise DiagnosticError(
            [Diagnostic("E_OFFLINE", "target node is offline", span, target)]
        )
    if desired < lower or desired > upper:
        raise DiagnosticError(
            [
                Diagnostic(
                    "E_RANGE",
                    f"target must be in [{lower}, {upper}]",
                    span,
                    target,
                )
            ]
        )

    current = (
        domain.firmament.allocation
        if control_subsystem == "firmament"
        else domain.deep.allocation
    )
    other = (
        domain.deep.allocation
        + domain.wellspring.allocation
        + domain.anchor.allocation
        + domain.veil.allocation
        + domain.choir.allocation
        + domain.archive.allocation
        + domain.loom.allocation
        if control_subsystem == "firmament"
        else domain.firmament.allocation
        + domain.wellspring.allocation
        + domain.anchor.allocation
        + domain.veil.allocation
        + domain.choir.allocation
        + domain.archive.allocation
        + domain.loom.allocation
    )
    remaining = domain.lattice.available - other
    if remaining < 0:
        raise DiagnosticError(
            [
                Diagnostic(
                    "E_CAPACITY",
                    "other requested allocation exceeds available supply",
                    span,
                    control_path,
                )
            ]
        )

    observed = (
        domain.firmament.pressure if field == "pressure" else domain.deep.stress
    )
    current_divergence = abs(observed - desired)
    if current_divergence <= TOLERANCE and current <= remaining:
        current_plan = _predict_plan(
            world, target, control_path, current, current, desired
        )
        return current_plan

    candidates = {Decimal(index) for index in range(int(remaining) + 1)}
    candidates.add(remaining)
    if current <= remaining:
        candidates.add(current)

    plans = [
        _predict_plan(world, target, control_path, candidate, current, desired)
        for candidate in sorted(candidates)
    ]
    best = min(
        plans,
        key=lambda item: (
            abs(item.predicted_value - item.target_value),
            abs(item.allocation - item.previous_allocation),
            item.allocation,
        ),
    )
    if best.remaining_divergence >= current_divergence:
        raise DiagnosticError(
            [
                Diagnostic(
                    "E_UNRESOLVABLE",
                    "no feasible one-tick allocation improves the divergence",
                    span,
                    target,
                )
            ]
        )
    return best


def _predict_plan(
    world: WorldState,
    target: str,
    control_path: str,
    allocation: Decimal,
    current: Decimal,
    desired: Decimal,
) -> Plan:
    projected = step(replace_control(world, control_path, allocation)).world
    domain_id, subsystem, field = split_domain(target)
    domain = projected.domain(domain_id)
    predicted = getattr(getattr(domain, subsystem), field)
    remaining = abs(quantize(predicted) - quantize(desired))
    return Plan(
        target=target,
        control_path=control_path,
        allocation=quantize(allocation),
        previous_allocation=quantize(current),
        predicted_value=quantize(predicted),
        target_value=quantize(desired),
        remaining_divergence=quantize(remaining),
        within_tolerance=remaining <= TOLERANCE,
    )
