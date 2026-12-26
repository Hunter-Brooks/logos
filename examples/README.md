# LOGOS source fixtures

Design inputs using placeholder English syntax. These are not executed yet; no application is included. Run independently in fresh base worlds after relevant phase. Use the final CLI per README.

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

Example 08 guard is deliberately impossible in base (integrity=.90). Example 09 both candidates fit supply individually. Source grammar is provisional, so update fixtures and spec together if changed.
