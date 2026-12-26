"""Strict deterministic runtime snapshot storage."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
import json
import os
from pathlib import Path
from typing import Any

from ..diagnostics import Diagnostic, DiagnosticError
from ..language import ir
from ..language.tokens import SourceSpan
from ..language.types import LogosType, TypeKind
from .authority import Actor
from .scheduler import ActiveJob, CapturedValue
from .state import RuntimeState
from ..simulation.model import (
    DomainState,
    EpochReference,
    FirmamentState,
    LatticeState,
    MeridianState,
    SubsurfaceState,
    WellspringState,
    AnchorState,
    VeilState,
    ChoirState,
    ArchiveState,
    LoomState,
    WorldState,
)

SCHEMA_VERSION = 7
MAX_SNAPSHOT_BYTES = 4 * 1024 * 1024


class SnapshotError(ValueError):
    pass


def save(path: str | Path, state: RuntimeState, *, overwrite: bool = True) -> None:
    destination = Path(path)
    payload = canonical_json(state)
    if destination.exists() and not overwrite:
        raise DiagnosticError([Diagnostic("E_STORAGE", "snapshot already exists", path=str(destination))])
    temporary = destination.with_name(destination.name + ".tmp")
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        with temporary.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, destination)
    except OSError as exc:
        try:
            if temporary.exists():
                temporary.unlink()
        except OSError:
            pass
        raise DiagnosticError(
            [Diagnostic("E_STORAGE", f"snapshot write failed: {exc}", path=str(destination))]
        ) from exc


def load(path: str | Path) -> RuntimeState:
    source = Path(path)
    try:
        raw = source.read_bytes()
    except OSError as exc:
        raise DiagnosticError(
            [Diagnostic("E_STORAGE", f"snapshot read failed: {exc}", path=str(source))]
        ) from exc
    if len(raw) > MAX_SNAPSHOT_BYTES:
        raise DiagnosticError(
            [Diagnostic("E_STORAGE", f"snapshot exceeds {MAX_SNAPSHOT_BYTES} bytes", path=str(source))]
        )
    try:
        data = json.loads(raw.decode("utf-8"))
        return decode_snapshot(data)
    except (UnicodeDecodeError, json.JSONDecodeError, SnapshotError) as exc:
        raise DiagnosticError(
            [Diagnostic("E_STORAGE", f"invalid snapshot: {exc}", path=str(source))]
        ) from exc


def canonical_json(state: RuntimeState) -> str:
    return json.dumps(
        encode_snapshot(state),
        ensure_ascii=True,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ) + "\n"


def encode_snapshot(state: RuntimeState) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "ir_version": ir.IR_VERSION,
        "event_sequence": state.event_sequence,
        "world": _encode_world(state.world),
        "jobs": [_encode_job(job) for job in state.jobs],
        "actors": [_encode_actor(actor) for _, actor in sorted(state.actors.items())],
    }


def decode_snapshot(data: Any) -> RuntimeState:
    root = _object(data, "snapshot", {"schema_version","ir_version","event_sequence","world","jobs","actors"})
    if _integer(root["schema_version"], "schema_version") != SCHEMA_VERSION:
        raise SnapshotError("unsupported schema_version")
    if _integer(root["ir_version"], "ir_version") != ir.IR_VERSION:
        raise SnapshotError("unsupported ir_version")
    world = _decode_world(root["world"])
    jobs_data = root["jobs"]
    actors_data = root["actors"]
    if not isinstance(jobs_data, list) or not isinstance(actors_data, list):
        raise SnapshotError("jobs and actors must be arrays")
    actors_list = [_decode_actor(item) for item in actors_data]
    if len({actor.name for actor in actors_list}) != len(actors_list):
        raise SnapshotError("duplicate actor name")
    jobs = tuple(_decode_job(item, world) for item in jobs_data)
    known_domains = {domain.domain_id for domain in world.domains}
    for actor in actors_list:
        if (
            not actor.name
            or actor.priority < 0
            or not actor.read_domains <= known_domains
            or not actor.write_domains <= known_domains
        ):
            raise SnapshotError("invalid persisted actor configuration")
    try:
        return RuntimeState(
            world,
            jobs,
            {actor.name: actor for actor in actors_list},
            _integer(root["event_sequence"], "event_sequence"),
        )
    except (TypeError, ValueError) as exc:
        raise SnapshotError(str(exc)) from exc


def _encode_world(world: WorldState) -> dict[str, Any]:
    return {
        "tick": world.tick,
        "adjacency": [list(link) for link in world.adjacency],
        "domains": [
            {
                "domain_id": domain.domain_id,
                "lattice": {
                    "capacity": f"{domain.lattice.capacity:.6f}",
                    "integrity": f"{domain.lattice.integrity:.6f}",
                    "online": domain.lattice.online,
                },
                "firmament": {
                    "allocation": f"{domain.firmament.allocation:.6f}",
                    "pressure": f"{domain.firmament.pressure:.6f}",
                    "temperature": f"{domain.firmament.temperature:.6f}",
                    "online": domain.firmament.online,
                },
                "deep": {
                    "allocation": f"{domain.deep.allocation:.6f}",
                    "stress": f"{domain.deep.stress:.6f}",
                    "online": domain.deep.online,
                },
                "meridian": {
                    "calibration": f"{domain.meridian.calibration:.6f}",
                    "online": domain.meridian.online,
                },
                "wellspring": {
                    "allocation": f"{domain.wellspring.allocation:.6f}",
                    "reserve": f"{domain.wellspring.reserve:.6f}",
                    "demand": f"{domain.wellspring.demand:.6f}",
                    "recharge": f"{domain.wellspring.recharge:.6f}",
                    "online": domain.wellspring.online,
                },
                "anchor": {
                    "allocation": f"{domain.anchor.allocation:.6f}",
                    "displacement": f"{domain.anchor.displacement:.6f}",
                    "load": f"{domain.anchor.load:.6f}",
                    "online": domain.anchor.online,
                },
                "veil": {
                    "allocation": f"{domain.veil.allocation:.6f}",
                    "interference": f"{domain.veil.interference:.6f}",
                    "online": domain.veil.online,
                },
                "choir": {
                    "allocation": f"{domain.choir.allocation:.6f}",
                    "phase": f"{domain.choir.phase:.6f}",
                    "drift": f"{domain.choir.drift:.6f}",
                    "online": domain.choir.online,
                },
                "archive": {
                    "allocation": f"{domain.archive.allocation:.6f}",
                    "integrity": f"{domain.archive.integrity:.6f}",
                    "capacity": domain.archive.capacity,
                    "online": domain.archive.online,
                },
                "loom": {
                    "allocation": f"{domain.loom.allocation:.6f}",
                    "tension": f"{domain.loom.tension:.6f}",
                    "integrity": f"{domain.loom.integrity:.6f}",
                    "online": domain.loom.online,
                },
            }
            for domain in world.domains
        ],
        "references": [
            {
                "epoch_id": reference.epoch_id,
                "domain_id": reference.domain_id,
                "pressure": f"{reference.pressure:.6f}",
                "temperature": f"{reference.temperature:.6f}",
                "stress": f"{reference.stress:.6f}",
                "integrity": f"{reference.integrity:.6f}",
                "fields": sorted(reference.fields),
            }
            for reference in world.references
        ],
    }


def _decode_world(data: Any) -> WorldState:
    root = _object(data, "world", {"tick","adjacency","domains","references"})
    if not isinstance(root["domains"], list) or not isinstance(root["references"], list):
        raise SnapshotError("domains and references must be arrays")
    if not isinstance(root["adjacency"], list):
        raise SnapshotError("adjacency must be an array")
    adjacency = []
    for item in root["adjacency"]:
        if not isinstance(item, list) or len(item) != 2 or not all(isinstance(value, str) for value in item):
            raise SnapshotError("invalid adjacency link")
        adjacency.append((item[0], item[1]))
    domains = tuple(_decode_domain(item) for item in root["domains"])
    references = tuple(_decode_reference(item) for item in root["references"])
    try:
        return WorldState(
            _integer(root["tick"], "world.tick"),
            domains,
            references,
            tuple(adjacency),
        )
    except (TypeError, ValueError) as exc:
        raise SnapshotError(str(exc)) from exc


def _decode_domain(data: Any) -> DomainState:
    root = _object(
        data,
        "domain",
        {"domain_id","lattice","firmament","deep","meridian","wellspring","anchor","veil","choir","archive","loom"},
    )
    lattice = _object(root["lattice"], "lattice", {"capacity","integrity","online"})
    firmament = _object(root["firmament"], "firmament", {"allocation","pressure","temperature","online"})
    deep = _object(root["deep"], "deep", {"allocation","stress","online"})
    meridian = _object(root["meridian"], "meridian", {"calibration","online"})
    wellspring = _object(
        root["wellspring"],
        "wellspring",
        {"allocation","reserve","demand","recharge","online"},
    )
    anchor = _object(
        root["anchor"],
        "anchor",
        {"allocation","displacement","load","online"},
    )
    veil = _object(
        root["veil"],
        "veil",
        {"allocation","interference","online"},
    )
    choir = _object(
        root["choir"],
        "choir",
        {"allocation","phase","drift","online"},
    )
    archive = _object(
        root["archive"],
        "archive",
        {"allocation","integrity","capacity","online"},
    )
    loom = _object(
        root["loom"],
        "loom",
        {"allocation","tension","integrity","online"},
    )
    try:
        return DomainState(
            _string(root["domain_id"], "domain_id"),
            LatticeState(
                _decimal(lattice["capacity"], "lattice.capacity"),
                _decimal(lattice["integrity"], "lattice.integrity"),
                _boolean(lattice["online"], "lattice.online"),
            ),
            FirmamentState(
                _decimal(firmament["allocation"], "firmament.allocation"),
                _decimal(firmament["pressure"], "firmament.pressure"),
                _decimal(firmament["temperature"], "firmament.temperature"),
                _boolean(firmament["online"], "firmament.online"),
            ),
            SubsurfaceState(
                _decimal(deep["allocation"], "deep.allocation"),
                _decimal(deep["stress"], "deep.stress"),
                _boolean(deep["online"], "deep.online"),
            ),
            MeridianState(
                _decimal(meridian["calibration"], "meridian.calibration"),
                _boolean(meridian["online"], "meridian.online"),
            ),
            WellspringState(
                _decimal(wellspring["allocation"], "wellspring.allocation"),
                _decimal(wellspring["reserve"], "wellspring.reserve"),
                _decimal(wellspring["demand"], "wellspring.demand"),
                _decimal(wellspring["recharge"], "wellspring.recharge"),
                _boolean(wellspring["online"], "wellspring.online"),
            ),
            AnchorState(
                _decimal(anchor["allocation"], "anchor.allocation"),
                _decimal(anchor["displacement"], "anchor.displacement"),
                _decimal(anchor["load"], "anchor.load"),
                _boolean(anchor["online"], "anchor.online"),
            ),
            VeilState(
                _decimal(veil["allocation"], "veil.allocation"),
                _decimal(veil["interference"], "veil.interference"),
                _boolean(veil["online"], "veil.online"),
            ),
            ChoirState(
                _decimal(choir["allocation"], "choir.allocation"),
                _decimal(choir["phase"], "choir.phase"),
                _decimal(choir["drift"], "choir.drift"),
                _boolean(choir["online"], "choir.online"),
            ),
            ArchiveState(
                _decimal(archive["allocation"], "archive.allocation"),
                _decimal(archive["integrity"], "archive.integrity"),
                _integer(archive["capacity"], "archive.capacity"),
                _boolean(archive["online"], "archive.online"),
            ),
            LoomState(
                _decimal(loom["allocation"], "loom.allocation"),
                _decimal(loom["tension"], "loom.tension"),
                _decimal(loom["integrity"], "loom.integrity"),
                _boolean(loom["online"], "loom.online"),
            ),
        )
    except (TypeError, ValueError) as exc:
        raise SnapshotError(str(exc)) from exc


def _decode_reference(data: Any) -> EpochReference:
    root = _object(
        data,
        "reference",
        {"epoch_id","domain_id","pressure","temperature","stress","integrity","fields"},
    )
    try:
        return EpochReference(
            _string(root["epoch_id"], "epoch_id"),
            _string(root["domain_id"], "domain_id"),
            _decimal(root["pressure"], "reference.pressure"),
            _decimal(root["temperature"], "reference.temperature"),
            _decimal(root["stress"], "reference.stress"),
            _decimal(root["integrity"], "reference.integrity"),
            frozenset(_string_array(root["fields"], "reference.fields")),
        )
    except (TypeError, ValueError) as exc:
        raise SnapshotError(str(exc)) from exc


def _encode_actor(actor: Actor) -> dict[str, Any]:
    return {
        "name": actor.name,
        "read_domains": sorted(actor.read_domains),
        "write_domains": sorted(actor.write_domains),
        "priority": actor.priority,
    }


def _decode_actor(data: Any) -> Actor:
    root = _object(data, "actor", {"name","read_domains","write_domains","priority"})
    read_domains = _string_array(root["read_domains"], "read_domains")
    write_domains = _string_array(root["write_domains"], "write_domains")
    return Actor(
        _string(root["name"], "actor.name"),
        frozenset(read_domains),
        frozenset(write_domains),
        _integer(root["priority"], "actor.priority"),
    )


def _encode_job(job: ActiveJob) -> dict[str, Any]:
    return {
        "job_id": job.job_id,
        "owner": job.owner,
        "priority": job.priority,
        "every": job.every,
        "registered_tick": job.registered_tick,
        "expires_tick": job.expires_tick,
        "body": [_encode_instruction(item) for item in job.body],
        "guard": _encode_condition(job.guard) if job.guard is not None else None,
        "bindings": {
            name: {
                "type_name": value.type_name,
                "value": _encode_value(value.value),
                "unit": value.unit,
                "path": value.path,
                "tick": value.tick,
            }
            for name, value in sorted(job.bindings.items())
        },
    }


def _decode_job(data: Any, world: WorldState) -> ActiveJob:
    root = _object(
        data,
        "job",
        {"job_id","owner","priority","every","registered_tick","expires_tick","body","guard","bindings"},
    )
    body = root["body"]
    bindings = root["bindings"]
    if not isinstance(body, list) or not isinstance(bindings, dict):
        raise SnapshotError("job body or bindings have invalid shape")
    decoded_bindings = {}
    for name, raw in bindings.items():
        if not isinstance(name, str):
            raise SnapshotError("binding name must be a string")
        item = _object(raw, "captured binding", {"type_name","value","unit","path","tick"})
        decoded_bindings[name] = CapturedValue(
            _string(item["type_name"], "captured.type_name"),
            _decode_value(item["value"]),
            _nullable_string(item["unit"], "captured.unit"),
            _nullable_string(item["path"], "captured.path"),
            None if item["tick"] is None else _integer(item["tick"], "captured.tick"),
        )
    job = ActiveJob(
        _string(root["job_id"], "job_id"),
        _string(root["owner"], "job.owner"),
        _integer(root["priority"], "job.priority"),
        _integer(root["every"], "job.every"),
        _integer(root["registered_tick"], "job.registered_tick"),
        _integer(root["expires_tick"], "job.expires_tick"),
        tuple(_decode_instruction(item) for item in body),
        None if root["guard"] is None else _decode_condition(root["guard"]),
        decoded_bindings,
    )
    if (
        job.every <= 0
        or job.expires_tick <= job.registered_tick
        or job.expires_tick - job.registered_tick > 10_000
        or job.every > job.expires_tick - job.registered_tick
    ):
        raise SnapshotError("invalid persisted job schedule")
    if job.registered_tick < 0 or job.priority < 0:
        raise SnapshotError("invalid persisted job metadata")
    if job.registered_tick > world.tick or job.expires_tick <= world.tick:
        raise SnapshotError("persisted job is not active at the snapshot tick")
    if not job.body:
        raise SnapshotError("persisted job body cannot be empty")
    _validate_persisted_job(job, world)
    return job


def _validate_persisted_job(job: ActiveJob, world: WorldState) -> None:
    known_domains = {domain.domain_id for domain in world.domains}
    for item in job.body:
        actions = item.actions if isinstance(item, ir.When) else (item,)
        if isinstance(item, ir.When):
            _validate_condition(item.condition, job.bindings, known_domains)
        for action in actions:
            if isinstance(action, ir.Channel):
                if not action.target.endswith(
                    (
                        ".firmament.allocation",
                        ".deep.allocation",
                        ".wellspring.allocation",
                        ".anchor.allocation",
                        ".veil.allocation",
                        ".choir.allocation",
                        ".archive.allocation",
                        ".loom.allocation",
                    )
                ):
                    raise SnapshotError("persisted CHANNEL target is invalid")
                if action.value.result_type != LogosType(TypeKind.MEASURE, "EU/tick"):
                    raise SnapshotError("persisted CHANNEL value type is invalid")
                _validate_expression(action.value, job.bindings, known_domains)
                _validate_target_domain(action.target, known_domains)
            elif isinstance(action, ir.Attune):
                if not action.target.endswith(".meridian.calibration"):
                    raise SnapshotError("persisted ATTUNE target is invalid")
                if action.value.result_type != LogosType(TypeKind.SCALAR):
                    raise SnapshotError("persisted ATTUNE value type is invalid")
                _validate_expression(action.value, job.bindings, known_domains)
                _validate_target_domain(action.target, known_domains)
            elif isinstance(action, ir.Reconcile):
                if not action.target.endswith((".firmament.pressure", ".deep.stress")):
                    raise SnapshotError("persisted RECONCILE target is invalid")
                expected = (
                    LogosType(TypeKind.MEASURE, "kPa")
                    if action.target.endswith(".pressure")
                    else LogosType(TypeKind.MEASURE, "SU")
                )
                if action.value.result_type != expected:
                    raise SnapshotError("persisted RECONCILE value type is invalid")
                _validate_expression(action.value, job.bindings, known_domains)
                _validate_target_domain(action.target, known_domains)
            elif isinstance(action, ir.Inspect):
                _validate_expression(action.value, job.bindings, known_domains)
            else:
                raise SnapshotError("persisted job contains unsupported action")
    if job.guard is not None:
        _validate_condition(job.guard, job.bindings, known_domains)


def _validate_condition(
    condition: ir.Condition,
    bindings: dict[str, CapturedValue],
    known_domains: set[str],
) -> None:
    if not condition.comparisons:
        raise SnapshotError("persisted condition cannot be empty")
    for item in condition.comparisons:
        _validate_expression(item.left, bindings, known_domains)
        _validate_expression(item.right, bindings, known_domains)
        if item.left.result_type != item.right.result_type:
            raise SnapshotError("persisted comparison types differ")
        if (
            item.operator not in {"==", "!="}
            and not item.left.result_type.numeric
        ):
            raise SnapshotError("persisted ordered boolean comparison is invalid")


def _validate_expression(
    expression: ir.Expression,
    bindings: dict[str, CapturedValue],
    known_domains: set[str],
) -> None:
    expected_path_types = {
        ("lattice", "capacity"): LogosType(TypeKind.MEASURE, "EU/tick"),
        ("lattice", "integrity"): LogosType(TypeKind.SCALAR),
        ("lattice", "available"): LogosType(TypeKind.MEASURE, "EU/tick"),
        ("lattice", "online"): LogosType(TypeKind.BOOLEAN),
        ("firmament", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
        ("firmament", "pressure"): LogosType(TypeKind.MEASURE, "kPa"),
        ("firmament", "temperature"): LogosType(TypeKind.MEASURE, "K"),
        ("firmament", "online"): LogosType(TypeKind.BOOLEAN),
        ("deep", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
        ("deep", "stress"): LogosType(TypeKind.MEASURE, "SU"),
        ("deep", "online"): LogosType(TypeKind.BOOLEAN),
        ("meridian", "calibration"): LogosType(TypeKind.SCALAR),
        ("meridian", "online"): LogosType(TypeKind.BOOLEAN),
        ("wellspring", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
        ("wellspring", "reserve"): LogosType(TypeKind.MEASURE, "WU"),
        ("wellspring", "demand"): LogosType(TypeKind.MEASURE, "WU/tick"),
        ("wellspring", "recharge"): LogosType(TypeKind.MEASURE, "WU/tick"),
        ("wellspring", "flow"): LogosType(TypeKind.MEASURE, "WU/tick"),
        ("wellspring", "online"): LogosType(TypeKind.BOOLEAN),
        ("anchor", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
        ("anchor", "displacement"): LogosType(TypeKind.MEASURE, "GU"),
        ("anchor", "load"): LogosType(TypeKind.MEASURE, "GU/tick"),
        ("anchor", "correction"): LogosType(TypeKind.MEASURE, "GU/tick"),
        ("anchor", "online"): LogosType(TypeKind.BOOLEAN),
        ("veil", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
        ("veil", "interference"): LogosType(TypeKind.SCALAR),
        ("veil", "clarity"): LogosType(TypeKind.SCALAR),
        ("veil", "online"): LogosType(TypeKind.BOOLEAN),
        ("choir", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
        ("choir", "phase"): LogosType(TypeKind.SCALAR),
        ("choir", "drift"): LogosType(TypeKind.SCALAR),
        ("choir", "coherence"): LogosType(TypeKind.SCALAR),
        ("choir", "online"): LogosType(TypeKind.BOOLEAN),
        ("archive", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
        ("archive", "integrity"): LogosType(TypeKind.SCALAR),
        ("archive", "capacity"): LogosType(TypeKind.SCALAR),
        ("archive", "available"): LogosType(TypeKind.SCALAR),
        ("archive", "online"): LogosType(TypeKind.BOOLEAN),
        ("loom", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
        ("loom", "tension"): LogosType(TypeKind.SCALAR),
        ("loom", "integrity"): LogosType(TypeKind.SCALAR),
        ("loom", "link_count"): LogosType(TypeKind.SCALAR),
        ("loom", "online"): LogosType(TypeKind.BOOLEAN),
    }
    if isinstance(expression, ir.Number):
        expected_unit = (
            LogosType(TypeKind.SCALAR)
            if expression.unit is None
            else LogosType(TypeKind.MEASURE, expression.unit)
        )
        if expression.result_type != expected_unit:
            raise SnapshotError("persisted literal type does not match its unit")
    if isinstance(expression, ir.Bool) and expression.result_type != LogosType(TypeKind.BOOLEAN):
        raise SnapshotError("persisted boolean type is invalid")
    if isinstance(expression, ir.Name) and expression.name not in bindings:
        raise SnapshotError("persisted IR references an unknown binding")
    if isinstance(expression, ir.Name):
        binding = bindings[expression.name]
        expected = (
            LogosType(TypeKind.BOOLEAN)
            if type(binding.value) is bool
            else LogosType(TypeKind.SCALAR)
            if binding.unit is None and isinstance(binding.value, Decimal)
            else LogosType(TypeKind.MEASURE, binding.unit)
            if isinstance(binding.value, Decimal)
            else LogosType(TypeKind.DOMAIN)
        )
        if expression.result_type != expected:
            raise SnapshotError("persisted binding type is invalid")
    if isinstance(expression, ir.Unary):
        if (
            not expression.result_type.numeric
            or expression.operand.result_type != expression.result_type
        ):
            raise SnapshotError("persisted unary type is invalid")
        _validate_expression(expression.operand, bindings, known_domains)
    elif isinstance(expression, ir.Binary):
        if not expression.result_type.numeric:
            raise SnapshotError("persisted binary type is invalid")
        _validate_expression(expression.left, bindings, known_domains)
        _validate_expression(expression.right, bindings, known_domains)
        expected = _binary_result_type(
            expression.operator, expression.left.result_type, expression.right.result_type
        )
        if expected is None or expected != expression.result_type:
            raise SnapshotError("persisted binary type is invalid")
    if isinstance(expression, (ir.Witness, ir.Recall)):
        parts = expression.path.split(".")
        if len(parts) != 4 or parts[0] != "domain" or len(parts[1]) != 3:
            raise SnapshotError("persisted observation path is invalid")
        if ".".join(parts[:2]) not in known_domains:
            raise SnapshotError("persisted observation names an unknown domain")
        expected = expected_path_types.get(tuple(parts[2:]))
        if expected is None or expression.result_type != expected:
            raise SnapshotError("persisted observation type is invalid")
    if isinstance(expression, ir.Domain):
        if (
            expression.result_type != LogosType(TypeKind.DOMAIN)
            or expression.path not in known_domains
        ):
            raise SnapshotError("persisted domain type is invalid")
    if isinstance(expression, ir.Recall):
        parts = expression.epoch.split(".")
        if (
            len(parts) != 2
            or parts[0] != "epoch"
            or len(parts[1]) != 3
            or not parts[1].isdigit()
        ):
            raise SnapshotError("persisted epoch path is invalid")


def _binary_result_type(
    operator: str, left: LogosType, right: LogosType
) -> LogosType | None:
    scalar = LogosType(TypeKind.SCALAR)
    if operator in {"+", "-"}:
        return left if left.numeric and left == right else None
    if operator == "*":
        if left == scalar and right.numeric:
            return right
        if right == scalar and left.numeric:
            return left
        return None
    if operator == "/" and right == scalar and left.numeric:
        return left
    return None


def _validate_target_domain(path: str, known_domains: set[str]) -> None:
    domain_id = ".".join(path.split(".")[:2])
    if domain_id not in known_domains:
        raise SnapshotError("persisted control target names an unknown domain")


def _encode_span(span: SourceSpan) -> list[int]:
    return [span.start_offset, span.end_offset, span.start_line, span.start_column, span.end_line, span.end_column]


def _decode_span(data: Any) -> SourceSpan:
    if not isinstance(data, list) or len(data) != 6:
        raise SnapshotError("invalid source span")
    values = [_integer(value, "span field") for value in data]
    start_offset, end_offset, start_line, start_column, end_line, end_column = values
    if (
        start_offset < 0
        or end_offset < start_offset
        or start_line < 1
        or end_line < start_line
        or start_column < 1
        or end_column < 1
    ):
        raise SnapshotError("invalid source span coordinates")
    try:
        return SourceSpan(*values)
    except (TypeError, ValueError) as exc:
        raise SnapshotError(str(exc)) from exc


def _encode_type(value: LogosType) -> dict[str, str | None]:
    return {"kind": value.kind.name, "unit": value.unit}


def _decode_type(data: Any) -> LogosType:
    root = _object(data, "type", {"kind","unit"})
    try:
        result = LogosType(
            TypeKind[root["kind"]],
            _nullable_string(root["unit"], "type.unit"),
        )
        if result.kind is TypeKind.MEASURE and result.unit not in {
            "EU/tick",
            "WU",
            "WU/tick",
            "GU",
            "GU/tick",
            "K",
            "kPa",
            "SU",
            "tick",
        }:
            raise ValueError("unsupported unit")
        return result
    except (KeyError, TypeError, ValueError) as exc:
        raise SnapshotError("invalid type") from exc


def _encode_expression(node: ir.Expression) -> dict[str, Any]:
    base = {
        "kind": type(node).__name__,
        "span": _encode_span(node.span),
        "result_type": _encode_type(node.result_type),
    }
    if isinstance(node, ir.Number):
        return base | {"value": f"{node.value:f}", "unit": node.unit}
    if isinstance(node, ir.Bool):
        return base | {"value": node.value}
    if isinstance(node, ir.Name):
        return base | {"name": node.name}
    if isinstance(node, ir.Unary):
        return base | {"operand": _encode_expression(node.operand)}
    if isinstance(node, ir.Binary):
        return base | {"operator": node.operator, "left": _encode_expression(node.left), "right": _encode_expression(node.right)}
    if isinstance(node, (ir.Witness, ir.Domain)):
        return base | {"path": node.path}
    if isinstance(node, ir.Recall):
        return base | {"epoch": node.epoch, "path": node.path}
    raise SnapshotError(f"unsupported IR expression {type(node).__name__}")


def _decode_expression(data: Any) -> ir.Expression:
    if not isinstance(data, dict) or not isinstance(data.get("kind"), str):
        raise SnapshotError("invalid IR expression")
    kind = data["kind"]
    common = {"span", "kind", "result_type"}
    fields = {
        "Number": common | {"value","unit"},
        "Bool": common | {"value"},
        "Name": common | {"name"},
        "Unary": common | {"operand"},
        "Binary": common | {"operator","left","right"},
        "Witness": common | {"path"},
        "Recall": common | {"epoch","path"},
        "Domain": common | {"path"},
    }
    if kind not in fields:
        raise SnapshotError(f"unsupported IR expression {kind!r}")
    root = _object(data, "IR expression", fields[kind])
    span = _decode_span(root["span"])
    result_type = _decode_type(root["result_type"])
    if kind == "Number":
        return ir.Number(span, result_type, _decimal(root["value"], "IR number"), _nullable_string(root["unit"], "IR unit"))
    if kind == "Bool":
        return ir.Bool(span, result_type, _boolean(root["value"], "IR boolean"))
    if kind == "Name":
        return ir.Name(span, result_type, _string(root["name"], "IR name"))
    if kind == "Unary":
        return ir.Unary(span, result_type, _decode_expression(root["operand"]))
    if kind == "Binary":
        operator = _string(root["operator"], "IR operator")
        if operator not in {"+","-","*","/"}:
            raise SnapshotError("invalid IR operator")
        return ir.Binary(span, result_type, operator, _decode_expression(root["left"]), _decode_expression(root["right"]))
    if kind == "Witness":
        return ir.Witness(span, result_type, _string(root["path"], "IR path"))
    if kind == "Recall":
        return ir.Recall(span, result_type, _string(root["epoch"], "IR epoch"), _string(root["path"], "IR path"))
    return ir.Domain(span, result_type, _string(root["path"], "IR path"))


def _encode_instruction(node: ir.Instruction | ir.When) -> dict[str, Any]:
    if isinstance(node, ir.When):
        return {
            "kind": "When",
            "span": _encode_span(node.span),
            "condition": _encode_condition(node.condition),
            "actions": [_encode_instruction(action) for action in node.actions],
        }
    base = {"kind": type(node).__name__, "span": _encode_span(node.span)}
    if isinstance(node, ir.Inspect):
        return base | {"value": _encode_expression(node.value)}
    if isinstance(node, ir.Channel):
        return base | {"value": _encode_expression(node.value), "target": node.target}
    if isinstance(node, ir.Attune):
        return base | {"target": node.target, "value": _encode_expression(node.value)}
    if isinstance(node, ir.Reconcile):
        return base | {"target": node.target, "value": _encode_expression(node.value)}
    raise SnapshotError(f"unsupported job instruction {type(node).__name__}")


def _decode_instruction(data: Any) -> ir.Instruction | ir.When:
    if not isinstance(data, dict) or not isinstance(data.get("kind"), str):
        raise SnapshotError("invalid IR instruction")
    kind = data["kind"]
    fields = {
        "Inspect": {"kind","span","value"},
        "Channel": {"kind","span","value","target"},
        "Attune": {"kind","span","target","value"},
        "Reconcile": {"kind","span","target","value"},
        "When": {"kind","span","condition","actions"},
    }
    if kind not in fields:
        raise SnapshotError(f"unsupported job instruction {kind!r}")
    root = _object(data, "IR instruction", fields[kind])
    span = _decode_span(root["span"])
    if kind == "Inspect":
        return ir.Inspect(span, _decode_expression(root["value"]))
    if kind == "Channel":
        return ir.Channel(span, _decode_expression(root["value"]), _string(root["target"], "target"))
    if kind == "Attune":
        return ir.Attune(span, _string(root["target"], "target"), _decode_expression(root["value"]))
    if kind == "Reconcile":
        return ir.Reconcile(span, _string(root["target"], "target"), _decode_expression(root["value"]))
    actions = root["actions"]
    if not isinstance(actions, list):
        raise SnapshotError("When actions must be an array")
    decoded = tuple(_decode_instruction(item) for item in actions)
    if any(isinstance(action, ir.When) for action in decoded):
        raise SnapshotError("nested When is not supported")
    return ir.When(span, _decode_condition(root["condition"]), decoded)


def _encode_condition(node: ir.Condition) -> dict[str, Any]:
    return {
        "span": _encode_span(node.span),
        "comparisons": [
            {
                "span": _encode_span(item.span),
                "operator": item.operator,
                "left": _encode_expression(item.left),
                "right": _encode_expression(item.right),
            }
            for item in node.comparisons
        ],
    }


def _decode_condition(data: Any) -> ir.Condition:
    root = _object(data, "condition", {"span","comparisons"})
    comparisons = root["comparisons"]
    if not isinstance(comparisons, list) or not comparisons:
        raise SnapshotError("condition requires comparisons")
    decoded = []
    for item in comparisons:
        comparison = _object(item, "comparison", {"span","operator","left","right"})
        operator = _string(comparison["operator"], "comparison operator")
        if operator not in {"==","!=","<","<=",">",">="}:
            raise SnapshotError("invalid comparison operator")
        decoded.append(
            ir.Comparison(
                _decode_span(comparison["span"]),
                operator,
                _decode_expression(comparison["left"]),
                _decode_expression(comparison["right"]),
            )
        )
    return ir.Condition(_decode_span(root["span"]), tuple(decoded))


def _encode_value(value: Decimal | bool | str) -> Any:
    if isinstance(value, Decimal):
        return {"decimal": f"{value:.6f}"}
    if type(value) is bool:
        return {"boolean": value}
    return {"string": value}


def _decode_value(data: Any) -> Decimal | bool | str:
    if not isinstance(data, dict):
        raise SnapshotError("invalid captured value")
    keys = set(data)
    if keys == {"decimal"}:
        return _decimal(data["decimal"], "captured decimal")
    if keys == {"boolean"}:
        return _boolean(data["boolean"], "captured boolean")
    if keys == {"string"}:
        return _string(data["string"], "captured string")
    raise SnapshotError("invalid captured value tag")


def _object(value: Any, label: str, keys: set[str]) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != keys:
        raise SnapshotError(f"{label} has invalid fields")
    return value


def _integer(value: Any, label: str) -> int:
    if type(value) is not int:
        raise SnapshotError(f"{label} must be an integer")
    return value


def _boolean(value: Any, label: str) -> bool:
    if type(value) is not bool:
        raise SnapshotError(f"{label} must be a boolean")
    return value


def _string(value: Any, label: str) -> str:
    if not isinstance(value, str):
        raise SnapshotError(f"{label} must be a string")
    return value


def _nullable_string(value: Any, label: str) -> str | None:
    if value is None:
        return None
    return _string(value, label)


def _string_array(value: Any, label: str) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise SnapshotError(f"{label} must be a string array")
    return value


def _decimal(value: Any, label: str) -> Decimal:
    if not isinstance(value, str):
        raise SnapshotError(f"{label} must be a decimal string")
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise SnapshotError(f"{label} is invalid") from exc
    if not result.is_finite():
        raise SnapshotError(f"{label} must be finite")
    return result
