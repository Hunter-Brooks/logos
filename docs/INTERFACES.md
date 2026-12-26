# Interfaces: one semantic language, multiple media

Confirmed: all four possible; distinct capabilities and limitations. The following properties are design proposals, relative not numerical laws.

| Medium | Strength | Limitation | Planned software representation |
|---|---|---|---|
| Utterance | rapid short instructions | sequential, pronunciation/interruption, lower complexity | phonetic tokenization → AST/IR |
| Inscription | geometric constraints, persistent expressions | precision and setup, physical medium | glyph graph with validated topology → IR |
| Communion | immediate intent, perception | concentration, cognition, limited complexity | explicit intent frontend; possible later AI with strict validation |
| Instrumentation | full precision, programs, validation | dependent on functioning hardware | text CLI → AST/IR (MVP) |

All are representations of the same semantic operations. Authority is runtime context, not magical punctuation. A correctly formed geometric expression cannot evade resource limits. Different frontends may express subsets of the IR. Distinguish in-world capability from software feature availability.

## MVP: instrumental interface

Target commands (proposed):

- `logos init --world <path> [--scenario base|scarcity|disconnected|degraded-sync|missing-epoch]`: create fresh snapshot, refuse overwrite.
- `logos run <file> --world <path> [--actor caretaker] [--json]`: parse, validate, execute statements; no implicit time.
- `logos check <file> --world <path> [--actor caretaker] [--json]`: no mutation; static validation only, no guarantee of runtime success.
- `logos step <ticks> --world <path> [--json]`: advance deterministic scheduler (trusted local simulator command).
- `logos status --world <path> [--json]`: current telemetry and active jobs (trusted local diagnostic command).
- `logos repl --world <path> [--actor caretaker]`: optional after core CLI; multiline brace-aware entry or explicit :step, :status, :quit.

Use argparse and no GUI. Exit 0 success, 2 command/parse/static/runtime rejection, 1 storage/internal failure. step returns success when clock advances even with job rejection events. JSON output a stable envelope containing success, events, errors and tick; human diagnostics on stderr; no debug noise in JSON mode. Actor selection is a simulation convenience, not production security.

## Later inscription design

Geometry carries actual semantics: containment may establish domain/scope; connections may represent references, dependency or flow; orientation may represent reference frame; rings may encode duration/guards. Do not finalize these mappings until type system is stable. Prototype editor with explicit node/edge semantic metadata first; only later infer semantics from freehand shapes. Round-trip test graph and textual AST/IR equivalence. Preserve disconnected or ambiguous marks as errors.

## Later vocal and mental

Invent phonemes/words after semantics. Deterministic transliteration first, speech recognition optional. For mental intent, translate structured intent to canonical IR and present preview/validation; never let an AI directly alter world state. Hybrid interfaces can combine compatible expressions in one job. Terminal integration only after API stabilizes; no Rainmeter dependence in core.
