# Provisional forgotten-language phonetics

Status: **Phase 6 design proposal; not executable and not fictional canon.**

The first proposal follows the reviewed “precise engineering register”: clipped
one-syllable operational words, mostly open vowels, stops, liquids, and
nasals. It is intentionally easy to pronounce, visually compact, and difficult
to confuse with final lore because the source English and typed IR remain
authoritative.

## Sound inventory

Consonants: `k q t p d g n m s r l v h z`

Vowels: `a e i o u`

The provisional inventory has no tone, no nasalization, no ejectives, and no
unstated length distinction. `q` is retained as a future compact stop marker but
is unused by v1 lexemes. Stress is on the only vowel in each base word.

## Keyword lexicon

| English scaffold | Provisional word | Semantic role |
|---|---|---|
| LET | `tek` | immutable binding |
| DELIMIT | `dor` | domain boundary |
| WITNESS | `kel` | current observation |
| RECALL | `kar` | archived reference |
| INSPECT | `sek` | publish typed value |
| CHANNEL | `tan` | bounded energy flow |
| TO | `en` | directed target |
| ATTUNE | `var` | calibration |
| RECONCILE | `nok` | finite intent resolution |
| SUSTAIN | `ven` | bounded persistence |
| EVERY | `tir` | period |
| FOR | `dem` | duration |
| WHEN | `rak` | condition |
| WITH | `tok` | projected guard |
| AND | `es` | conjunction |
| RELEASE | `met` | termination without rollback |
| true | `tha` | affirmative Boolean |
| false | `nuz` | negative Boolean |

The words have no executable spelling yet. They must not be added to the lexer
or snapshots before review.

## Identifiers and literals

Identifiers are not assigned invented vocabulary in this checkpoint. Design
tools render each Unicode code point as `lit-xx` in hexadecimal so the spelling
is reversible and cannot silently collide with a future root word.

Numbers, paths, units, operators, and delimiters remain on the English
instrumental side of the interface. Their phonetic/geometric treatment remains
open. A future layer may map stable system names, but those names are not final
canon and should be reviewed separately.

## Review questions

- Should keywords be one syllable consistently, or may later compounds use
  case-like or aspect-like particles?
- Should the final language distinguish mandatory resource consumption in the
  verb itself, or leave it wholly in type checking?
- Should `WITNESS` and `RECALL` share a root with different aspect marks?
- Which phonemes should be difficult for a degraded utterance frontend to
  distinguish?

These questions must remain open; changing a provisional phonetic form does not
change AST or IR meaning.

For a staged creative workflow, see [LEXICON_CREATION_GUIDE.md](./LEXICON_CREATION_GUIDE.md).
