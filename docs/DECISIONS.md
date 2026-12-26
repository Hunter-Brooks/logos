# Decision register

Status: **C** = confirmed by discussion; **P** = provisional engineering or lore proposal; **O** = open. A proposed technical contract governs v0.1 implementation unless changed by review; it is not fictional canon.

| ID | Status | Decision |
|---|---|---|
| C01 | C | Language was intended for caretakers to maintain technology. |
| C02 | C | Original caretakers were knowledgeable engineers with seemingly godlike magical expertise. |
| C03 | C | Primal planetary mechanisms and mysterious technology over explicit spell commands. Casual tricks may coexist. |
| C04 | C | Layered model; high-level intent and low-level infrastructure manipulation; all effects require machinery. |
| C05 | C | Vocal, written/geometric, mental and instrumental expression all possible with different limits. |
| C06 | C | Imperative, declarative and reactive models all supported, composable. |
| C07 | C | Build a genuine language and simulation, not an aesthetic command list. |
| C08 | C | Current deliverable documentation only; prioritize headless Python simulation and interpreter. |
| P01 | P | Name LOGOS; project uses textual engineering placeholders until fictional language design. |
| P02 | P | Four initial subsystems: Lattice, Firmament, Deep, Meridian; names and internals provisional. |
| P03 | P | Twelve proposed verbs and physical/systemic types; staged subset implemented first. |
| P04 | P | Deterministic discrete ticks, bounded resources, three linked domains, simplified differential rules. |
| P05 | P | Explicit typed values, AST/IR, planner, simulator with no direct field assignment from programs. |
| P06 | P | Scope-based mock authority, priority, exclusive write conflict rejection; no biological auth implementation. |
| P07 | P | JSON snapshot with active jobs, explicit time stepping, standard-library runtime. |
| P08 | P | Python 3.12+, unittest, CLI, conventional src layout. |
| P09 | P | Persistent expressions, interference, conservation/accounting, locality, dimensional checks, observability and fallibility. |
| P10 | P | No mana pool; possible biological authorization/dual consent; dual consent deferred. |
| P11 | P | Future custom phonetics, glyphs, geometric semantics and alternative interface mappings to shared IR. |
| P12 | P | Later terminal integration; current project standalone. Name COMMUNION/TERMINUS not settled. |
| O01 | O | Final language vocabulary, pronunciation and geometry; how non-text media reach infrastructure. |
| O02 | O | Caretaker biological mechanism, governance, concrete permissions, timeline. |
| O03 | O | Full system catalogue; ontology for fields, vectors, entities, spatiotemporal references. |
| O04 | O | Real-time simulation mode, UI, AI assistance, advanced physical modeling and solver approach. |
| O05 | O | Eventual terminal integration contract and naming. |

## Phase 1 implementation notes

- I01: World values are immutable slotted dataclasses; model construction rejects
  invalid types, ranges, duplicate topology links, duplicate identities, and
  non-finite or binary-float decimal inputs.
- I02: Simulation stepping is a pure function returning a new world plus
  domain-sorted accounting events. Canonical state is stable plain text for
  byte-equivalence tests; this is not persistence and does not introduce the
  deferred JSON snapshot format.
- I03: Offline-field observations raise `DomainNotOnlineError`; online flags
  remain queryable as specified. Scenario seeds remain in memory and expose no
  language or host mutation path.

## Phase 2 implementation notes

- I04: The parser accepts the complete provisional v0.1 grammar before execution.
  Source spans use exclusive offsets and inclusive 1-based line/column origin
  data; stable diagnostics are returned as structured values.
- I05: Phase 2 lowering is part of `language/checker.py`; the checker produces
  immutable typed IR version 1. A separate lowering module is unnecessary at
  this checkpoint and would duplicate the semantic type decisions.
- I06: Read-only arithmetic is evaluated without intermediate six-place
  quantization; LET and INSPECT values are quantized with `ROUND_HALF_EVEN`
  when stored or emitted, matching the simulation storage policy.
- I07: `compile_and_execute` checks the entire program before evaluating it.
  Runtime failures preserve the original world object and stop on the first
  error; no partial output bypasses a later static error.
- I08: Deferred actions and scheduler instructions lower successfully when
  valid, then return `E_UNSUPPORTED` from the Phase 2 runtime. This diagnostic
  is intentionally distinct from false successful execution and from later
  operational errors such as `E_CAPACITY` and `E_CONFLICT`.

## Phase 3 implementation notes

- I09: `compile_and_execute` defaults to the documented `caretaker` profile.
  Named mock actors and trusted actor objects are accepted only as local API
  inputs; this is not authentication or a security credential system.
- I10: A control result carries immutable `ControlEvent` records. Direct
  actions update only control fields; `RECONCILE` records predicted physical
  state and remaining divergence without committing that predicted state.
- I11: Static errors invalidate the complete program before execution. Runtime
  errors stop source order immediately, returning the world state including
  earlier successful actions and no later actions.
- I12: Direct `ATTUNE` depends on its Meridian node but not on Lattice energy
  availability, because it changes only calibration. `RECONCILE` continues to
  require the target node and Lattice to be online.

## Phase 4 implementation notes

- I13: Reactive jobs live in an immutable `RuntimeState` wrapper rather than in
  the physical `WorldState`, preserving the simulation package's independence
  from language/runtime types.
- I14: Jobs capture the evaluated `LET` environment at registration. `WITNESS`
  expressions inside stored IR remain fresh and observe the common pre-tick
  world for all eligible jobs.
- I15: Scheduler event order is deterministic: priority descending, then job ID
  ascending. Identical writes coalesce; incompatible writes and combined capacity
  failures reject the later candidate atomically.
- I16: Snapshots are canonical JSON with schema version 1 and typed IR version 1.
  Decimal values remain strings, unknown fields/IR tags are rejected, writes use
  a same-directory temporary file plus `fsync` and atomic replace, and the
  previous snapshot is retained if replacement fails.
- I17: `step` reports a successful tick even when one or more jobs are rejected.
  Job diagnostics are carried in the JSON `errors` collection without changing
  the command's successful clock advance.
- I18: The Phase 4 CLI is the durable public interface and remains headless:
  `init`, `check`, `run`, `step`, and `status`; no GUI, REPL, network, AI, glyph,
  or real-world infrastructure adapter was added.

## Phase 5 Wellspring implementation notes

- I19: Wellspring is the first implemented Phase 5 subsystem. Each domain has a
  provisional local reserve (0..1000 WU), demand and recharge (WU/tick), an
  energy allocation (EU/tick), and a derived flow (WU/tick).
- I20: Wellspring energy competes with Firmament and Deep for the same Lattice
  supply. Delivered Wellspring energy converts to at most 2 WU/tick per
  EU/tick, capped by demand and reserve plus passive recharge.
- I21: Wellspring flow lowers temperature by `0.005 * F` and Deep stress by
  `0.015 * F` per tick. It does not directly overwrite pressure, temperature,
  stress, or reserve through a language operation; all effects originate in the
  physical tick.
- I22: Base Wellspring allocation is zero, so the original Phase 1 pressure,
  temperature, and stress fixture remains unchanged. Reserve gains 4 WU/tick
  at base and saturates at 1000 WU.
- I23: Wellspring adds `WU` and `WU/tick` to the provisional dimensional type
  system and is controlled through the existing `CHANNEL` verb.
- I24: Snapshot schema version increases from 1 to 2. Version-1 snapshots are
  rejected explicitly because they lack Wellspring state; there is no silent
  default migration.

## Phase 5 Anchor implementation notes

- I25: Anchor is the second implemented Phase 5 subsystem. Each domain has local
  displacement (GU), load and derived correction (GU/tick), plus an
  Lattice-backed allocation (EU/tick).
- I26: Anchor correction is capped at twice delivered energy and cannot exceed
  the magnitude of the displacement-plus-current-load value. It is applied only
  through simulation ticks and restores the signed value toward zero.
- I27: Existing displacement increases Deep stress by `0.01 * abs(displacement)`
  on the next tick. Base displacement and load remain zero, preserving A01 and
  all prior fixtures.
- I28: The `anchor-drift` fixture adds 4 GU/tick load to domain.001 without
  inventing a spontaneous fault in base worlds.
- I29: Snapshot schema version increases from 2 to 3. Prior schema versions are
  rejected explicitly because they do not contain Anchor state.

## Phase 5 Veil implementation notes

- I30: Veil is the third implemented Phase 5 subsystem. Each domain has local
  interference and Lattice allocation; derived clarity is in [0,1].
- I31: Delivered Veil energy raises clarity by 0.1 per EU/tick, capped at one.
  Veil does not alter any physical state and only mediates current observations.
- I32: WITNESS returns `E_OBSCURED` below clarity 0.5, except for Veil telemetry,
  any node `online` flag, and RECALL. The exact threshold is inclusive for
  readability: clarity 0.5 is observable.
- I33: Scheduler WITNESS calls use the same Veil rule. An obscured condition
  rejects that job atomically; planner and direct-control internals continue to
  use exact physical truth.
- I34: Snapshot schema version increases from 3 to 4. Prior versions are
  rejected because they lack Veil state.

## Phase 5 Choir implementation notes

- I35: Choir is the fourth implemented Phase 5 subsystem. Each domain has local
  phase, configured signed drift, Lattice allocation, online state, and derived
  neighbor coherence.
- I36: Delivered Choir energy reduces the magnitude of drift by 0.1 per EU/tick,
  never reversing or increasing drift. Phase wraps at one after each tick.
- I37: Coherence is the average of `1 - abs(local phase - neighbor phase)` over
  direct neighbors. An offline local node or offline neighbor contributes zero
  where applicable; no routing hop or message queue is invented.
- I38: `E_DESYNC` applies only to scheduled jobs whose body, conditions, guard,
  controls, or observations reference more than one domain. Each involved
  domain must have coherence >= 0.75 before candidate admission.
- I39: Choir does not transport values or alter actor scope. It is a modeled
  prerequisite for cross-domain reactive coordination, not a communication
  API or autonomous job relay.
- I40: Snapshot schema version increases from 4 to 5. Prior schemas are rejected
  because they lack Choir state.

## Phase 5 Archive implementation notes

- I41: Archive is the fifth implemented Phase 5 subsystem. Each domain has node
  integrity, an Lattice allocation, bounded record capacity, online state, and
  derived retrieval availability.
- I42: Delivered Archive energy raises node availability by 0.1 per EU/tick,
  capped at one. RECALL requires node availability >= 0.5, record integrity
  >= 0.5, and the requested immutable field to be present.
- I43: Archive energy cannot repair corrupt records or synthesize missing fields.
  RECALL has no fallback to current physical state and remains independent of
  Veil obscurity.
- I44: Epoch references carry integrity and a field whitelist. The reference
  count per domain cannot exceed Archive capacity.
- I45: Snapshot schema version increases from 5 to 6. Prior schemas are rejected
  because they lack Archive state and reference metadata.

## Phase 5 Loom implementation notes

- I46: Loom is the final implemented Phase 5 subsystem. It stabilizes the
  existing fixed adjacency graph; it does not implement BIND/SEVER or mutate
  topology.
- I47: A Loom endpoint gains integrity from delivered energy at 0.1 per EU/tick
  and loses `0.05 * tension` per tick. A link is usable when both endpoints are
  online and have integrity >= 0.5.
- I48: Pressure exchange and Choir coherence use only usable links. This makes
  Loom a causal graph constraint rather than a pressure or synchronization spell.
- I49: Scheduled jobs spanning multiple domains require a usable Loom path
  between the involved domain endpoints in addition to Choir coherence. Failure
  is `E_LINK` and rejects the candidate job atomically.
- I50: Snapshot schema version increases from 6 to 7. Prior versions are rejected
  because they lack Loom state.
- I51: Dynamic topology creation/removal, geometry, vector fields, richer
  routing, BIND, and SEVER remain deferred beyond this Loom checkpoint.

## Phase 6 design checkpoint notes

- I52: The reviewed Phase 6 direction is a provisional precise engineering
  register with clipped compact words. Vocabulary and visual appearance remain
  explicitly unratified.
- I53: The executable language remains the English scaffold. Provisional
  phonetic words live only in `logos.design` and are not accepted by the lexer,
  saved as IR, or used by the CLI.
- I54: Identifiers use reversible `lit-xx` hexadecimal design spelling until the
  user reviews a real naming model. No collision with a future lexicon is claimed.
- I55: Geometric notation defines abstract semantic roles and relations, not a
  final look. It may later render as line work, braids, cuts, rings, or another
  style without changing typed IR meaning.
- I56: Phase 6 corpus states are complete, partial, corrupt, and obsolete.
  Corruption is represented explicitly and never repaired silently into a
  valid current inscription.

## Change policy
When implementing a proposal, retain its ID in relevant issue/commit notes. Update the register when a technical decision changes, with reason and effect on tests/specs. Ask before changing C decisions or inventing substantial lore; prefer small, documented reversible defaults for engineering ambiguities.
