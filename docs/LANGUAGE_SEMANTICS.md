# Language semantics v0.1 (proposed technical contract)

The language expresses relationships and desired states of a mediated physical world. It never writes physical state directly. All commands either observe, build a semantic value, request an authorized infrastructure operation, or create/stop a durable expression.

## Abstraction hierarchy

1. Primitive operations: sensors, actuators, resource allocations, timing.
2. System control: address a regulator or its capability.
3. Orchestration: coordinate systems under bounded constraints.
4. Intent: declare a desired state; resolver produces an infrastructure plan.

A high-level request may fail even if a manual lower-level plan is possible. v0.1 only supports finite, explicitly modeled intent mappings.

## Conceptual ontology

| Type | Meaning | v0.1 |
|---|---|---|
| Scalar | Number with no dimension | yes |
| Measure | Numeric physical quantity with units | yes |
| Vector | Magnitude/direction | later |
| Domain | Region with scope and boundaries | named regions |
| Interval | Time span | integer ticks |
| Entity | Identifiable physical object | later |
| Node | Infrastructure endpoint | named IDs |
| System | Collection of nodes | four fixed systems |
| State | Timestamped immutable observation | yes |
| Field | Distribution over space | later; per-domain samples only |
| Relation | Connection/dependency | static topology, allocation relation |
| Constraint | Boolean condition that must hold | restricted comparison conjunction |
| Expression | Instruction or durable job definition | yes |
| Authority | Actor permissions | mock runtime context |
| Boolean | True or false | yes |
| Identifier | Domain/system/node reference | resolved, distinct kinds |

Use no implicit conversions across dimensions. v0.1 quantities: EU/tick (energy delivery rate), WU and WU/tick (water storage and flow), GU and GU/tick (Anchor displacement and correction/load), K (temperature), kPa (pressure), SU (abstract stress unit), tick (time), and dimensionless fractions (0..1). SU is a simulation abstraction, not a real engineering unit. All comparisons and addition/subtraction require identical units; multiplication/division by scalar supported. Division by zero and non-finite values fail validation. Boolean logic does not coerce numbers. Boolean comparisons permit equality/inequality only. Arithmetic is defined only for scalar/measure operands, and domain values may only be bound or inspected. Measure divided by scalar returns the same measure; scalar divided by measure and measure-by-measure arithmetic other than same-dimension addition/subtraction are deferred.

## Verbs and scope

| Verb | Meaning | v0.1 contract |
|---|---|---|
| WITNESS | observe state | immutable value from current simulation state |
| RESOLVE | locate named entity/system | runtime symbol resolution; explicit textual operator later |
| DELIMIT | establish bounded domain | existing named domain reference; dynamic geometry later |
| BIND | establish a relationship | represented internally by channel allocation; general relation creation later |
| SEVER | remove relationship | general topology changes later |
| CHANNEL | direct a resource | set nonnegative per-domain allocation to Firmament, Deep, Wellspring, Anchor, Veil, Choir, Archive, or Loom |
| ATTUNE | synchronize processes | set Meridian calibration level within 0..1 |
| IMPOSE | establish a constraint | WITH guard on an expression; no standalone global constraint initially |
| RECONCILE | resolve a state divergence | bounded planner for a supported field and target |
| RECALL | retrieve recorded state | named immutable reference snapshot gated by Archive availability, record integrity, and field presence |
| SUSTAIN | maintain expression | persistent periodic job, bounded lifetime |
| RELEASE | terminate active expression | remove named job; does not undo prior physical effects |

The English keywords are deliberately operational scaffolding. Do not make them the final in-world lexicon.

## Three paradigms in one program

- Imperative: CHANNEL and ATTUNE submit direct control requests.
- Declarative: RECONCILE states a target without prescribing actuator settings. The resolver evaluates current state and creates a finite candidate plan.
- Reactive: SUSTAIN stores a validated body, reevaluates conditions each tick and produces requests when eligible. It can contain imperative and declarative actions.

LET creates immutable, lexically scoped bindings. Top-level lets are evaluated in source order and available to later statements; jobs capture typed values at definition. A WITNESS call in a reactive condition or body is evaluated freshly each tick, unlike a previously captured observation. No implicit global variable mutation. State references use stable IDs; missing IDs fail explicitly.

## State and constraints

WITNESS returns a typed scalar/measure for a defined path in v0.1, timestamp/provenance is runtime metadata. Veil may reject current-state reads with `E_OBSCURED` below the modeled clarity threshold; it does not affect archived RECALL. RECALL returns the corresponding reference quantity, not a command to overwrite state. SUSTAIN job guard is checked every tick. WITH constraints check the proposed control projection plus the next deterministic state; failure rejects the whole candidate job action set for that tick. They do not guarantee all future conditions, and cannot promise protection from external changes.

Example in placeholder syntax:

```logos
LET region = DELIMIT(domain.001);
LET expected = RECALL(epoch.714, domain.001.firmament.pressure);
SUSTAIN restore EVERY 1 tick FOR 20 tick {
  WHEN WITNESS(domain.001.firmament.pressure) > expected + 1 kPa {
    RECONCILE domain.001.firmament.pressure TO expected;
  };
} WITH WITNESS(domain.001.lattice.integrity) >= 0.80;
```

The job only requests corrections; actual pressure evolves via regulators and simulated disturbances. The request may fail because the relevant system is absent, limited, unauthorized, or conflicting.

## Deferred expressiveness

User functions, loops outside reactive schedules, collections, general constraint solving, arbitrary geometry, vector fields, state algebra, distributed approvals, program libraries, and fictional syntax. Add after the first deterministic vertical slice. Do not simulate them with magic-specific shortcuts.
