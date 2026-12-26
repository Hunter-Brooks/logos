# LOGOS lexicon and glyph creation guide

This is a design path for creating the actual in-world language. It separates
meaning, sound, writing, and visual style so each layer can be reviewed without
silently changing executable semantics.

The current English scaffold, typed IR, and runtime remain authoritative until a
review explicitly promotes a fictional layer.

## 1. Design the language in layers

Do not begin by drawing attractive symbols. Complete these layers in order:

1. **Concept inventory** — what must the language express?
2. **Lexical grammar** — how are roots, modifiers, and particles organized?
3. **Phonology** — which sounds and syllable shapes are permitted?
4. **Morphology** — how do a root and modifier combine?
5. **Writing primitives** — what does the script need to encode?
6. **Glyph system** — how are primitives turned into marks?
7. **Inscription grammar** — how are operations and relationships arranged?
8. **Media adaptations** — speech, inscription, instrumentation, and communion.
9. **Historical layers** — complete, partial, corrupt, obsolete, and translated
   forms.
10. **Canonicalization** — only after testing and review.

This order prevents a beautiful glyph from accidentally deciding language
meaning.

## 2. Fix the semantic inventory first

Start from the current runtime, not from invented fantasy words. The minimum
inventory is:

### Core operations

- Bind a value: `LET`
- Establish a boundary: `DELIMIT`
- Observe current state: `WITNESS`
- Retrieve recorded state: `RECALL`
- Publish a value: `INSPECT`
- Direct energy: `CHANNEL`
- Calibrate synchronization: `ATTUNE`
- Seek a supported target state: `RECONCILE`
- Register persistence: `SUSTAIN`
- Release persistence: `RELEASE`

### Grammar relations

- Assignment
- Direction
- Sequence
- Period
- Duration
- Condition
- Guard
- Conjunction
- Termination
- Containment
- Reference

### Semantic types

- Domain
- Node/system path
- Scalar
- Measure
- Boolean
- Interval
- Actor/authority
- Job
- Archived reference
- Constraint

### Physical and engineering vocabulary

Begin with stable concepts that already exist in the system:

- Lattice
- Firmament
- Deep
- Meridian
- Wellspring
- Anchor
- Veil
- Choir
- Archive
- Loom
- pressure
- temperature
- stress
- energy
- flow
- displacement
- clarity
- phase
- coherence
- integrity
- capacity
- allocation
- tension

Do not begin with every possible future noun. A small, internally consistent
inventory is stronger than a large list of unrelated mystical terms.

### Deliverable

Create an inventory table with:

| English meaning | Type/role | Executable source | Required? | Notes |
|---|---|---|---|---|
| observe | operation | `WITNESS` | yes | current state only |

Stop when every required runtime concept has exactly one semantic entry.

## 3. Choose the language's structural ideas

Before choosing words, decide how meaning is encoded.

### Questions to answer

1. Is LOGOS primarily **verb-first** or **operator-first**?
2. Are modifiers particles, affixes, or inflections?
3. Are units expressed as particles, suffixes, or separate marks?
4. Does a path have one root per system and one suffix per field?
5. Does negation have its own word, or is it an operator mark?
6. Are condition and guard different concepts in the spoken language?
7. How is authority represented: syntax, identity, instrument, or external
   recognition?
8. Are sequence and containment spoken, spatial, or marked in both media?

### Recommended structural split

- **Roots** name semantic classes: observe, bind, direct, reconcile, persist.
- **Particles** express direction, condition, time, guard, and ownership.
- **Affixes** express aspect or modality: current, archived, repeated, failed.
- **Descriptors** name subsystems, fields, and units.

This keeps the core small while allowing later vocabulary to grow predictably.

### Avoid

- A unique arbitrary word for every English keyword with no shared morphology
- Encoding capacity or authority only by “magical” word choice
- One root meaning different things depending on visual style alone
- Letting fictional style make source code visually unreadable

## 4. Build phonology before roots

The Phase 6 provisional direction is a precise engineering register. Treat it as
a starting sound profile, not canon.

### Current provisional inventory

- Consonants: `k q t p d g n m s r l v h z`
- Vowels: `a e i o u`

### Define the phonotactics

Answer:

- Which sounds may begin a word?
- Which may end a word?
- Are consonant clusters allowed?
- What is the default syllable shape: CVC, CV, CVn, CVCV?
- Is `q` a distinct phoneme or a historical spelling variant?
- Which vowels carry stress?
- Can repeated vowels represent duration, intensity, or persistence?

### Recommended beginner constraint

Use a narrow shape for the first canon:

```text
(C)V(C)
```

Keep operation words short and precise. Permit longer compounds for subsystem
names and domain terminology. This produces an engineering-language feel while
leaving room for later richer forms.

### Deliverable

Create a phoneme and syllable table with:

- allowed initials
- allowed vowels
- allowed finals
- allowed clusters
- forbidden sequences
- stress rule
- error/degradation rule for ambiguous speech

## 5. Create root families

Group words by semantic relationship rather than alphabetic accident.

### Example families

| Family | Concepts |
|---|---|
| `kel` family | witness, inspect, current perception |
| `kar` family | recall, archive, historical record |
| `tan` family | channel, route, allocation, flow |
| `ven` family | sustain, duration, persistence |
| `nok` family | target, reconcile, restoration |

The exact roots above are provisional. The important rule is that related
meanings share audible and visual structure.

### Morphology proposal

Use a consistent root-plus-mark pattern:

```text
root + aspect + relation/argument
```

Examples of semantic roles:

- root: observe
- aspect: current / archived / projected
- relation: from / toward / within
- quantity: interval, unit, value

Do not put a target's physical value into the verb itself. Keep arithmetic and
types explicit.

### Deliverable

Create a root-family sheet:

| Root | Core idea | Derived forms | Allowed particles | Forbidden overlaps |
|---|---|---|---|---|

## 6. Build the lexicon in passes

### Pass A: required executable keywords

Finalize one provisional word for every required operation and relation.

At this stage include:

- all current keywords
- true and false
- relation words such as to, with, and, every, for

### Pass B: system and field vocabulary

Create names for:

- systems
- fields
- observable states
- controls
- units

Keep these words derivationally related. For example, each system may have a
stable root with suffixes for node, condition, allocation, or failure.

### Pass C: authority and failure vocabulary

Design explicit vocabulary for:

- actor
- permission
- scope
- offline
- unavailable
- rejected
- impossible
- corrupt
- obsolete

These should sound like diagnostics from an engineering culture, not curses.

### Pass D: broad-world vocabulary

Only now expand to ordinary terms:

- region
- frontier
- source
- destination
- memory
- age
- maintenance
- decay
- restoration

### Pass E: optional casual vocabulary

Add small intuitive phenomena only if they emerge from modeled systems. Do not
name a fictional effect before the infrastructure capable of producing it
exists.

## 7. Develop the written-system primitives

Decide what the script must encode before choosing line style.

### Minimum writing primitives

1. Operation root
2. Argument/value
3. Source
4. Target
5. Path
6. Scope/boundary
7. Sequence
8. Condition
9. Guard
10. Duration
11. Repetition
12. Negative/failure
13. Authority
14. Captured versus fresh observation

### Recommended primitive behavior

- **Roots** receive compact, recognizable center marks.
- **Relations** use edges or attachment points.
- **Boundaries** use closed forms.
- **Repetition** uses a visible recurring frame or ring.
- **Conditions** use a branch or gate.
- **Guards** wrap or constrain a body.
- **Values** attach to their typed path.
- **Damage** crosses, erases, interrupts, or duplicates a primitive.

The actual line style comes later.

## 8. Choose a visual grammar

Explore several visual families before selecting one. Do not mix styles in the
first test.

### Candidate families

#### Chiseled/rectilinear

- fixed angles
- compact engineering stamps
- excellent for instruments and durable inscriptions
- risk: can resemble ordinary technical diagrams too quickly

#### Braided/continuous

- roots join through woven paths
- naturally expresses dependencies and recurrence
- risk: can become decorative and ambiguous

#### Circular/orbital

- strong for bounds, cycles, timing, and scope
- aligns with planetary machinery
- risk: generic magical-circle appearance

#### Interrupted-node

- isolated semantic shapes connected by routing lines
- easy to parse and round-trip
- risk: looks like a flowchart rather than a language

#### Layered/stratigraphic

- multiple bands represent operation, target, type, and authority
- strong archaeological aging model
- risk: large inscriptions become tall or dense

### Visual requirements

A promising system must:

- distinguish every semantic operation
- survive incomplete copying
- support both compact and ceremonial forms
- work in one color
- remain legible at small and large scales
- tolerate rotation only when rotation is explicitly meaningful
- separate semantic damage from artistic texture
- preserve path direction and source/target order

### Style exploration exercise

Take one sentence:

```logos
RECONCILE domain.001.firmament.pressure TO 101 kPa;
```

Draw it once in each family. Compare:

- time to understand
- number of distinct marks
- risk of ambiguous direction
- visual weight
- ability to attach a unit
- ease of showing failure
- effect on the feel of the world

Keep the same semantic graph in all versions.

## 9. Establish shape families

After choosing a visual direction, derive a finite visual alphabet.

### Primitive categories

- open boundary
- closed boundary
- straight connector
- branching connector
- terminal connector
- value dot/stack
- unit attachment
- time interval
- repeat frame
- authority seal
- condition gate
- corruption mark
- historical/version mark

### Family consistency rules

Pick and document:

- stroke weight
- corner behavior: sharp, rounded, or cut
- symmetry rule
- preferred angles
- spacing rhythm
- baseline/grid
- nesting depth
- mirror behavior
- orientation behavior
- minimum glyph size

If a mark cannot survive half-size reproduction, it is too detailed.

## 10. Encode complete inscriptions

Build from simple examples:

1. Observe one field.
2. Recall one historical field.
3. Bind a value.
4. Channel energy to one target.
5. Reconcile one target.
6. Repeat one operation.
7. Add one guard.
8. Add a branching condition.
9. Create a multi-domain relation.
10. Compose a complete reactive program.

For each inscription, store:

- English source
- phonetic source
- abstract semantic graph
- final visual composition
- typed IR equivalence
- expected typed output
- permitted failure modes

## 11. Design historical evolution

The final language should plausibly contain eras without becoming arbitrary.

### Four inscription states

#### Original complete form

- high precision
- all semantic marks present
- strongest tooling and authority

#### Scholarly reconstruction

- translated labels
- extra annotations
- still semantically valid

#### Fragmentary form

- missing boundary, unit, or operation
- interpretable only with external evidence
- must remain explicitly incomplete

#### Corrupt or obsolete form

- contradictory edge direction
- unknown fields
- withdrawn glyph version
- cannot be silently promoted to current meaning

Create a rule for every kind of corruption. Do not let “old” merely mean
“decorative.”

## 12. Design by medium

The same semantics may look different across media.

### Utterance

- emphasize short commands
- avoid visually useful but unpronounceable distinctions
- define interruption and ambiguity behavior

### Inscription

- support containment, geometry, and persistence
- preserve orientation or declare it irrelevant
- define erosion and partial-copy rules

### Instrumentation

- allow full precision, diagnostics, units, and typed values
- retain the English scaffold during development

### Communion

- defer most of the surface language
- preserve a structured intent preview and validation layer

Do not require speech and writing to have one-to-one shape similarity if their
semantic roots remain traceable.

## 13. Make a pronunciation-to-script mapping

Only after both layers are stable:

1. choose spoken roots
2. define morphological particles
3. assign abstract semantic glyph roles
4. map each root to a glyph family
5. derive positional/modifier marks
6. test homophones
7. test hand-copy ambiguity
8. test oral-to-written translation

Ask:

- Can a learner infer a written relation from the spoken form?
- Can a damaged written word be reconstructed without guessing?
- Can similar roots remain visually distinct at low resolution?
- Does the script make common syntax easier to write than obscure syntax?

## 14. Validate against semantics

Every candidate must round-trip against the current runtime:

```text
spoken/visual candidate → abstract graph → typed IR → simulation → output
```

Required checks:

- same values and units
- same paths and actor scope
- same sequence and transaction boundaries
- same condition/guard semantics
- same resource requests
- explicit rather than inferred missing data
- no new effect without modeled infrastructure
- no authority or capacity bypass

If two different designs produce the same typed IR, they are alternate
renderings, not different operations.

## 15. Suggested creation sequence

Use this as the practical path:

### Stage 1: Semantic brief

- finalize required concepts
- reject decorative spell vocabulary
- create the operation inventory

### Stage 2: Phoneme pilot

- test 20 words aloud
- reject difficult clusters
- keep roots compact
- choose 1–2 compound rules

### Stage 3: Lexical pilot

- define operations and particles
- define system roots
- define units and state modifiers
- test the 15 existing examples

### Stage 4: Abstract writing pilot

- diagram operations using role labels only
- no final shape style yet
- test complete and corrupt graphs

### Stage 5: Visual study

- render one operation in four visual families
- choose one based on semantic clarity, not novelty

### Stage 6: Glyph alphabet v0

- create 20–40 stable primitives
- document each construction rule
- reject ornamental variants unless they carry meaning

### Stage 7: Corpus v0

- 10 complete inscriptions
- 10 partial inscriptions
- 10 corrupt inscriptions
- 5 obsolete inscriptions
- translations and expected failures

### Stage 8: Usability review

- can another person decode after learning only the documented rules?
- can a copied inscription preserve required meaning?
- can a damaged inscription be marked as damaged?
- can a scribe hand-write it consistently?

### Stage 9: Canon review

Only now decide:

- final roots
- final phonetic forms
- final visual family
- final standard stroke
- what remains dialectal, scholarly, or obsolete

## 16. Maintain three ledgers

Create and maintain:

1. **Semantic ledger**
   - canonical meaning
   - source operation
   - typed IR target
2. **Lexical ledger**
   - root
   - pronunciation
   - morphology
   - compounds
   - era/dialect
3. **Glyph ledger**
   - role
   - construction
   - orientation
   - minimum legibility
   - corruption forms
   - version

Never let a root, phonetic word, or glyph enter the project without an entry in
the relevant ledger.

## 17. Review questions for the creator

Before locking anything in, ask:

1. Does this look engineered rather than ornamental?
2. Does it feel ancient without looking generically runic?
3. Can a familiar expert read infrastructure intent from relationships?
4. Can a later culture misinterpret fragments in plausible ways?
5. Do resources, direction, scope, and failure remain visually meaningful?
6. Is the system stable enough to hand-copy?
7. Does it support both short commands and persistent programs?
8. Can the system generate new vocabulary systematically?
9. Which ambiguities are deliberate erosion and which are unacceptable design
   flaws?
10. What must remain provisional for later review?

## 18. Recommended immediate deliverables

If you are beginning now, produce:

1. a one-page aesthetic brief
2. a phonotactic table
3. a 30-word core lexicon
4. a 12-root semantic family map
5. a path/system naming scheme
6. four visual sketches for one RECONCILE inscription
7. one preferred visual family
8. a 25-mark glyph primitive sheet
9. one complete `CHANNEL` inscription
10. one complete `SUSTAIN` inscription
11. one partial, corrupt, and obsolete variant of each

That is enough to review the direction before committing to a full language.

Related documents:

- [PHONETICS.md](./PHONETICS.md)
- [GLYPH_GRAMMAR.md](./GLYPH_GRAMMAR.md)
- [LANGUAGE_SEMANTICS.md](./LANGUAGE_SEMANTICS.md)
- [INTERFACES.md](./INTERFACES.md)
- [WORLD_LORE.md](./WORLD_LORE.md)
