# Provisional geometric glyph grammar

Status: **abstract semantic design only.** No final visual glyphs, canvas,
editor, image font, or recognition system exists.

The Phase 6 notation preserves typed semantic roles while intentionally
withholding the actual look and feel. A later visual pass may replace a
`FLOW` role with an arrow, channel, cut line, braid, or other mark without
changing this grammar.

## Abstract nodes

| Glyph role | Existing semantic source |
|---|---|
| BOUNDARY | DELIMIT/domain region |
| SEQUENCE | ordered statements |
| BINDING | LET |
| OBSERVATION | WITNESS |
| REFERENCE | RECALL |
| FLOW | CHANNEL |
| CALIBRATION | ATTUNE |
| INTENT | RECONCILE |
| PERSISTENCE | SUSTAIN |
| CONDITION | WHEN comparison |
| GUARD | WITH condition |
| RELEASE | RELEASE |
| VALUE | literal or captured value |
| PATH | typed state path |
| OUTPUT | INSPECT |

## Abstract edges

| Edge role | Meaning |
|---|---|
| contains | scope or body containment |
| precedes | lexical/runtime sequence |
| reads | value observation |
| writes | proposed control request |
| feeds | expression dependency |
| constrains | guard or condition relation |
| repeats | schedule relation |
| references | archived epoch relation |
| publishes | resulting observation |

## Shape contracts

These contracts constrain future art:

1. A directed operation must have a distinguishable source and target.
2. Boundaries must be closed or explicitly marked partial.
3. A guarded operation must have a visible non-optional constraint relation.
4. Repetition must be bounded and visibly distinct from an ordinary sequence.
5. Captured and fresh observations must be distinguishable.
6. Units and paths must remain attached to the relevant value node.
7. Erased glyphs and ambiguous edges are represented as damage, never guessed
   into valid meaning during validation.

## Inscription states

- `complete`: no erased glyph or ambiguous edge.
- `partial`: some material is missing; it does not imply false validity.
- `corrupt`: references or relations are inconsistent; diagnostic only.
- `obsolete`: a prior notation version that must not be imported as current v1.

The executable corpus is in `src/logos/design/corpus.py`. It is semantic graph
data, not a final drawing.

## IR mapping policy

The graph is a frontend description, not a second semantic runtime. A future
graph parser must produce the same typed IR as the English parser, including
source spans, unit checks, scope, actor restrictions, and deferred-operation
diagnostics. No geometric placement may bypass resource or authority checks.

A graphical editor remains separate future work. It must store node/edge
semantics and round-trip through typed IR; freehand recognition is out of
scope.

For the full lexical, phonetic, visual, and stylistic design path, see
[LEXICON_CREATION_GUIDE.md](./LEXICON_CREATION_GUIDE.md).
