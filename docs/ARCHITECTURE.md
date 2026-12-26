# Architecture (proposed)

## Repository layout after implementation

```text
logos/
  README.md
  .github/copilot-instructions.md
  docs/
  examples/*.logos
  pyproject.toml              # create in phase 1
  src/logos/
    __init__.py
    __main__.py
    cli.py
    diagnostics.py
    language/
      tokens.py
      lexer.py
      ast.py
      parser.py
      types.py
      checker.py              # includes typed lowering
      ir.py
    runtime/
      context.py
      executor.py
      planner.py
      controls.py
      authority.py
      scheduler.py
      state.py
      repository.py
    design/
      lexicon.py
      geometry.py
      corpus.py
    simulation/
      model.py
      topology.py
      dynamics.py
      scenarios.py
  tests/
    unit/
    integration/
    fixtures/
```

Python 3.12+, stdlib only initially. Prefer dataclasses, Enum, Decimal, pathlib, argparse, json, unittest. Avoid framework, database and asynchronous infrastructure until demonstrated need. Use explicit typed APIs and dependency injection of scenario/state/context. Install editable with pyproject.toml created in phase 1; document environment activation for Windows and POSIX then.

## Dependency flow

Text frontend → lexer → AST parser → checker/lowering → typed IR → execution engine → planner/authority/scheduler → simulation API → state storage.

- AST: immutable syntax nodes with spans, no simulation references.
- Checker: type/path schema and binding checks, no mutation. It lowers to IR with resolved static units and stable IDs, not arbitrary strings or Python eval.
- IR: serializable typed operations/conditions, versioned and independent of source representation.
- Simulation: pure next-state computation and explicit state commit; no dependency on lexer/AST.
- Planner: converts intent to a finite actuator plan via pure prediction; no mutations.
- Executor: statements, transaction boundaries, diagnostics and events.
- Scheduler: persisted jobs, tick admission, conflict arbitration, proposal guard revalidation.
- Authority: pure policy checks with captured identity, current permission data and requested actions.
- CLI: parsing flags, input/output and snapshot load/save; no duplicate domain logic.

Proposed contracts (not code): tokenize(source) → tokens; parse(tokens) → Program; check(program, schema, actor) → IR or diagnostics; execute(IR, world, context) → execution result and new world; predict_tick(world, controls) → next world; plan(request, world, tentative_controls) → proposed writes or diagnostic; step(world) → new world + events. Immutable or cloned states prevent accidental shared mutation. Keep model internals private and expose typed read/control APIs.

## Persistence

JSON snapshot, schema_version=7 and IR version=1. Earlier versions are
rejected explicitly because they lack the complete Phase 5 subsystem state. Canonical Decimal values are stored
as strings, integer tick counters and booleans literal. Store domain IDs,
adjacency, state and control fields (including Wellspring), node availability,
reference snapshots, actor scopes/priorities, active jobs (typed IR body/guard,
captured bindings, owner, registration tick, schedule/end tick), and event
sequence counter. Store observations/events as command output; no unbounded
history in snapshot. No pickle. Validate required fields, unique IDs, numeric ranges, graph links, supported versions and IR whitelist before loading; allow standing allocations > currently available supply due to damage. Reject unknown schema versions without partial restore. On save use temp file in same directory, flush/fsync then atomic replace. Refuse overwrite on init; single process use only, no concurrent writers in MVP. Storage failure leaves prior snapshot intact where possible and is reported clearly.

Round-trip snapshots preserve all simulation state, active schedules and actor config. JSON deterministic ordering and encoding; no wall-clock timestamps or machine-specific data in goldens. Store state only, not parser internals. Actor config is trusted local test input.

## Security and boundaries

Never interpret host code or load arbitrary modules from programs. No host file access beyond CLI-selected source/snapshot. All effects are simulated. Validate deserialized IR as rigorously as parsed IR. Do not implement actual climate/engineering control, network device access, biology, or consciousness. Future integrations consume a narrow simulation API, not internal mutable state.

## Technical decisions to revisit

Version migration, exact diagnostics API, static type extension, true spatial geometry, richer numeric precision, multi-tick solver, concurrency, real-time scheduling, visual editor, final package name and terminal integration. Record changes before coding dependent features.
