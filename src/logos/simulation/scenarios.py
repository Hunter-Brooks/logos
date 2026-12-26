"""Reproducible in-memory Phase 1 scenario fixtures."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from .model import (
    DomainState,
    EpochReference,
    FirmamentState,
    MeridianState,
    LatticeState,
    SubsurfaceState,
    WellspringState,
    AnchorState,
    VeilState,
    ChoirState,
    ArchiveState,
    LoomState,
    WorldState,
)
from .topology import DEFAULT_ADJACENCY

SCENARIOS = (
    "base",
    "scarcity",
    "disconnected",
    "degraded-sync",
    "missing-epoch",
    "anchor-drift",
    "veil-obscured",
    "choir-desync",
    "archive-degraded",
    "loom-fractured",
)


def _domain(domain_id: str, pressure: str, stress: str) -> DomainState:
    return DomainState(
        domain_id=domain_id,
        lattice=LatticeState(Decimal("80"), Decimal("0.90")),
        firmament=FirmamentState(
            Decimal("30"), Decimal(pressure), Decimal("290")
        ),
        deep=SubsurfaceState(Decimal("30"), Decimal(stress)),
        meridian=MeridianState(Decimal("0.90")),
        wellspring=WellspringState(
            Decimal("0"),
            Decimal("500"),
            Decimal("20"),
            Decimal("4"),
        ),
        anchor=AnchorState(Decimal("0"), Decimal("0"), Decimal("0")),
        veil=VeilState(Decimal("0"), Decimal("0")),
        choir=ChoirState(Decimal("0"), Decimal("0"), Decimal("0")),
        archive=ArchiveState(Decimal("0"), Decimal("1"), 3),
        loom=LoomState(Decimal("0"), Decimal("0"), Decimal("1")),
    )


def create_world(scenario: str = "base") -> WorldState:
    """Build one of the documented deterministic fixtures."""
    if scenario not in SCENARIOS:
        raise ValueError(f"unknown scenario: {scenario}")

    domains = (
        _domain("domain.001", "106", "30"),
        _domain("domain.002", "101", "20"),
        _domain("domain.003", "98", "25"),
    )
    references = tuple(
        EpochReference(
            "epoch.714", domain.domain_id, Decimal("101"), Decimal("288"), Decimal("20")
        )
        for domain in domains
    )

    if scenario == "scarcity":
        domains = (
            replace(
                domains[0],
                lattice=replace(domains[0].lattice, integrity=Decimal("0.40")),
            ),
            *domains[1:],
        )
    elif scenario == "disconnected":
        domains = (
            domains[0],
            replace(
                domains[1],
                firmament=replace(domains[1].firmament, online=False),
            ),
            domains[2],
        )
    elif scenario == "degraded-sync":
        domains = (
            replace(
                domains[0],
                meridian=replace(domains[0].meridian, online=False),
            ),
            *domains[1:],
        )
    elif scenario == "missing-epoch":
        references = ()
    elif scenario == "anchor-drift":
        domains = (
            replace(
                domains[0],
                anchor=replace(domains[0].anchor, load=Decimal("4")),
            ),
            *domains[1:],
        )
    elif scenario == "veil-obscured":
        domains = (
            replace(
                domains[0],
                veil=replace(domains[0].veil, interference=Decimal("0.80")),
            ),
            *domains[1:],
        )
    elif scenario == "choir-desync":
        domains = (
            replace(
                domains[0],
                choir=replace(domains[0].choir, drift=Decimal("0.60")),
            ),
            *domains[1:],
        )
    elif scenario == "archive-degraded":
        domains = (
            replace(
                domains[0],
                archive=replace(domains[0].archive, integrity=Decimal("0.20")),
            ),
            *domains[1:],
        )
        references = tuple(
            replace(reference, integrity=Decimal("0.40"))
            if reference.domain_id == "domain.001"
            else reference
            for reference in references
        )
    elif scenario == "loom-fractured":
        domains = (
            domains[0],
            replace(
                domains[1],
                loom=replace(
                    domains[1].loom,
                    tension=Decimal("1"),
                    integrity=Decimal("0.50"),
                ),
            ),
            domains[2],
        )

    return WorldState(0, domains, references, DEFAULT_ADJACENCY)
