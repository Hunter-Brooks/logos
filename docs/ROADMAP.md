# Phased roadmap and scope

The design package is phase 0. Each phase is a reviewable checkpoint, not a request to implement everything at once. The MVP ends at phase 4.

**Checkpoint status:** All named Phase 5 subsystems—Wellspring, Anchor, Veil,
Choir, Archive, and Loom—are implemented
and awaiting review. The headless MVP remains passing A01–A32, Wellspring adds
A33–A38, Anchor adds A39–A44, Veil adds A45–A50, and Choir adds A51–A56.
Archive adds A57–A62, and Loom adds A63–A68.
Phase 6 is at a design review checkpoint: provisional precise phonetics and
abstract geometric grammar are implemented as non-runtime tooling; no invented
spelling is accepted by the executable lexer.

| Phase | Deliverable | Dependencies |
|---|---|---|
| 0 | Doctrine, specification, examples, acceptance matrix | complete (documentation) |
| 1 | Deterministic headless world and typed state | 0 |
| 2 | Lexer/parser/type checker, typed IR, read-only execution | 1 |
| 3 | Imperative control and declarative reconciliation | 2 |
| 4 | Reactive scheduling, persistence, CLI and complete MVP | 3 |
| 5 | Expanded simulated systems and expressive language | 4 |
| 6 | Forgotten vocabulary, phonetics, geometric writing system | 4/5 |
| 7 | Alternative frontends and divine terminal integration | 6 |

## Phase 1 — Simulation foundation

Create minimal pyproject, package and tests. Implement all default fields, adjacency, fixture scenarios, immutable observations, deterministic physics, bounded resources and JSON-free internal validation. Add unit tests for exact one-tick fixture, scarcity, offline behavior, cross-domain propagation. Provide minimal developer-only invocation or tests to step. No lexer required.

## Phase 2 — Language spine

Implement lexer with source spans, EBNF parser, AST and checker/lowering into typed IR. Parse all MVP constructs; only execute LET, WITNESS, RECALL, DELIMIT and INSPECT. Action/scheduler constructs not yet executable must produce explicit not-yet-supported diagnostics rather than false success. Add golden AST/IR cases and invalid examples. No direct physical mutation.

## Phase 3 — Control and intent

Implement atomic CHANNEL and ATTUNE, authorizations, path resolution, capacity checks, RECONCILE planner and dry validation. Demonstrate imperative resource tradeoff and declarative partial/failed reconciliation. Preserve deterministic model. Introduce CLI run/check/status/step as needed; persistence may initially be minimal but complete by phase 4.

## Phase 4 — Reactive MVP

Implement SUSTAIN, WHEN, WITH, RELEASE, schedule/capture semantics, conflicts, guard projection, runtime limits, snapshot validation and durable CLI. Integrate end-to-end examples, help, setup instructions, repeatable verification and error handling. REPL optional. No visual work. Acceptance matrix must pass; remaining gaps documented.

## Phase 5 — Beyond MVP

Wellspring, Anchor, Veil, Choir, Archive, and Loom are implemented. Further
exploration includes richer geometry, continuous constraints, vector/field
types, user-defined expressions and cross-domain routing. Evaluate emergence
rather than adding powers. Each capability needs explicit resources and
constraints.

## Phase 6 — In-world language

Invent lexicon, phonetics, written glyph grammar, and geometric notation that faithfully maps to IR. Develop corpus of complete, partial, corrupted and obsolete inscriptions. Consider parser and graphical editor separately. Do not lock in invented vocabulary until user reviews.

The first checkpoint contains a provisional compact lexicon, reversible
identifier design spelling, abstract node/edge glyph roles, and complete,
partial, corrupt, and obsolete corpus states. Runtime syntax and persistence
schemas are unchanged. Final vocabulary, pronunciation, visual aesthetic,
parser, and editor remain review-gated.

## Phase 7 — Interfaces and integration

Design vocal and mental input, instrument and inscription modes, terminal integration (working names COMMUNION/TERMINUS), degradation and archaeological discovery UX. Preserve headless runtime, optional adapters, and no dependency on AI for core functionality.

## Review gates
After each phase, show implementation summary, actual test command and result, unresolved assumptions/deviations, and demo where applicable. Stop at milestone for review; do not silently expand scope. Amend docs and decisions if technical constraints require design changes. Implementation may split tasks further without changing deliverables.
