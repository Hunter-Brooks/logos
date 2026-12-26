"""Headless command-line interface for the LOGOS MVP."""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys
from typing import Any

from .diagnostics import Diagnostic, DiagnosticError
from .runtime import (
    ACTORS,
    RuntimeState,
    compile_and_execute,
    compile_source,
    step_runtime,
)
from .runtime.repository import load, save
from .simulation.scenarios import SCENARIOS, create_world


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="logos", description="Deterministic LOGOS planetary runtime"
    )
    commands = parser.add_subparsers(dest="command", required=True)

    init = commands.add_parser("init", help="create a new runtime snapshot")
    init.add_argument("--world", required=True, type=Path)
    init.add_argument("--scenario", choices=SCENARIOS, default="base")
    init.add_argument("--json", action="store_true")

    run = commands.add_parser("run", help="check and execute a LOGOS source file")
    run.add_argument("source", type=Path)
    run.add_argument("--world", required=True, type=Path)
    run.add_argument("--actor", choices=tuple(sorted(ACTORS)), default="caretaker")
    run.add_argument("--json", action="store_true")

    check = commands.add_parser("check", help="check a source file without mutation")
    check.add_argument("source", type=Path)
    check.add_argument("--world", required=True, type=Path)
    check.add_argument("--actor", choices=tuple(sorted(ACTORS)), default="caretaker")
    check.add_argument("--json", action="store_true")

    step = commands.add_parser("step", help="advance the world by explicit ticks")
    step.add_argument("ticks", type=int)
    step.add_argument("--world", required=True, type=Path)
    step.add_argument("--json", action="store_true")

    status = commands.add_parser("status", help="show world and active jobs")
    status.add_argument("--world", required=True, type=Path)
    status.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "init":
            state = RuntimeState(create_world(args.scenario))
            save(args.world, state, overwrite=False)
            return _emit(
                {
                    "success": True,
                    "tick": state.world.tick,
                    "scenario": args.scenario,
                    "events": [],
                    "errors": [],
                },
                args.json,
            )
        if args.command == "check":
            state = load(args.world)
            source = _read_source(args.source)
            compile_source(source, state.world)
            return _emit(
                {
                    "success": True,
                    "tick": state.world.tick,
                    "events": [],
                    "errors": [],
                },
                args.json,
            )
        if args.command == "run":
            state = load(args.world)
            source = _read_source(args.source)
            result = compile_and_execute(
                source,
                state.world,
                args.actor,
                state.jobs,
                state.actors,
            )
            next_state = RuntimeState(
                result.world,
                result.jobs,
                state.actors,
                state.event_sequence
                + len(result.events)
                + len(result.job_events),
            )
            if result.success or result.events or result.job_events:
                save(args.world, next_state)
            payload = {
                "success": result.success,
                "tick": next_state.world.tick,
                "events": [_event_json(event) for event in result.events]
                + [_event_json(event) for event in result.job_events],
                "errors": [_diagnostic_json(item) for item in result.diagnostics],
                "observations": [
                    {
                        "type": item.type_name,
                        "value": _scalar(item.value),
                        "unit": item.unit,
                        "path": item.path,
                        "tick": item.tick,
                    }
                    for item in result.observations
                ],
            }
            return _emit(payload, args.json, 0 if result.success else 2)
        if args.command == "step":
            state = load(args.world)
            result = step_runtime(
                state.world, state.jobs, args.ticks, state.actors
            )
            next_state = RuntimeState(
                result.world,
                result.jobs,
                state.actors,
                state.event_sequence + len(result.events),
            )
            save(args.world, next_state)
            payload = {
                "success": True,
                "tick": next_state.world.tick,
                "events": [
                    {
                        "tick": event.tick,
                        "kind": event.kind,
                        "job": event.job_id or None,
                        "details": dict(event.details),
                    }
                    for event in result.events
                ],
                "errors": [
                    {
                        "tick": item.tick,
                        "job": item.job_id,
                        **_diagnostic_json(item.diagnostic),
                    }
                    for item in result.diagnostics
                ],
                "observations": [
                    {
                        "type": item.value.type_name,
                        "value": _scalar(item.value.value),
                        "unit": item.value.unit,
                        "path": item.value.path,
                        "tick": item.tick,
                        "job": item.job_id,
                    }
                    for item in result.observations
                ],
            }
            return _emit(payload, args.json)
        if args.command == "status":
            state = load(args.world)
            return _emit(
                {
                    "success": True,
                    "tick": state.world.tick,
                    "domains": [
                        {
                            "id": domain.domain_id,
                            "pressure": f"{domain.firmament.pressure:.6f}",
                            "temperature": f"{domain.firmament.temperature:.6f}",
                            "stress": f"{domain.deep.stress:.6f}",
                            "firmament_allocation": f"{domain.firmament.allocation:.6f}",
                            "deep_allocation": f"{domain.deep.allocation:.6f}",
                            "wellspring_allocation": f"{domain.wellspring.allocation:.6f}",
                            "wellspring_reserve": f"{domain.wellspring.reserve:.6f}",
                            "wellspring_flow": f"{domain.wellspring_flow:.6f}",
                            "anchor_allocation": f"{domain.anchor.allocation:.6f}",
                            "anchor_displacement": f"{domain.anchor.displacement:.6f}",
                            "anchor_correction": f"{domain.anchor_correction:.6f}",
                            "veil_allocation": f"{domain.veil.allocation:.6f}",
                            "veil_interference": f"{domain.veil.interference:.6f}",
                            "veil_clarity": f"{domain.veil_clarity:.6f}",
                            "choir_allocation": f"{domain.choir.allocation:.6f}",
                            "choir_phase": f"{domain.choir.phase:.6f}",
                            "choir_coherence": f"{state.world.choir_coherence(domain.domain_id):.6f}",
                            "archive_availability": f"{domain.archive_availability:.6f}",
                            "loom_integrity": f"{domain.loom.integrity:.6f}",
                            "loom_link_count": len(state.world.neighbors(domain.domain_id, usable_only=True)),
                        }
                        for domain in state.world.domains
                    ],
                    "jobs": [
                        {
                            "id": job.job_id,
                            "owner": job.owner,
                            "every": job.every,
                            "expires": job.expires_tick,
                        }
                        for job in state.jobs
                    ],
                    "events": [],
                    "errors": [],
                },
                args.json,
            )
        raise RuntimeError(args.command)
    except DiagnosticError as exc:
        for diagnostic in exc.diagnostics:
            if not getattr(args, "json", False):
                print(str(diagnostic), file=sys.stderr)
        if getattr(args, "json", False):
            print(
                json.dumps(
                    {
                        "success": False,
                        "tick": None,
                        "events": [],
                        "errors": [
                            _diagnostic_json(item) for item in exc.diagnostics
                        ],
                    },
                    sort_keys=True,
                )
            )
        return 1 if any(item.code == "E_STORAGE" for item in exc.diagnostics) else 2
    except (OSError, UnicodeError) as exc:
        diagnostic = Diagnostic("E_STORAGE", str(exc))
        if getattr(args, "json", False):
            print(json.dumps({"success": False, "tick": None, "events": [], "errors": [_diagnostic_json(diagnostic)]}, sort_keys=True))
        else:
            print(str(diagnostic), file=sys.stderr)
        return 1


def _read_source(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise DiagnosticError(
            [Diagnostic("E_STORAGE", f"source read failed: {exc}", path=str(path))]
        ) from exc


def _emit(payload: dict[str, Any], json_mode: bool, exit_code: int = 0) -> int:
    if json_mode:
        print(json.dumps(payload, sort_keys=True))
    elif payload["success"]:
        if payload.get("tick") is not None:
            print(f"tick={payload['tick']}")
        for event in payload.get("events", []):
            print(
                event.get("kind", event.get("operation", "event")),
                event.get("job", event.get("path", "")),
            )
        for observation in payload.get("observations", []):
            unit = f" {observation['unit']}" if observation["unit"] else ""
            print(f"{observation['value']}{unit}")
        for job in payload.get("jobs", []):
            print(f"{job['id']} owner={job['owner']} expires={job['expires']}")
    else:
        for error in payload["errors"]:
            print(f"{error['code']}: {error['message']}", file=sys.stderr)
    return exit_code


def _diagnostic_json(item: Diagnostic) -> dict[str, Any]:
    return {
        "code": item.code,
        "message": item.message,
        "path": item.path,
        "span": asdict(item.span) if item.span is not None else None,
    }


def _event_json(event) -> dict[str, Any]:
    data = asdict(event)
    for key, value in tuple(data.items()):
        data[key] = _scalar(value)
    return data


def _scalar(value: Any) -> Any:
    if hasattr(value, "is_finite"):
        return f"{value:.6f}"
    return value


if __name__ == "__main__":
    raise SystemExit(main())
