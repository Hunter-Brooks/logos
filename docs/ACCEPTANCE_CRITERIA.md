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
| A33 | 5 | CHANNEL 10 EU/tick to Wellspring, then step once | flow=20 WU/tick; reserve=484 WU; temperature=289.895000; stress=29.250000 |
| A34 | 5 | same base world with and without Wellspring flow | pumped world has lower temperature and stress and unchanged pressure |
| A35 | 5 | scarcity with standing allocations 30/30/20 | deliveries 12/12/8 total 32; Wellspring flow=16 WU/tick |
| A36 | 5 | Wellspring offline | online status readable; fields/control unavailable; flow=0; passive recharge advances |
| A37 | 5 | inspect and compare WU/WU/tick values | dimension-correct parser/checker behavior; incompatible units rejected |
| A38 | 5 | save and load a world with Wellspring control | schema v3 round-trip preserves allocation, reserve, demand, recharge, and flow derivation |
| A39 | 5 | step anchor-drift once | displacement=4 GU; correction=0; first-tick stress remains 29.550000 |
| A40 | 5 | allocate 2 EU/tick to Anchor in anchor-drift, then step | correction=4 GU/tick; displacement returns to 0 |
| A41 | 5 | scarcity with standing allocations 30/30/20 for Anchor | Firmament/Deep/Anchor deliveries are 12/12/8 total 32 |
| A42 | 5 | Anchor offline | online status readable; fields/control unavailable; correction=0; load still advances displacement |
| A43 | 5 | inspect GU/GU-tick and invalid Anchor channel unit | typed unit behavior and incompatible units rejected |
| A44 | 5 | save/load an Anchor world | current schema preserves allocation, displacement, load, and derived correction |
| A45 | 5 | WITNESS pressure in veil-obscured without recovery | E_OBSCURED; no observation |
| A46 | 5 | allocate Veil 2 then 3 EU/tick in veil-obscured | clarity 0.4 remains obscured; clarity 0.5 permits pressure 106 |
| A47 | 5 | read online flags and Veil telemetry while obscured | values remain readable |
| A48 | 5 | scarcity with Veil standing allocation 20 | Firmament/Deep/Veil deliveries are 12/12/8 total 32 |
| A49 | 5 | Veil offline | Veil control unavailable; current WITNESS obscured; online status readable |
| A50 | 5 | save/load a Veil world | current schema preserves allocation, interference, and derived clarity |
| A51 | 5 | step choir-desync once | domain.001 phase=0.600000; coherence=0.400000 |
| A52 | 5 | Choir allocations 2 and 6 EU/tick | effective drift/phase are 0.4 and 0; coherence is 0.6 and 1 |
| A53 | 5 | scarcity with Choir standing allocation 20 | Firmament/Deep/Choir deliveries are 12/12/8 total 32 |
| A54 | 5 | Choir offline | telemetry unavailable, online status readable, drift continues, coherence=0 |
| A55 | 5 | multi-domain job spans two Choir domains before/after desync | first due tick accepted; later incoherent tick rejects E_DESYNC atomically |
| A56 | 5 | save/load Choir with active job | schema v5 preserves phase, drift, allocation, and typed IR job |
| A57 | 5 | allocate 3 EU/tick in archive-degraded and inspect availability | Archive availability reaches 0.5 threshold |
| A58 | 5 | repaired node attempts to recall corrupt epoch record | E_REFERENCE; energy does not repair record integrity |
| A59 | 5 | Archive offline | RECALL/control fail; online status remains readable |
| A60 | 5 | scarcity with Archive standing allocation 20 | Firmament/Deep/Archive deliveries are 12/12/8 total 32 |
| A61 | 5 | missing field or capacity violation | explicit E_REFERENCE or state validation rejection |
| A62 | 5 | save/load Archive with active job | schema v6 preserves node state, record metadata, and typed IR |
| A63 | 5 | step loom-fractured once | domain.002 integrity=0.45 and incident links become unusable |
| A64 | 5 | allocate 1 EU/tick to domain.002 Loom | next integrity=0.55 and links remain usable |
| A65 | 5 | compare pressure after unusable Loom link | neighbor exchange changes through modeled link removal |
| A66 | 5 | scarcity with Loom standing allocation 20 | Firmament/Deep/Loom deliveries are 12/12/8 total 32 |
| A67 | 5 | multi-domain job with broken Loom path | E_LINK atomically; single-domain job remains admissible |
| A68 | 5 | save/load Loom with active job | schema v7 preserves tension, integrity, allocation, and typed IR |
| D01 | 6 | compare Phase 6 keyword lexicon | every scaffold keyword has exactly one provisional precise phonetic word and no duplicates |
| D02 | 6 | render a provisional identifier | hexadecimal `lit-xx` sequence decodes reversibly without claiming canon vocabulary |
| D03 | 6 | inspect semantic glyph mappings | each operation maps to an explicit abstract glyph role |
| D04 | 6 | validate inscription corpus | complete, partial, corrupt, and obsolete states are represented; corruption references are explicit |
| D05 | 6 | run executable English examples | Phase 6 design tooling does not change lexer, IR, CLI, snapshots, or world behavior |

## Definition of done

All A01–A68 pass automated tests, and D01–D05 pass Phase 6 design checks or documented reproducible CLI verification where installation required. No unresolved P0/P1 failures. Test failure is not waived because an illustration looks plausible. Latest README describes actual supported commands. Report all deviations, optional features, and test commands actually run. No requirement for original glyphs, AI, network or GUI in MVP.
