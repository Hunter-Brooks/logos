# Planetary simulation v0.1 (provisional)

A small discrete model exists independently of the language. It's a toy engineering environment, not a scientifically accurate planet. Coefficients below provide deterministic testable dynamics, not canon or realistic physical predictions.

## Topology

Three domains domain.001, domain.002, domain.003 in a chain (001 ↔ 002 ↔ 003). Each holds one node of each subsystem. Lattice distributes energy; Firmament regulates pressure and thermal conditions; Deep regulates subsurface stress; Meridian supplies synchronization/efficiency; Wellspring regulates stored water distribution; Anchor corrects local gravitational/geometric displacement; Veil maintains observation clarity; Choir models cross-domain phase synchronization; Archive serves immutable historical reference records; Loom preserves the usability of the fixed adjacency links. Each node has an online flag, readable even if the node is offline; all its other fields are unavailable to WITNESS when offline. Read and control access is mediated. Lattice availability is derived from configuration and may be queried when the Lattice is online. No teleporting resources between domains initially. Neighbor pressure exchange is passive and persists independent of nodes.

World defaults at t=0 (same for all domains except noted):

| Path suffix | Type | Default | Meaning |
|---|---|---:|---|
| lattice.capacity | EU/tick | 80 | rated generation |
| lattice.integrity | fraction | 0.90 | available output multiplier |
| firmament.allocation | EU/tick | 30 | standing requested delivery |
| deep.allocation | EU/tick | 30 | standing requested delivery |
| firmament.pressure | kPa | 106 / 101 / 98 | observable state |
| firmament.temperature | K | 290 | observable state |
| deep.stress | SU | 30 / 20 / 25 | observable state |
| meridian.calibration | fraction | 0.90 | control |
| *.online | Boolean | true | fixture/config flag |
| lattice.available | EU/tick | 72 | derived, not writable |
| wellspring.allocation | EU/tick | 0 | energy requested for pumping |
| wellspring.reserve | WU | 500 | bounded stored water |
| wellspring.demand | WU/tick | 20 | maximum useful flow |
| wellspring.recharge | WU/tick | 4 | passive reserve input |
| wellspring.flow | WU/tick | 0 | derived delivered water |
| anchor.allocation | EU/tick | 0 | energy requested for correction |
| anchor.displacement | GU | 0 | bounded local displacement |
| anchor.load | GU/tick | 0 / 4 | external geometric load |
| anchor.correction | GU/tick | 0 | derived restoration rate |
| veil.allocation | EU/tick | 0 | energy requested for observation recovery |
| veil.interference | fraction | 0 / 0.80 | imposed observation interference |
| veil.clarity | fraction | 1 / 0.20 | derived observation clarity |
| choir.allocation | EU/tick | 0 | energy requested for phase correction |
| choir.phase | fraction | 0 | bounded wrapped local phase |
| choir.drift | fraction/tick | 0 / 0.60 | configured phase drift |
| choir.coherence | fraction | 1 | derived neighbor agreement |
| archive.allocation | EU/tick | 0 | energy requested for retrieval availability |
| archive.integrity | fraction | 1 / 0.20 | node retrieval condition |
| archive.capacity | records | 3 | retained record limit |
| archive.available | fraction | 1 / 0.20 | derived retrieval availability |
| loom.allocation | EU/tick | 0 | energy requested for link stabilization |
| loom.tension | fraction | 0 / 1 | configured link degradation load |
| loom.integrity | fraction | 1 / 0.50 | derived link-endpoint usability |
| loom.link_count | count | 1–2 | number of currently usable incident links |

Read-only reference epoch.714 contains pressure 101 kPa, temperature 288 K and stress 20 SU per domain, with record integrity 1 and all three fields available. Online flags, capacity, integrity and disturbances are scenario configuration, not language-writable. State evolves with explicit ticks.

## Resource accounting

Supply S = capacity × integrity if Lattice online else 0. Each requested allocation in [0, capacity]; Firmament + Deep + Wellspring + Anchor + Veil + Choir + Archive + Loom requested allocation must not exceed S when validating any proposed allocation writes in that domain. An ATTUNE-only plan does not alter allocation. If configuration damage makes standing requests exceed S, effective delivery scales proportionally by S / total requests (0 if S=0 or sum=0); offline consumers receive zero; unused delivery is not reallocated. This accounts for energy allocation per tick, not storage or literal thermodynamics. Never create resource by changing pressure directly.

Effective regulator efficiency e = calibration if Meridian online else 0.25. Online flags and calibration bounded. Delivered A = scaled Firmament allocation if online else 0; D = scaled Deep allocation if online else 0; W = scaled Wellspring allocation if online else 0; H = scaled Anchor allocation if online else 0; V = scaled Veil allocation if online else 0; Q = scaled Choir allocation if online else 0; R = scaled Archive allocation if online else 0; L = scaled Loom allocation if online else 0.

## Update law (six decimal places)

For each domain independently using old pressure P, temperature T, stress X and all old neighbors' pressures:

```text
neighbor_exchange = sum(0.04 * (P_neighbor - P))
pressure_delta = 0.6 - 0.04 * e * A + neighbor_exchange
temperature_delta = 0.1 + 0.01 * X - 0.015 * e * A
stress_delta = 0.8 + 0.02 * abs(P - 101) - 0.05 * e * D

Wellspring flow F = min(2 * W, demand, reserve + recharge)
reserve_delta = recharge - F
temperature_delta -= 0.005 * F
stress_delta -= 0.015 * F

Anchor correction C = min(2 * H, abs(displacement + load))
displacement_delta = load - sign(displacement + load) * C
stress_delta += 0.01 * abs(displacement)

P_next = clamp(P + pressure_delta, 70, 130)
T_next = clamp(T + temperature_delta, 240, 340)
X_next = clamp(X + stress_delta, 0, 100)
reserve_next = clamp(reserve + reserve_delta, 0, 1000)
displacement_next = clamp(displacement + displacement_delta, -100, 100)

clarity = clamp(1 - interference + 0.1 * V, 0, 1)

effective_drift = sign(drift) * max(0, abs(drift) - 0.1 * Q)
phase_next = (phase + effective_drift) mod 1
coherence(domain) = average(1 - abs(phase - neighbor.phase))

archive_available = clamp(archive.integrity + 0.1 * R, 0, 1)

loom_integrity_next = clamp(loom.integrity - 0.05 * tension + 0.1 * L, 0, 1)
usable_link = both endpoint Loom nodes online and integrity >= 0.5
```

All physical units as above; time step fixed. Clamp represents model saturation, not real conservation laws. Quantize stored and compared numeric values to six decimals, using Python Decimal from lexical strings, ROUND_HALF_EVEN; do not quantize intermediate calculations before final output. Process neighbors sorted. At default domain.001 tick 1, A=D=30, e=.9, neighbor exchange=-.2; expected P=105.320000, T=289.995000, X=29.550000. Verify this fixture in tests.

Interpretation: allocation to Firmament can reduce pressure and temperature, and geological stress adds heat; allocation to Deep reduces stress, and pressure divergence increases stress. Wellspring consumes Lattice energy and stored water, but useful flow is capped by demand and available reserve; flow lowers temperature and stress. Meridian changes regulation effectiveness; neighbor coupling propagates effects. Reduced availability can produce secondary phenomena elsewhere over time. Merely adjusting a resource is not a named spell.

Wellspring uses the abstract `WU` and `WU/tick` dimensions for engineering
accounting, not canonical-lore physical units. Its reserve is local to a domain;
there is no neighbor transfer in this phase. Recharge continues passively while
the node is offline, but flow and direct control remain unavailable. The base
fixture leaves Wellspring allocation and flow at zero, preserving the original
pressure, temperature, and stress fixture.

Anchor uses abstract `GU` and `GU/tick` dimensions. It does not rewrite gravity:
it corrects modeled infrastructure displacement toward zero when sufficient
Lattice energy is available. Load and displacement evolve while the Anchor is
offline, but correction and direct control are unavailable. Existing
displacement increases Deep stress through the explicit tick equation.

Veil affects language observation, not physical truth. Non-Veil numeric or
boolean WITNESS reads return `E_OBSCURED` when clarity is below 0.5. Veil paths,
all node `online` flags, and historical RECALL remain readable. Direct control
and planner internals use the exact state; Veil cannot create, erase, or rewrite
a physical field. Delivered Veil energy improves clarity at 0.1 per EU/tick and
is bounded at 1.

Choir does not transport values, bypass authority, or alter other subsystem
fields. It models synchronization state over the fixed adjacency graph.
Delivered energy reduces the absolute phase drift by 0.1 per EU/tick before the
phase update. A node or neighbor that is offline contributes no coherence. Jobs
whose controls or observations reference more than one domain require coherence
of at least 0.75 in every involved domain for that tick. Such failure is
`E_DESYNC` and rejects the candidate job atomically.

Archive records immutable typed values. A RECALL requires the Archive node to be
online, node availability at least 0.5, record integrity at least 0.5, and the
requested field to be present. Archive energy can raise node availability but
cannot repair record integrity or restore missing fields. There is no fallback
to current state, and RECALL never mutates physical state. Reference count per
domain cannot exceed Archive capacity.

Loom does not create, remove, teleport, or rewrite graph edges. It determines
whether each fixed adjacency edge is usable for the current tick. Pressure
exchange and Choir coherence use only usable links. Multi-domain scheduler jobs
must have a usable Loom path among all involved domains or reject `E_LINK`.
Tension decays integrity by at most 0.05 per tick; delivered Loom energy repairs
integrity by 0.1 per EU/tick, capped at one.

## Intent resolver (bounded finite search)

For RECONCILE pressure select Firmament allocation; for stress select Deep
allocation. Keep all other control values fixed (including already proposed
Wellspring, Anchor, Veil, Choir, Archive, or Loom writes in the same action set), and try candidate values of the
corresponding allocation from 0 to floor(S - other requested allocation) in
whole EU/tick increments plus exact remaining ceiling and current value if
feasible. If remaining is negative, reject E_CAPACITY. If target node or
Lattice offline reject E_OFFLINE. Meridian offline degrades efficiency but is
not automatically fatal. If target out of physical bounds E_RANGE.

Predict one tick for each candidate using the same pure dynamics as actual simulation. Choose minimum absolute predicted divergence from target, then minimum absolute change from current allocation, then numerically lowest allocation. If already within tolerance (0.1 kPa or 0.1 SU), keep current feasible allocation; otherwise require predicted divergence strictly smaller than current divergence, or reject E_UNRESOLVABLE. If improvement possible but target not attained, report remaining divergence; do not claim convergence. No global optimality or multi-tick guarantees. Guard validation checks resulting projected state. Sequential reconciliation in one job may depend on previous proposed controls, but duplicate incompatible writes reject candidate. No solver can invent new actuators.

## Scenario fixtures

- base: values above.
- scarcity: domain.001 integrity=.40, requests remain 30+30, rated supply=32; scaling yields 16+16.
- disconnected: domain.002 Firmament offline; write/read of its fields fails except online status; passive pressure evolves.
- degraded sync: domain.001 Meridian offline; efficiency fallback .25; ATTUNE rejects.
- missing epoch: archive lacks epoch.714, RECALL fails.
- anchor-drift: domain.001 Anchor load is 4 GU/tick, with zero initial correction.
- veil-obscured: domain.001 Veil interference is 0.80, giving clarity 0.20.
- choir-desync: domain.001 Choir drift is 0.60 per tick.
- archive-degraded: domain.001 Archive integrity is 0.20 and epoch.714 record integrity is 0.40.
- loom-fractured: domain.002 Loom tension is 1 and starting integrity is 0.50.

Scenario JSON seed definitions to be implemented in phase 1, not bundled as executable data today. All fixtures must be reproducible; no spontaneous random faults initially. Future additions may introduce weather advection, tectonic networks, richer ecology, gravity/anchor, communication/choir and archive/veil as meaningful modeled capabilities, not instant spell APIs. Archive reference support here is data only, not a separate subsystem.
