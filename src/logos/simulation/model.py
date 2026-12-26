"""Typed immutable state and observations for the planetary simulation."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN

QUANTUM = Decimal("0.000001")


def as_decimal(value: Decimal | int | str, field: str) -> Decimal:
    """Create a finite Decimal without accepting imprecise binary floats."""
    if isinstance(value, float):
        raise TypeError(f"{field} does not accept float values")
    try:
        result = Decimal(value) if not isinstance(value, Decimal) else value
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be a valid decimal") from exc
    if not result.is_finite():
        raise ValueError(f"{field} must be finite")
    return result


def quantize(value: Decimal | int | str) -> Decimal:
    """Quantize a model value to six places with ties going to even."""
    return as_decimal(value, "value").quantize(QUANTUM, rounding=ROUND_HALF_EVEN)


def _require_range(
    value: Decimal, name: str, lower: Decimal, upper: Decimal
) -> None:
    if value < lower or value > upper:
        raise ValueError(f"{name} must be in [{lower}, {upper}]")


def _require_decimal(
    value: Decimal | int | str,
    name: str,
    lower: Decimal,
    upper: Decimal,
) -> Decimal:
    result = as_decimal(value, name)
    _require_range(result, name, lower, upper)
    return quantize(result)


class DomainNotOnlineError(RuntimeError):
    """A non-online field was requested from an offline subsystem node."""


@dataclass(frozen=True, slots=True)
class LatticeState:
    capacity: Decimal
    integrity: Decimal
    online: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "capacity",
            _require_decimal(
                self.capacity, "lattice.capacity", Decimal("0"), Decimal("1000000")
            ),
        )
        object.__setattr__(
            self,
            "integrity",
            _require_decimal(
                self.integrity, "lattice.integrity", Decimal("0"), Decimal("1")
            ),
        )
        if not isinstance(self.online, bool):
            raise TypeError("lattice.online must be bool")

    @property
    def available(self) -> Decimal:
        supply = self.capacity * self.integrity if self.online else Decimal("0")
        return quantize(supply)


@dataclass(frozen=True, slots=True)
class FirmamentState:
    allocation: Decimal
    pressure: Decimal
    temperature: Decimal
    online: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "allocation",
            _require_decimal(
                self.allocation,
                "firmament.allocation",
                Decimal("0"),
                Decimal("1000000"),
            ),
        )
        object.__setattr__(
            self,
            "pressure",
            _require_decimal(
                self.pressure, "firmament.pressure", Decimal("70"), Decimal("130")
            ),
        )
        object.__setattr__(
            self,
            "temperature",
            _require_decimal(
                self.temperature,
                "firmament.temperature",
                Decimal("240"),
                Decimal("340"),
            ),
        )
        if not isinstance(self.online, bool):
            raise TypeError("firmament.online must be bool")


@dataclass(frozen=True, slots=True)
class SubsurfaceState:
    allocation: Decimal
    stress: Decimal
    online: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "allocation",
            _require_decimal(
                self.allocation, "deep.allocation", Decimal("0"), Decimal("1000000")
            ),
        )
        object.__setattr__(
            self,
            "stress",
            _require_decimal(self.stress, "deep.stress", Decimal("0"), Decimal("100")),
        )
        if not isinstance(self.online, bool):
            raise TypeError("deep.online must be bool")


@dataclass(frozen=True, slots=True)
class MeridianState:
    calibration: Decimal
    online: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "calibration",
            _require_decimal(
                self.calibration, "meridian.calibration", Decimal("0"), Decimal("1")
            ),
        )
        if not isinstance(self.online, bool):
            raise TypeError("meridian.online must be bool")


@dataclass(frozen=True, slots=True)
class WellspringState:
    allocation: Decimal
    reserve: Decimal
    demand: Decimal
    recharge: Decimal
    online: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "allocation",
            _require_decimal(
                self.allocation,
                "wellspring.allocation",
                Decimal("0"),
                Decimal("1000000"),
            ),
        )
        object.__setattr__(
            self,
            "reserve",
            _require_decimal(
                self.reserve, "wellspring.reserve", Decimal("0"), Decimal("1000")
            ),
        )
        object.__setattr__(
            self,
            "demand",
            _require_decimal(
                self.demand,
                "wellspring.demand",
                Decimal("0"),
                Decimal("1000"),
            ),
        )
        object.__setattr__(
            self,
            "recharge",
            _require_decimal(
                self.recharge,
                "wellspring.recharge",
                Decimal("0"),
                Decimal("1000"),
            ),
        )
        if not isinstance(self.online, bool):
            raise TypeError("wellspring.online must be bool")


@dataclass(frozen=True, slots=True)
class AnchorState:
    allocation: Decimal
    displacement: Decimal
    load: Decimal
    online: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "allocation",
            _require_decimal(
                self.allocation,
                "anchor.allocation",
                Decimal("0"),
                Decimal("1000000"),
            ),
        )
        object.__setattr__(
            self,
            "displacement",
            _require_decimal(
                self.displacement,
                "anchor.displacement",
                Decimal("-100"),
                Decimal("100"),
            ),
        )
        object.__setattr__(
            self,
            "load",
            _require_decimal(
                self.load, "anchor.load", Decimal("-100"), Decimal("100")
            ),
        )
        if not isinstance(self.online, bool):
            raise TypeError("anchor.online must be bool")


@dataclass(frozen=True, slots=True)
class VeilState:
    allocation: Decimal
    interference: Decimal
    online: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "allocation",
            _require_decimal(
                self.allocation,
                "veil.allocation",
                Decimal("0"),
                Decimal("1000000"),
            ),
        )
        object.__setattr__(
            self,
            "interference",
            _require_decimal(
                self.interference,
                "veil.interference",
                Decimal("0"),
                Decimal("1"),
            ),
        )
        if not isinstance(self.online, bool):
            raise TypeError("veil.online must be bool")


@dataclass(frozen=True, slots=True)
class ChoirState:
    allocation: Decimal
    phase: Decimal
    drift: Decimal
    online: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "allocation",
            _require_decimal(
                self.allocation,
                "choir.allocation",
                Decimal("0"),
                Decimal("1000000"),
            ),
        )
        object.__setattr__(
            self,
            "phase",
            _require_decimal(
                self.phase, "choir.phase", Decimal("0"), Decimal("1")
            ),
        )
        object.__setattr__(
            self,
            "drift",
            _require_decimal(
                self.drift, "choir.drift", Decimal("-1"), Decimal("1")
            ),
        )
        if not isinstance(self.online, bool):
            raise TypeError("choir.online must be bool")


@dataclass(frozen=True, slots=True)
class ArchiveState:
    allocation: Decimal
    integrity: Decimal
    capacity: int
    online: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "allocation",
            _require_decimal(
                self.allocation,
                "archive.allocation",
                Decimal("0"),
                Decimal("1000000"),
            ),
        )
        object.__setattr__(
            self,
            "integrity",
            _require_decimal(
                self.integrity,
                "archive.integrity",
                Decimal("0"),
                Decimal("1"),
            ),
        )
        if (
            not isinstance(self.capacity, int)
            or isinstance(self.capacity, bool)
            or self.capacity < 3
            or self.capacity > 100
        ):
            raise ValueError("archive.capacity must be an integer in [3, 100]")
        if not isinstance(self.online, bool):
            raise TypeError("archive.online must be bool")


@dataclass(frozen=True, slots=True)
class LoomState:
    allocation: Decimal
    tension: Decimal
    integrity: Decimal
    online: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "allocation",
            _require_decimal(
                self.allocation,
                "loom.allocation",
                Decimal("0"),
                Decimal("1000000"),
            ),
        )
        object.__setattr__(
            self,
            "tension",
            _require_decimal(
                self.tension, "loom.tension", Decimal("0"), Decimal("1")
            ),
        )
        object.__setattr__(
            self,
            "integrity",
            _require_decimal(
                self.integrity, "loom.integrity", Decimal("0"), Decimal("1")
            ),
        )
        if not isinstance(self.online, bool):
            raise TypeError("loom.online must be bool")


@dataclass(frozen=True, slots=True)
class DomainState:
    domain_id: str
    lattice: LatticeState
    firmament: FirmamentState
    deep: SubsurfaceState
    meridian: MeridianState
    wellspring: WellspringState
    anchor: AnchorState
    veil: VeilState
    choir: ChoirState
    archive: ArchiveState
    loom: LoomState

    def __post_init__(self) -> None:
        if not isinstance(self.lattice, LatticeState):
            raise TypeError("lattice must be LatticeState")
        if not isinstance(self.firmament, FirmamentState):
            raise TypeError("firmament must be FirmamentState")
        if not isinstance(self.deep, SubsurfaceState):
            raise TypeError("deep must be SubsurfaceState")
        if not isinstance(self.meridian, MeridianState):
            raise TypeError("meridian must be MeridianState")
        if not isinstance(self.wellspring, WellspringState):
            raise TypeError("wellspring must be WellspringState")
        if not isinstance(self.anchor, AnchorState):
            raise TypeError("anchor must be AnchorState")
        if not isinstance(self.veil, VeilState):
            raise TypeError("veil must be VeilState")
        if not isinstance(self.choir, ChoirState):
            raise TypeError("choir must be ChoirState")
        if not isinstance(self.archive, ArchiveState):
            raise TypeError("archive must be ArchiveState")
        if not isinstance(self.loom, LoomState):
            raise TypeError("loom must be LoomState")
        if not self.domain_id.startswith("domain.") or len(
            self.domain_id.removeprefix("domain.")
        ) != 3:
            raise ValueError("domain IDs must have the form domain.NNN")
        suffix = self.domain_id.removeprefix("domain.")
        if not suffix.isdigit():
            raise ValueError("domain IDs must end in three digits")
        if (
            self.firmament.allocation > self.lattice.capacity
            or self.deep.allocation > self.lattice.capacity
            or self.wellspring.allocation > self.lattice.capacity
            or self.anchor.allocation > self.lattice.capacity
            or self.veil.allocation > self.lattice.capacity
            or self.choir.allocation > self.lattice.capacity
            or self.archive.allocation > self.lattice.capacity
            or self.loom.allocation > self.lattice.capacity
        ):
            raise ValueError("standing allocations cannot exceed lattice capacity")

    @property
    def effective_deliveries(
        self,
    ) -> tuple[
        Decimal, Decimal, Decimal, Decimal, Decimal, Decimal, Decimal, Decimal
    ]:
        supply = self.lattice.available
        requested = (
            self.firmament.allocation
            + self.deep.allocation
            + self.wellspring.allocation
            + self.anchor.allocation
            + self.veil.allocation
            + self.choir.allocation
            + self.archive.allocation
            + self.loom.allocation
        )
        scale = Decimal("1")
        if requested > supply:
            scale = Decimal("0") if requested == 0 else supply / requested
        firmament = (
            self.firmament.allocation * scale
            if self.firmament.online
            else Decimal("0")
        )
        deep = (
            self.deep.allocation * scale
            if self.deep.online
            else Decimal("0")
        )
        wellspring = (
            self.wellspring.allocation * scale
            if self.wellspring.online
            else Decimal("0")
        )
        anchor = (
            self.anchor.allocation * scale if self.anchor.online else Decimal("0")
        )
        veil = (
            self.veil.allocation * scale if self.veil.online else Decimal("0")
        )
        choir = (
            self.choir.allocation * scale if self.choir.online else Decimal("0")
        )
        archive = (
            self.archive.allocation * scale
            if self.archive.online
            else Decimal("0")
        )
        loom = (
            self.loom.allocation * scale if self.loom.online else Decimal("0")
        )
        return firmament, deep, wellspring, anchor, veil, choir, archive, loom

    @property
    def wellspring_flow_unquantized(self) -> Decimal:
        if not self.wellspring.online:
            return Decimal("0")
        return min(
            self.effective_deliveries[2] * Decimal("2"),
            self.wellspring.demand,
            self.wellspring.reserve + self.wellspring.recharge,
        )

    @property
    def wellspring_flow(self) -> Decimal:
        return quantize(self.wellspring_flow_unquantized)

    @property
    def anchor_correction_unquantized(self) -> Decimal:
        if not self.anchor.online:
            return Decimal("0")
        return min(
            self.effective_deliveries[3] * Decimal("2"),
            abs(self.anchor.displacement + self.anchor.load),
        )

    @property
    def anchor_correction(self) -> Decimal:
        return quantize(self.anchor_correction_unquantized)

    @property
    def veil_clarity_unquantized(self) -> Decimal:
        if not self.veil.online:
            return Decimal("0")
        return min(
            Decimal("1"),
            max(
                Decimal("0"),
                Decimal("1")
                - self.veil.interference
                + self.effective_deliveries[4] * Decimal("0.1"),
            ),
        )

    @property
    def veil_clarity(self) -> Decimal:
        return quantize(self.veil_clarity_unquantized)

    @property
    def choir_effective_drift_unquantized(self) -> Decimal:
        if not self.choir.online:
            return self.choir.drift
        correction = self.effective_deliveries[5] * Decimal("0.1")
        magnitude = max(Decimal("0"), abs(self.choir.drift) - correction)
        return magnitude if self.choir.drift >= 0 else -magnitude

    @property
    def choir_effective_drift(self) -> Decimal:
        return quantize(self.choir_effective_drift_unquantized)

    @property
    def archive_availability_unquantized(self) -> Decimal:
        if not self.archive.online:
            return Decimal("0")
        return min(
            Decimal("1"),
            self.archive.integrity
            + self.effective_deliveries[6] * Decimal("0.1"),
        )

    @property
    def archive_availability(self) -> Decimal:
        return quantize(self.archive_availability_unquantized)

    @property
    def loom_integrity_unquantized(self) -> Decimal:
        if not self.loom.online:
            return Decimal("0")
        return min(
            Decimal("1"),
            max(
                Decimal("0"),
                self.loom.integrity
                - Decimal("0.05") * self.loom.tension
                + self.effective_deliveries[7] * Decimal("0.1"),
            ),
        )

    @property
    def next_loom_integrity(self) -> Decimal:
        return quantize(self.loom_integrity_unquantized)


@dataclass(frozen=True, slots=True)
class EpochReference:
    epoch_id: str
    domain_id: str
    pressure: Decimal
    temperature: Decimal
    stress: Decimal
    integrity: Decimal = Decimal("1")
    fields: frozenset[str] = frozenset(
        ("pressure", "temperature", "stress")
    )

    def __post_init__(self) -> None:
        epoch_number = self.epoch_id.removeprefix("epoch.")
        if (
            not self.epoch_id.startswith("epoch.")
            or len(epoch_number) != 3
            or not epoch_number.isdigit()
        ):
            raise ValueError("reference IDs must have the form epoch.NNN")
        object.__setattr__(
            self,
            "pressure",
            _require_decimal(
                self.pressure, "reference.pressure", Decimal("70"), Decimal("130")
            ),
        )
        object.__setattr__(
            self,
            "integrity",
            _require_decimal(
                self.integrity,
                "reference.integrity",
                Decimal("0"),
                Decimal("1"),
            ),
        )
        allowed_fields = frozenset(("pressure", "temperature", "stress"))
        if not isinstance(self.fields, frozenset) or not self.fields <= allowed_fields:
            raise ValueError("reference fields must be a subset of pressure/temperature/stress")
        object.__setattr__(
            self,
            "temperature",
            _require_decimal(
                self.temperature,
                "reference.temperature",
                Decimal("240"),
                Decimal("340"),
            ),
        )
        object.__setattr__(
            self,
            "stress",
            _require_decimal(
                self.stress, "reference.stress", Decimal("0"), Decimal("100")
            ),
        )


@dataclass(frozen=True, slots=True)
class Observation:
    path: str
    value: Decimal | bool
    unit: str | None
    tick: int


@dataclass(frozen=True, slots=True)
class TickEvent:
    domain_id: str
    tick: int
    supply: Decimal
    firmament_delivery: Decimal
    deep_delivery: Decimal
    wellspring_delivery: Decimal = Decimal("0")
    wellspring_flow: Decimal = Decimal("0")
    anchor_delivery: Decimal = Decimal("0")
    anchor_correction: Decimal = Decimal("0")
    veil_delivery: Decimal = Decimal("0")
    veil_clarity: Decimal = Decimal("0")
    choir_delivery: Decimal = Decimal("0")
    choir_effective_drift: Decimal = Decimal("0")
    archive_delivery: Decimal = Decimal("0")
    archive_availability: Decimal = Decimal("0")
    loom_delivery: Decimal = Decimal("0")
    loom_integrity: Decimal = Decimal("0")

    @property
    def total_delivery(self) -> Decimal:
        return quantize(
            self.firmament_delivery
            + self.deep_delivery
            + self.wellspring_delivery
            + self.anchor_delivery
            + self.veil_delivery
            + self.choir_delivery
            + self.archive_delivery
            + self.loom_delivery
        )


@dataclass(frozen=True, slots=True)
class TickResult:
    world: WorldState
    events: tuple[TickEvent, ...]


@dataclass(frozen=True, slots=True)
class WorldState:
    tick: int
    domains: tuple[DomainState, ...]
    references: tuple[EpochReference, ...] = ()
    adjacency: tuple[tuple[str, str], ...] = (
        ("domain.001", "domain.002"),
        ("domain.002", "domain.003"),
    )

    def __post_init__(self) -> None:
        if not isinstance(self.tick, int) or isinstance(self.tick, bool) or self.tick < 0:
            raise ValueError("tick must be a nonnegative integer")
        if any(not isinstance(domain, DomainState) for domain in self.domains):
            raise TypeError("domains must contain DomainState values")
        domain_ids = {domain.domain_id for domain in self.domains}
        if len(domain_ids) != len(self.domains):
            raise ValueError("domain IDs must be unique")
        if len({tuple(sorted(link)) for link in self.adjacency}) != len(
            self.adjacency
        ):
            raise ValueError("adjacency links must be unique")
        if any(
            left not in domain_ids or right not in domain_ids
            for left, right in self.adjacency
        ):
            raise ValueError("adjacency references an unknown domain")
        if any(left == right for left, right in self.adjacency):
            raise ValueError("adjacency cannot connect a domain to itself")
        if any(not isinstance(reference, EpochReference) for reference in self.references):
            raise TypeError("references must contain EpochReference values")
        reference_keys = {
            (reference.epoch_id, reference.domain_id) for reference in self.references
        }
        if len(reference_keys) != len(self.references):
            raise ValueError("epoch references must be unique per domain")
        if any(reference.domain_id not in domain_ids for reference in self.references):
            raise ValueError("reference names an unknown domain")
        for domain in self.domains:
            record_count = sum(
                reference.domain_id == domain.domain_id
                for reference in self.references
            )
            if record_count > domain.archive.capacity:
                raise ValueError("archive reference count exceeds capacity")
        object.__setattr__(
            self,
            "domains",
            tuple(sorted(self.domains, key=lambda domain: domain.domain_id)),
        )
        object.__setattr__(
            self,
            "adjacency",
            tuple(sorted(tuple(sorted(link)) for link in self.adjacency)),
        )

    def domain(self, domain_id: str) -> DomainState:
        for domain in self.domains:
            if domain.domain_id == domain_id:
                return domain
        raise KeyError(domain_id)

    def neighbors(self, domain_id: str, *, usable_only: bool = False) -> tuple[str, ...]:
        neighbors = []
        for left, right in self.adjacency:
            if left == domain_id:
                neighbors.append(right)
            elif right == domain_id:
                neighbors.append(left)
        result = tuple(sorted(neighbors))
        if not usable_only:
            return result
        return tuple(
            neighbor
            for neighbor in result
            if self.link_usable(domain_id, neighbor)
        )

    def link_usable(self, left: str, right: str) -> bool:
        return (
            self.domain(left).loom.online
            and self.domain(right).loom.online
            and self.domain(left).loom.integrity >= Decimal("0.5")
            and self.domain(right).loom.integrity >= Decimal("0.5")
        )

    def connected(self, left: str, right: str) -> bool:
        pending = [left]
        visited = set()
        while pending:
            current = pending.pop()
            if current == right:
                return True
            if current in visited:
                continue
            visited.add(current)
            pending.extend(
                neighbor
                for neighbor in self.neighbors(current, usable_only=True)
                if neighbor not in visited
            )
        return False

    def observation_obscured(self, path: str) -> bool:
        parts = path.split(".")
        if (
            len(parts) != 4
            or parts[0] != "domain"
            or parts[2] == "veil"
            or parts[3] == "online"
        ):
            return False
        domain = self.domain(".".join(parts[:2]))
        return domain.veil_clarity < Decimal("0.5")

    def choir_coherence(self, domain_id: str) -> Decimal:
        domain = self.domain(domain_id)
        neighbors = self.neighbors(domain_id, usable_only=True)
        if not domain.choir.online or not neighbors:
            return Decimal("0")
        scores = []
        for neighbor_id in neighbors:
            neighbor = self.domain(neighbor_id)
            if not neighbor.choir.online:
                scores.append(Decimal("0"))
                continue
            scores.append(
                Decimal("1")
                - abs(domain.choir.phase - neighbor.choir.phase)
            )
        return quantize(sum(scores, Decimal("0")) / Decimal(len(scores)))

    def witness(self, path: str) -> Observation:
        parts = path.split(".")
        if len(parts) != 4 or parts[0] != "domain":
            raise KeyError(path)
        domain_id = ".".join(parts[:2])
        domain = self.domain(domain_id)
        subsystem, field = parts[2:]
        unit_by_path = {
            ("lattice", "capacity"): "EU/tick",
            ("lattice", "integrity"): None,
            ("lattice", "available"): "EU/tick",
            ("firmament", "allocation"): "EU/tick",
            ("firmament", "pressure"): "kPa",
            ("firmament", "temperature"): "K",
            ("deep", "allocation"): "EU/tick",
            ("deep", "stress"): "SU",
            ("meridian", "calibration"): None,
            ("wellspring", "allocation"): "EU/tick",
            ("wellspring", "reserve"): "WU",
            ("wellspring", "demand"): "WU/tick",
            ("wellspring", "recharge"): "WU/tick",
            ("wellspring", "flow"): "WU/tick",
            ("anchor", "allocation"): "EU/tick",
            ("anchor", "displacement"): "GU",
            ("anchor", "load"): "GU/tick",
            ("anchor", "correction"): "GU/tick",
            ("veil", "allocation"): "EU/tick",
            ("veil", "interference"): None,
            ("veil", "clarity"): None,
            ("choir", "allocation"): "EU/tick",
            ("choir", "phase"): None,
            ("choir", "drift"): None,
            ("choir", "coherence"): None,
            ("archive", "allocation"): "EU/tick",
            ("archive", "integrity"): None,
            ("archive", "capacity"): None,
            ("archive", "available"): None,
            ("loom", "allocation"): "EU/tick",
            ("loom", "tension"): None,
            ("loom", "integrity"): None,
            ("loom", "link_count"): None,
        }
        nodes = {
            "lattice": domain.lattice,
            "firmament": domain.firmament,
            "deep": domain.deep,
            "meridian": domain.meridian,
            "wellspring": domain.wellspring,
            "anchor": domain.anchor,
            "veil": domain.veil,
            "choir": domain.choir,
            "archive": domain.archive,
            "loom": domain.loom,
        }
        if subsystem not in nodes:
            raise KeyError(path)
        node = nodes[subsystem]
        if field == "online":
            return Observation(path, node.online, None, self.tick)
        if not node.online:
            raise DomainNotOnlineError(path)
        if (subsystem, field) not in unit_by_path:
            raise KeyError(path)
        if subsystem == "wellspring" and field == "flow":
            return Observation(path, domain.wellspring_flow, unit_by_path[(subsystem, field)], self.tick)
        if subsystem == "anchor" and field == "correction":
            return Observation(path, domain.anchor_correction, unit_by_path[(subsystem, field)], self.tick)
        if subsystem == "veil" and field == "clarity":
            return Observation(path, domain.veil_clarity, unit_by_path[(subsystem, field)], self.tick)
        if subsystem == "choir" and field == "coherence":
            return Observation(path, self.choir_coherence(domain_id), unit_by_path[(subsystem, field)], self.tick)
        if subsystem == "archive" and field == "available":
            return Observation(path, domain.archive_availability, unit_by_path[(subsystem, field)], self.tick)
        if subsystem == "archive" and field == "capacity":
            return Observation(path, Decimal(node.capacity), unit_by_path[(subsystem, field)], self.tick)
        if subsystem == "loom" and field == "link_count":
            return Observation(path, Decimal(len(self.neighbors(domain_id, usable_only=True))), unit_by_path[(subsystem, field)], self.tick)
        return Observation(path, getattr(node, field), unit_by_path[(subsystem, field)], self.tick)

    def canonical_bytes(self) -> bytes:
        """Return stable domain-sorted text for deterministic fixture comparison."""
        lines = [f"tick={self.tick}"]
        for link in self.adjacency:
            lines.append(f"adjacency={link[0]}:{link[1]}")
        for domain in self.domains:
            lines.extend(
                (
                    f"domain={domain.domain_id}",
                    f"lattice.capacity={domain.lattice.capacity:.6f}",
                    f"lattice.integrity={domain.lattice.integrity:.6f}",
                    f"lattice.online={str(domain.lattice.online).lower()}",
                    f"firmament.allocation={domain.firmament.allocation:.6f}",
                    f"firmament.pressure={domain.firmament.pressure:.6f}",
                    f"firmament.temperature={domain.firmament.temperature:.6f}",
                    f"firmament.online={str(domain.firmament.online).lower()}",
                    f"deep.allocation={domain.deep.allocation:.6f}",
                    f"deep.stress={domain.deep.stress:.6f}",
                    f"deep.online={str(domain.deep.online).lower()}",
                    f"meridian.calibration={domain.meridian.calibration:.6f}",
                    f"meridian.online={str(domain.meridian.online).lower()}",
                    f"wellspring.allocation={domain.wellspring.allocation:.6f}",
                    f"wellspring.reserve={domain.wellspring.reserve:.6f}",
                    f"wellspring.demand={domain.wellspring.demand:.6f}",
                    f"wellspring.recharge={domain.wellspring.recharge:.6f}",
                    f"wellspring.online={str(domain.wellspring.online).lower()}",
                    f"anchor.allocation={domain.anchor.allocation:.6f}",
                    f"anchor.displacement={domain.anchor.displacement:.6f}",
                    f"anchor.load={domain.anchor.load:.6f}",
                    f"anchor.online={str(domain.anchor.online).lower()}",
                    f"veil.allocation={domain.veil.allocation:.6f}",
                    f"veil.interference={domain.veil.interference:.6f}",
                    f"veil.online={str(domain.veil.online).lower()}",
                    f"choir.allocation={domain.choir.allocation:.6f}",
                    f"choir.phase={domain.choir.phase:.6f}",
                    f"choir.drift={domain.choir.drift:.6f}",
                    f"choir.online={str(domain.choir.online).lower()}",
                    f"archive.allocation={domain.archive.allocation:.6f}",
                    f"archive.integrity={domain.archive.integrity:.6f}",
                    f"archive.capacity={domain.archive.capacity}",
                    f"archive.online={str(domain.archive.online).lower()}",
                    f"loom.allocation={domain.loom.allocation:.6f}",
                    f"loom.tension={domain.loom.tension:.6f}",
                    f"loom.integrity={domain.loom.integrity:.6f}",
                    f"loom.online={str(domain.loom.online).lower()}",
                )
            )
        for reference in sorted(
            self.references, key=lambda item: (item.epoch_id, item.domain_id)
        ):
            lines.append(
                "reference="
                f"{reference.epoch_id}:{reference.domain_id}:"
                f"{reference.pressure:.6f}:{reference.temperature:.6f}:"
                f"{reference.stress:.6f}"
                f":{reference.integrity:.6f}"
                f":{','.join(sorted(reference.fields))}"
            )
        return ("\n".join(lines) + "\n").encode("ascii")
