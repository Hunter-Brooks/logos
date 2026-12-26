# Source

Phase 1 is implemented under `logos/simulation`.

- `model.py`: immutable typed state, observations, validation, and canonical output.
- `dynamics.py`: pure supply accounting and one-tick physical updates.
- `topology.py`: the fixed three-domain chain.
- `scenarios.py`: base and documented scenario fixtures.

Phase 2 is implemented under `logos/language` and `logos/runtime`.

- `language/tokens.py`, `lexer.py`, `ast.py`, `parser.py`: complete MVP grammar.
- `language/types.py`, `checker.py`, `ir.py`: path/type validation and typed IR.
- `runtime/executor.py`: Phase 3 controls plus Phase 4 registration/release.
- `diagnostics.py`: stable source-aware diagnostic codes.
- `runtime/authority.py`: mock actors and domain-scoped read/control checks.
- `runtime/controls.py`: immutable atomic allocation and calibration writes.
- `runtime/planner.py`: bounded pure-prediction RECONCILE planner.
- `runtime/scheduler.py`: deterministic due-job arbitration and projected guards.
- `runtime/state.py`: immutable physical-world plus reactive-runtime state.
- `runtime/repository.py`: strict canonical JSON snapshot persistence.
- `cli.py`: headless `init`, `check`, `run`, `step`, and `status` commands.

Phase 5 Wellspring, Anchor, Veil, Choir, Archive, and Loom are implemented in the simulation, checker, controls,
persistence, CLI status, and tests. Other subsystem expansions and alternative
graphical/terminal interfaces remain intentionally unimplemented.

Phase 6 design-only tooling is under `logos/design`: provisional phonetic
lexemes, abstract inscription nodes/edges, and complete/partial/corrupt/obsolete
corpus states. It has no dependency into the executable lexer or runtime.
