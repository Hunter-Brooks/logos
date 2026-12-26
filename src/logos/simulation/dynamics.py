"""Pure deterministic tick dynamics and resource accounting."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from .model import (
    TickEvent,
    TickResult,
    WorldState,
    quantize,
)

PRESSURE_MIN = Decimal("70")
PRESSURE_MAX = Decimal("130")
TEMPERATURE_MIN = Decimal("240")
TEMPERATURE_MAX = Decimal("340")
STRESS_MIN = Decimal("0")
STRESS_MAX = Decimal("100")
RESERVE_MIN = Decimal("0")
RESERVE_MAX = Decimal("1000")


def _clamp(value: Decimal, lower: Decimal, upper: Decimal) -> Decimal:
    return min(max(value, lower), upper)


def step(world: WorldState) -> TickResult:
    """Compute one tick from an immutable pre-tick snapshot."""
    events: list[TickEvent] = []
    next_domains: list[DomainState] = []
    old_domains = {domain.domain_id: domain for domain in world.domains}

    for domain in world.domains:
        supply = domain.lattice.available
        (
            firmament_delivery,
            deep_delivery,
            wellspring_delivery,
            anchor_delivery,
            veil_delivery,
            choir_delivery,
            archive_delivery,
            loom_delivery,
        ) = (
            domain.effective_deliveries
        )
        wellspring_flow = domain.wellspring_flow_unquantized
        anchor_correction = domain.anchor_correction_unquantized
        veil_clarity = domain.veil_clarity_unquantized
        choir_effective_drift = domain.choir_effective_drift_unquantized
        archive_availability = domain.archive_availability_unquantized
        loom_integrity = domain.loom_integrity_unquantized
        efficiency = (
            domain.meridian.calibration
            if domain.meridian.online
            else Decimal("0.25")
        )
        neighbor_exchange = sum(
            (
                Decimal("0.04")
                * (
                    old_domains[neighbor_id].firmament.pressure
                    - domain.firmament.pressure
                )
                for neighbor_id in world.neighbors(
                    domain.domain_id, usable_only=True
                )
            ),
            Decimal("0"),
        )
        pressure_delta = (
            Decimal("0.6")
            - Decimal("0.04") * efficiency * firmament_delivery
            + neighbor_exchange
        )
        temperature_delta = (
            Decimal("0.1")
            + Decimal("0.01") * domain.deep.stress
            - Decimal("0.015") * efficiency * firmament_delivery
            - Decimal("0.005") * wellspring_flow
        )
        stress_delta = (
            Decimal("0.8")
            + Decimal("0.02")
            * abs(domain.firmament.pressure - Decimal("101"))
            - Decimal("0.05") * efficiency * deep_delivery
            - Decimal("0.015") * wellspring_flow
            + Decimal("0.01") * abs(domain.anchor.displacement)
        )
        next_domain = replace(
            domain,
            firmament=replace(
                domain.firmament,
                pressure=quantize(
                    _clamp(
                        domain.firmament.pressure + pressure_delta,
                        PRESSURE_MIN,
                        PRESSURE_MAX,
                    )
                ),
                temperature=quantize(
                    _clamp(
                        domain.firmament.temperature + temperature_delta,
                        TEMPERATURE_MIN,
                        TEMPERATURE_MAX,
                    )
                ),
            ),
            deep=replace(
                domain.deep,
                stress=quantize(
                    _clamp(
                        domain.deep.stress + stress_delta,
                        STRESS_MIN,
                        STRESS_MAX,
                    )
                ),
            ),
            wellspring=replace(
                domain.wellspring,
                reserve=quantize(
                    _clamp(
                        domain.wellspring.reserve
                        + domain.wellspring.recharge
                        - wellspring_flow,
                        RESERVE_MIN,
                        RESERVE_MAX,
                    )
                ),
            ),
            anchor=replace(
                domain.anchor,
                displacement=quantize(
                    _clamp(
                        domain.anchor.displacement
                        + domain.anchor.load
                        - (
                            anchor_correction
                            if domain.anchor.displacement
                            + domain.anchor.load
                            >= 0
                            else -anchor_correction
                        ),
                        Decimal("-100"),
                        Decimal("100"),
                    )
                ),
            ),
            choir=replace(
                domain.choir,
                phase=quantize(
                    (domain.choir.phase + choir_effective_drift) % Decimal("1")
                ),
            ),
            loom=replace(
                domain.loom,
                integrity=loom_integrity,
            ),
        )
        next_domains.append(next_domain)
        events.append(
            TickEvent(
                domain_id=domain.domain_id,
                tick=world.tick + 1,
                supply=supply,
                firmament_delivery=quantize(firmament_delivery),
                deep_delivery=quantize(deep_delivery),
                wellspring_delivery=quantize(wellspring_delivery),
                wellspring_flow=quantize(wellspring_flow),
                anchor_delivery=quantize(anchor_delivery),
                anchor_correction=quantize(anchor_correction),
                veil_delivery=quantize(veil_delivery),
                veil_clarity=quantize(veil_clarity),
                choir_delivery=quantize(choir_delivery),
                choir_effective_drift=quantize(choir_effective_drift),
                archive_delivery=quantize(archive_delivery),
                archive_availability=quantize(archive_availability),
                loom_delivery=quantize(loom_delivery),
                loom_integrity=quantize(loom_integrity),
            )
        )

    return TickResult(
        world=replace(world, tick=world.tick + 1, domains=tuple(next_domains)),
        events=tuple(events),
    )
