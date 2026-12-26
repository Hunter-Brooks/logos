# Acceptance matrix

These are testable requirements for v0.1, not assertions of completed functionality. IDs can appear in issues and test names.

| ID | Phase | Given / when | Required observable outcome |
|---|---:|---|---|
| A01 | 1 | base world, step once | tick=1; domain.001 P=105.320000, T=289.995000, X=29.550000 |
| A02 | 1 | identical state and control, step twice in independent runs | byte-equivalent canonical state and equal event order |
| A03 | 1 | scarcity scenario, current requests 30+30 | each effective delivery 16; total 32; standing requests stay unchanged |
| A04 | 1 | domain.002 Firmament offline | no delivery to it; dynamics still advance; online status query allowed |
| A05 | 1 | alter domain.001 pressure in otherwise identical fixture, step | neighbor pressure differs in 002; no instant change in 003 on first tick |
| A06 | 2 | valid grammar examples | source spans, expected typed AST/IR; complete consumption |
| A07 | 2 | missing semicolon, invalid token, mismatched brace | stable diagnostics, no effects |
| A08 | 2 | pressure + 1 SU; unknown path; division by zero | typed/runtime rejection as appropriate; no direct mutation |
| A09 | 2 | inspect current pressure and epoch reference | 106 kPa and 101 kPa in base domain.001 at tick 0; unchanged world |
| A10 | 2 | missing epoch scenario | E_REFERENCE; no substituted default |
| A11 | 3 | CHANNEL 40 into Firmament with Deep 30, base | success; allocation changes, pressure unchanged until step |
| A12 | 3 | CHANNEL 50 with Deep 30, base supply 72 | E_CAPACITY; controls unchanged |
| A13 | 3 | observer attempts write; caretaker writes outside scope | E_AUTH; world unchanged |
| A14 | 3 | write offline Firmament or ATTUNE offline Meridian | E_OFFLINE, no mutation |
| A15 | 3 | reconcile base pressure 106 toward 101 | finite candidate plan, predicted divergence lower; no direct physical overwrite |
| A16 | 3 | request pressure above 130 or unsupported temperature reconciliation | E_RANGE or E_UNRESOLVABLE respectively; no effects |
| A17 | 3 | malformed last statement after syntactically valid action | entire parse/check fails before first action |
| A18 | 3 | first action succeeds, second runtime capacity fails | first stays committed, second unchanged, remaining statements skipped |
| A19 | 4 | job EVERY 2 FOR 5 registered t=0 | fires on ticks 2 and 4; expires after tick 5; no automatic rollback |
| A20 | 4 | WHEN condition evaluates false | skips actions; physical simulation still advances |
| A21 | 4 | conflicting jobs same control, same priority | lexically first job wins, loser E_CONFLICT; no partial loser writes |
| A22 | 4 | two jobs write different controls jointly exceeding supply | earlier accepted, later E_CAPACITY, combined controls remain feasible |
| A23 | 4 | WITH projected condition fails | candidate job writes rejected together; tick still advances |
| A24 | 4 | later candidate invalidates prior accepted guard | reject later job; preserve prior projected guard |
| A25 | 4 | revoked owner, due stored job | E_AUTH event; no write; job remains until expiry/release |
| A26 | 4 | save/load with job then step | same due schedule, state and deterministic events as uninterrupted run |
| A27 | 4 | release active job before scheduled tick | no subsequent execution; existing controls remain |
| A28 | 4 | job captures LET observation vs fresh WITNESS | captured value unchanged; fresh value reflects current state |
| A29 | 4 | invalid version, malformed saved IR or oversized program | rejected explicitly, saved state unchanged |
| A30 | 4 | fresh checkout, follow README after implementation | documented package setup and CLI commands work on Python 3.12 |
| A31 | 4 | run/check/status/step in JSON mode | stable envelope, no stray logs, correct error exit codes |
| A32 | 4 | two initial worlds differ only in redistribution policy | diverging pressure/stress/temperature over multiple ticks explained by modeled feedback, no spell-specific implementation |

## Definition of done

All A01–A32 pass automated tests or documented reproducible CLI verification where installation required. No unresolved P0/P1 failures. Test failure is not waived because an illustration looks plausible. Latest README describes actual supported commands. Report all deviations, optional features, and test commands actually run. No requirement for original glyphs, AI, network or GUI in MVP.
