# Test strategy

Use unittest + standard library initially. Test behavior rather than coupling to implementation details. Every accepted feature needs positive, negative and boundary cases. Determinism is a first-class invariant.

## Unit tests

- Lexer: longest-match comparator, units, numeric path segments with leading zeros, comment, EOF, spans, malformed token, nested expression limits.
- Parser: precedence and associativity, parentheses, keyword case, required delimiters, no trailing garbage, grammar branches, invalid nested jobs.
- Types: dimensions, scalar multiplication/division, comparison, immutable bindings, nonexistent reference, type errors, boolean comparison only equality/inequality.
- Simulation: exact default tick, supply accounting, saturation, offline consumers, deterministic neighbor order, coupled feedback, bounds after 1,000 steps; test source state remains unchanged during prediction.
- Planner: exact tie-breaks, current-value tolerance, unsupported target, no improvement, depleted supply, offline node, guard projected against same dynamics.
- Runtime: atomic multi-action job, partial top-level transaction policy, read-only check, duplicate job, authorized/unauthorized release and access.
- Scheduler: due dates including inclusive endpoint, expiry with no matching due tick, captured context vs fresh witness, same/different priority, conflict coalescence, guard revalidation, no rollback of past effects.
- Storage: version validation, malicious/unrecognized IR, round-trip equivalence, corrupted JSON, atomic-save failure, active job and actor config restore.

## Integration and regression

Use temporary directories and no network. CLI subprocess tests assert exit code, JSON structure, saved snapshot, and stable diagnostics. Run examples in fresh base worlds unless specified. Golden fixtures may use canonical JSON; never regenerate silently to hide regressions. Add regression when any issue is fixed.

Suggested property-style tests (stdlib deterministic loops, fixed seeds if generating test data): no negative delivered energy, sum delivered <= supply, finite bounds, pure predictions, identical results regardless of dictionary insertion order, failed plan never mutates controls, authority cannot be bypassed via persistence or reactive capture. No live clock dependence.

## Emergence demo

Run two copies of base. In copy A maintain default allocations. In copy B allocate 42 to Firmament and 18 to Deep in domain.001 (total 60 both worlds). Advance ten ticks, compare pressure and stress in 001 and pressure in 002. B should have lower pressure and higher stress in 001 than A; neighboring pressure should differ. Explain through the simulation equations, not magical special cases. This is a toy demonstration, not a physical forecast.

## Verification routine (after implementation)

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
python -m logos --help
python -m logos init --world /tmp/logos-demo.json
python -m logos run examples/03_reconcile.logos --world /tmp/logos-demo.json
python -m logos step 5 --world /tmp/logos-demo.json --json
python -m logos status --world /tmp/logos-demo.json
```

Use a fresh temporary path (Windows users may choose a local temp directory). Target commands are planned, not executable in this design ZIP. Tests should run on Windows and POSIX; no shell-dependent core logic. Copilot should report tests honestly if tooling is unavailable.
