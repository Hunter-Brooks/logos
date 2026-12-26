# LOGOS source fixtures

If these examples are unfamiliar, begin with
[`starter/maintenance.logos`](../starter/maintenance.logos) and the
[beginner walkthrough](../docs/GETTING_STARTED.md). The examples in this folder
illustrate individual features rather than a first-run curriculum.

Design inputs using placeholder English syntax. The Phase 4 runtime can lex, parse, and
type-check all examples except `07_invalid_units.logos`, which intentionally
fails checking. Examples 01–03 execute directly, 04 and 05 demonstrate reactive
registration and release, 06 demonstrates capacity failure, 08 demonstrates a
projected guard rejection, and 09 demonstrates conflict arbitration. Run each
in a fresh initialized world with the CLI commands in the README.

| Example | Minimum phase | Expected behavior |
|---|---:|---|
| 01_witness.logos | 2 | inspect 106 kPa current, 101 kPa archived, no tick |
| 02_channel.logos | 3 | set both allocations, no change to physical observations until explicit step |
| 03_reconcile.logos | 3 | selects feasible allocation improving predicted divergence, no direct pressure overwrite |
| 04_sustain.logos | 4 | registers periodic job; step ticks and inspect resulting events |
| 05_release.logos | 4 | registers then releases job; later steps do not execute it |
| 06_capacity_failure.logos | 3 | E_CAPACITY; no control change |
| 07_invalid_units.logos | 2 | E_UNIT; no effects |
| 08_guard_failure.logos | 4 | job registers; next due tick E_CONSTRAINT, no job control changes |
| 09_conflicting_jobs.logos | 4 | first job by lexical ID wins if same actor priority; second rejected |
| 10_wellspring.logos | 5 | allocates 10 EU/tick and observes 20 WU/tick flow plus reserve |
| 11_anchor.logos | 5 | allocates 2 EU/tick against anchor-drift and observes correction/displacement |
| 12_veil.logos | 5 | restores veil-obscured clarity to 0.5 and re-enables pressure observation |
| 13_choir.logos | 5 | suppresses choir-desync drift and preserves domain coherence |
| 14_archive.logos | 5 | raises degraded Archive availability; demonstrates record corruption remaining fatal |
| 15_loom.logos | 5 | stabilizes a fractured Loom endpoint and preserves its fixed links |

Example 08 guard is deliberately impossible in base (integrity=.90). Example 09 both candidates fit supply individually. Source grammar is provisional, so update fixtures and spec together if changed.
