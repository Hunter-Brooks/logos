# Tests

Run the complete suite from the repository root:

```sh
python -m unittest discover -s tests -v
```

The tests cover A01–A18: deterministic simulation, resource accounting,
cross-domain propagation, lexer/parser behavior, source spans, typed arithmetic,
read-only observations, authority, atomic controls, offline/capacity failures,
bounded planning, and exact transaction behavior. Phase 4 additionally covers
A19–A32: schedule/expiry semantics,
reactive conditions, guards, conflicts, capture behavior, release/revocation,
snapshot validation and round trips, atomic-write failure, CLI envelopes/exit
codes, and the ten-tick emergence demo.

Phase 5 Wellspring tests cover A33–A38: exact flow/reserve accounting,
cross-domain energy competition, temperature/stress coupling, offline and
depletion behavior, dimensional typing, and schema-v3 persistence.
Anchor tests cover A39–A44: drift, correction, stress coupling, scarcity,
offline behavior, GU/GU-tick typing, and schema-v3 persistence.
Anchor tests run against the current schema-v4 snapshot format while validating
the Anchor fields.
Veil tests cover A45–A50: obscured witnesses, threshold recovery, exempt
telemetry/RECALL, scarcity, offline behavior, and scheduler rejection.
Choir tests cover A51–A56: phase/coherence, drift correction, scarcity,
offline nodes, multi-domain scheduler gating, and schema-v5 jobs.
Archive tests cover A57–A62: retrieval thresholds, immutable corruption, field
availability, capacity, offline behavior, scarcity, and schema-v6 jobs.
Loom tests cover A63–A68: fracture thresholds, repair, pressure/coherence
connectivity, scarcity, E_LINK scheduler rejection, and schema-v7 jobs.

Phase 6 design tests cover D01–D05 without changing runtime syntax: phonetic
coverage/uniqueness, reversible identifier spelling, glyph-role mappings, and
complete/partial/corrupt/obsolete inscription validation.
