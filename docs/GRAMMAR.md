# Provisional textual grammar v0.1

ASCII, case-sensitive uppercase keywords, lowercase IDs and field names; UTF-8 files, comments beginning # to end of line. Whitespace is insignificant except separation of tokens. Newlines do not terminate statements. Use semicolons for simple statements and after a WHEN block; SUSTAIN terminates with a semicolon after any WITH clause. No fictional words or geometric syntax yet.

## EBNF

Quoted terminals; braces repeat, brackets optional. Lexical rules below are authoritative regarding paths and units.

```ebnf
program      = { statement }, EOF ;
statement    = let | action, ";" | sustain | release ;
let          = "LET", ident, "=", value, ";" ;
action       = channel | attune | reconcile | inspect ;
channel      = "CHANNEL", expression, "TO", path ;
attune       = "ATTUNE", path, "TO", expression ;
reconcile    = "RECONCILE", path, "TO", expression ;
inspect      = "INSPECT", expression ;
release      = "RELEASE", ident, ";" ;
sustain      = "SUSTAIN", ident, "EVERY", tick_literal, "FOR",
               tick_literal, "{", { job_stmt }, "}",
               [ "WITH", condition ], ";" ;
job_stmt     = action, ";" | when ;
when         = "WHEN", condition, "{", { action, ";" }, "}", ";" ;
condition    = comparison, { "AND", comparison } ;
comparison   = expression, comparator, expression ;
comparator   = ">=" | "<=" | "==" | "!=" | ">" | "<" ;
value        = expression | "DELIMIT", "(", path, ")" ;
expression   = term, { ("+" | "-"), term } ;
term         = unary, { ("*" | "/"), unary } ;
unary        = [ "-" ], atom ;
atom         = number, [ unit ] | "true" | "false" | ident | "(", expression, ")"
             | "WITNESS", "(", path, ")"
             | "RECALL", "(", path, ",", path, ")" ;
tick_literal = positive_integer, "tick" ;
unit         = "EU/tick" | "WU" | "WU/tick" | "GU" | "GU/tick" | "K" | "kPa" | "SU" | "tick" ;
path         = ident, ".", segment, { ".", segment } ;
segment      = ident | digits ;
ident        = lower, { lower | digit | "_" } ;
number       = digits, [ ".", digits ] ;
digits       = digit, { digit } ;
```

Tokenizer: longest-match for comparators, EU/tick, WU/tick and GU/tick; a numeric segment immediately after dot in an existing path is a segment (preserve leading zeros). A decimal literal begins with digits outside a path. No scientific notation, exponent, percent literals, strings, escape sequences, or arbitrary host calls. Identifiers must not be unit tokens or reserved true/false. Source spans include 1-based line and column. Reject illegal tokens and trailing input; never use eval/exec.

## Semantic restrictions

- CHANNEL targets may be `domain.<id>.<firmament|deep|wellspring|anchor|veil|choir|archive|loom>.allocation`; value is EU/tick.
- ATTUNE target `domain.<id>.meridian.calibration`; unitless range 0..1.
- RECONCILE supports pressure or stress only; a known but unsupported physical field is rejected at execution with E_UNRESOLVABLE; desired value must have matching units.
- DELIMIT accepts an existing domain path; domain bindings are inspectable, not interpolatable into paths in v0.1.
- RECALL first argument is epoch ID (`epoch.714`); second is an archived field (`firmament.pressure`, `firmament.temperature`, or `deep.stress`). Archive availability and record integrity must permit retrieval. No implicit fallback to current state.
- WITNESS and INSPECT have no write effect. INSPECT emits typed observation payload or bound domain representation.
- LET identifiers are unique per program, jobs globally unique in world state. No nested SUSTAIN, no LET inside jobs, no RELEASE inside jobs. No empty job or WHEN body.
- EVERY and FOR are positive integer ticks; EVERY <= FOR; limits in execution model.
- WITH is a guard attached only to a SUSTAIN. Guarded INSPECT results are published only after successful evaluation.
- Parser accepts structurally well-formed paths; semantic checker validates known paths, access and types.
- Source order determines LET bindings and top-level statement transaction order. Within one SUSTAIN body duplicate control writes are rejected unless identical; same value may coalesce.

## Examples

```logos
LET historical = RECALL(epoch.714, domain.001.firmament.pressure);
INSPECT WITNESS(domain.001.firmament.pressure);
CHANNEL 20 EU/tick TO domain.001.firmament.allocation;
ATTUNE domain.001.meridian.calibration TO 0.95;
RECONCILE domain.001.firmament.pressure TO historical;
SUSTAIN vigilance EVERY 2 tick FOR 10 tick {
    WHEN WITNESS(domain.001.deep.stress) > 25 SU {
        RECONCILE domain.001.deep.stress TO 20 SU;
    };
} WITH WITNESS(domain.001.lattice.integrity) >= 0.80;
RELEASE vigilance;
```

Note: the last release cancels the just-registered job before a tick; omit it to observe a running job.

## Out-of-scope syntax

No arbitrary assignment, host import, Python evaluation, unrestricted arithmetic on measures, direct mutation of temperature/pressure/stress, implicit physical operations or named spells. Document any grammar evolution with revised EBNF and fixtures.
