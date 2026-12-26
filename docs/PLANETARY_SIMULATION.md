# Planetary simulation v0.1 (provisional)

A small discrete model exists independently of the language. It's a toy engineering environment, not a scientifically accurate planet. Coefficients below provide deterministic testable dynamics, not canon or realistic physical predictions.

## Topology

Three domains domain.001, domain.002, domain.003 in a chain (001 ↔ 002 ↔ 003). Each holds one node of each subsystem. Lattice distributes energy; Firmament regulates pressure and thermal conditions; Deep regulates subsurface stress; Meridian supplies synchronization/efficiency. Each node has an online flag, readable even if the node is offline; all its other fields are unavailable to WITNESS when offline. Read and control access is mediated. Lattice availability is derived from configuration and may be queried when the Lattice is online. No teleporting resources between domains initially. Neighbor pressure exchange is passive and persists independent of nodes.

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

Read-only reference epoch.714 contains pressure 101 kPa, temperature 288 K and stress 20 SU per domain. Online flags, capacity, integrity and disturbances are scenario configuration, not language-writable. State evolves with explicit ticks.

## Resource accounting

Supply S = capacity × integrity if Lattice online else 0. Each requested allocation in [0, capacity]; combined requested allocation must not exceed S when validating any proposed allocation writes in that domain. An ATTUNE-only plan does not alter allocation. If configuration damage makes standing requests exceed S, effective delivery scales proportionally by S / total requests (0 if S=0 or sum=0); offline consumers receive zero; unused delivery is not reallocated. This accounts for energy allocation per tick, not storage or literal thermodynamics. Never create resource by changing pressure directly.

Effective regulator efficiency e = calibration if Meridian online else 0.25. Online flags and calibration bounded. Delivered A = scaled Firmament allocation if online else 0; D = scaled Deep allocation if online else 0.

## Update law (six decimal places)

For each domain independently using old pressure P, temperature T, stress X and all old neighbors' pressures:

```text
neighbor_exchange = sum(0.04 * (P_neighbor - P))
pressure_delta = 0.6 - 0.04 * e * A + neighbor_exchange
temperature_delta = 0.1 + 0.01 * X - 0.015 * e * A
stress_delta = 0.8 + 0.02 * abs(P - 101) - 0.05 * e * D

P_next = clamp(P + pressure_delta, 70, 130)
T_next = clamp(T + temperature_delta, 240, 340)
X_next = clamp(X + stress_delta, 0, 100)
```

All physical units as above; time step fixed. Clamp represents model saturation, not real conservation laws. Quantize stored and compared numeric values to six decimals, using Python Decimal from lexical strings, ROUND_HALF_EVEN; do not quantize intermediate calculations before final output. Process neighbors sorted. At default domain.001 tick 1, A=D=30, e=.9, neighbor exchange=-.2; expected P=105.320000, T=289.995000, X=29.550000. Verify this fixture in tests.

Interpretation: allocation to Firmament can reduce pressure and temperature, and geological stress adds heat; allocation to Deep reduces stress, and pressure divergence increases stress. Meridian changes regulation effectiveness; neighbor coupling propagates effects. Reduced availability can produce secondary phenomena elsewhere over time. Merely adjusting a resource is not a named spell.

## Intent resolver (bounded finite search)

For RECONCILE pressure select Firmament allocation; for stress select Deep allocation. Keep all other control values fixed (including already proposed writes in same action set), and try candidate values of corresponding allocation from 0 to floor(S - other requested allocation) in whole EU/tick increments plus exact remaining ceiling and current value if feasible. If remaining is negative, reject E_CAPACITY. If target node or Lattice offline reject E_OFFLINE. Meridian offline degrades efficiency but is not automatically fatal. If target out of physical bounds E_RANGE.

Predict one tick for each candidate using the same pure dynamics as actual simulation. Choose minimum absolute predicted divergence from target, then minimum absolute change from current allocation, then numerically lowest allocation. If already within tolerance (0.1 kPa or 0.1 SU), keep current feasible allocation; otherwise require predicted divergence strictly smaller than current divergence, or reject E_UNRESOLVABLE. If improvement possible but target not attained, report remaining divergence; do not claim convergence. No global optimality or multi-tick guarantees. Guard validation checks resulting projected state. Sequential reconciliation in one job may depend on previous proposed controls, but duplicate incompatible writes reject candidate. No solver can invent new actuators.

## Scenario fixtures

- base: values above.
- scarcity: domain.001 integrity=.40, requests remain 30+30, rated supply=32; scaling yields 16+16.
- disconnected: domain.002 Firmament offline; write/read of its fields fails except online status; passive pressure evolves.
- degraded sync: domain.001 Meridian offline; efficiency fallback .25; ATTUNE rejects.
- missing epoch: archive lacks epoch.714, RECALL fails.

Scenario JSON seed definitions to be implemented in phase 1, not bundled as executable data today. All fixtures must be reproducible; no spontaneous random faults initially. Future additions may introduce weather advection, tectonic networks, water, ecological systems, gravity/anchor, communication/choir and archive/veil as meaningful modeled capabilities, not instant spell APIs. Archive reference support here is data only, not a separate subsystem.
