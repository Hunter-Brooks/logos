# Execution model v0.1

## Time and transaction model

World has monotonic integer tick t, beginning 0. No background wall-clock updates in MVP. CLI step N advances explicitly. A top-level run parses/checks the entire program first; syntax and static errors cause no world changes. After static success execute each statement atomically in source order. Prior successful statements remain committed if a later runtime statement fails; stop on first error. No implicit tick is advanced by run.

Control requests commit control settings; physical state changes only on simulation tick. Inspect/LET take snapshots of the current world and emit values without advancing time. Persist state on successful mutations (including prior statements if a later statement fails). Top-level repeated controls may override earlier controls; while a job is active, top-level changes remain until a later scheduled job writes.

## Lifecycle

Composition → tokenize/parse → semantic/type/authority checks → lower to typed IR → resolve current paths/capabilities → plan → validate resources/guards/conflicts → commit controls → advance physics (explicit tick) → observe/report.

Separate AST (source structure) and IR (typed semantic ops); no Python code generation. Resolver returns a plan of concrete actuator changes with provenance. Planner cannot write observations. Simulator owns physical state. Validation always precedes control commit; do not apply partial changes on rejection.

## Reactive scheduling

Job registration at t captures actor identity, typed LET bindings, schedule, body and guard. First due tick is t+EVERY; due on multiples of EVERY through and including t+FOR. For step from t to t+1, evaluate due jobs against pre-step snapshot at t. Remove expired jobs after the tick t+FOR; RELEASE immediately removes job, does not revert world, allocations, or calibration. Active controls persist absent new requests. A job failure is an event, not an automatic deletion: retry on next scheduled tick until expiry unless released. Guard is evaluated against the predicted post-control next-tick state as defined in simulation doc. Job with no actions due need not reserve controls; inspect still works.

A tick:
1. Enumerate eligible jobs sorted by priority descending, then stable job ID ascending. All job condition/body observations read the same pre-tick snapshot.
2. Resolve each candidate job's actions into control writes. Use captured actor and recheck current authorization and node connectivity.
3. Reject entire candidate if writes differ from an already accepted job writing same path, or combined candidate violates allocation/guard. Coalesce identical writes. Maintain previously accepted guards by revalidating them against combined projected next state for each candidate; reject later candidate if it would invalidate an earlier guard. Baseline standing controls remain unless overwritten.
4. Commit accepted control set; record accepted/rejected plans and resulting diagnostics, including conflict winner; buffered inspections publish only for accepted jobs.
5. Compute next state simultaneously from committed controls and pre-tick physical state. Increment clock and expire jobs.

Constraints have hard boolean semantics, with comparisons on quantized values (see simulation). No guarantee against future disturbances. An external state change between ticks may violate constraints independently of an action. Jobs are not rolled back over historical time.

## Authority and locality

Mock actor profiles (not lore), seeded identically in every scenario:
- observer: read all three domains, no write controls, cannot register a mutating job; priority 0.
- caretaker: read/write domain.001 only, priority 10; may register jobs within scope and release own jobs.
- caretaker_peer: same domain.001 scope and priority 10 for equal-priority conflicts.
- administrator: read/write all three domains, release any job, priority 20.
- Read-only jobs may be registered by actors with read access. Job registration validates declared paths and operation scopes; runtime repeats checks. No actor management syntax in MVP; revocation fixtures change trusted actor configuration.
 Every operation must check domain scope, capability, and actor existence; job release allowed by owner or administrator. Job priority comes from trusted actor configuration; no syntax to self-escalate. A revoked/unknown actor cannot execute a persisted job. A disconnected node cannot be controlled or read via its field; underlying dynamics still evolve. RECALL permission checked against historical path scope; archive missing or unavailable is explicit failure. v0.1 world config trusted local input; no network or real credentials.

## Diagnostics and event structure

Use stable codes plus message, source span (when available), tick, actor/job, path and details. Suggested codes:

| Code | Meaning |
|---|---|
| E_LEX, E_PARSE | malformed source |
| E_NAME, E_TYPE, E_UNIT, E_RANGE | unknown reference or type/range violation |
| E_AUTH | authority/scope failure |
| E_OFFLINE | inaccessible node or dependency |
| E_REFERENCE | missing epoch/observation |
| E_CAPACITY | infeasible resource allocation |
| E_UNRESOLVABLE | unsupported or unreachable target plan |
| E_CONFLICT | clashing concurrent control writers |
| E_CONSTRAINT | projected guard fails |
| E_JOB | duplicate/unknown job or schedule violation |
| E_STORAGE | invalid or unsupported snapshot |
| E_OBSCURED | current observation blocked by modeled Veil clarity |
| E_DESYNC | multi-domain job rejected by Choir coherence |
| E_LINK | multi-domain job rejected by unusable Loom connectivity |
| E_LIMIT | input or resource bound exceeded |
| E_UNSUPPORTED | valid construct whose execution belongs to a later phase |

Events distinguish request accepted, job registered/released/expired, observation, job rejected, tick advanced. Expose structured JSON and human-readable summaries. Acceptance is not proof of physical success: report measured divergence separately.

## Initial safety and resource bounds (technical)
Maximum source size 64 KiB, max 2,000 AST nodes, max nesting 32, max 100 active jobs, max 1,000 ticks per command; job lifetime <= 10,000 ticks. Check bounds before effects. No unbounded loop, host exec, I/O syntax or dynamic import. No user program direct access to external systems. Model deterministic, no threads or random disturbances in MVP.
