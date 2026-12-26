# Getting started with LOGOS

LOGOS is a small programming language for maintaining a simulated planetary
machine. You write a `.logos` file, run it against a saved world, and explicitly
advance the world by ticks. It is headless: there is no graphical interface and
no background real-time simulation.

The current executable language is the provisional **English scaffold**. The
fictional words and geometric notation in the Phase 6 documents are design
proposals and are not accepted by the command-line tool yet.

## What you need

- Python 3.12 or newer
- A terminal in the LOGOS repository root
- A text editor

Install the package once:

```sh
python -m pip install -e .
```

On this project's Windows development machine, if `python` is not on `PATH`,
use:

```powershell
C:\Users\walah\AppData\Local\Programs\Python\Python312\python.exe -m pip install -e .
```

Verify installation:

```sh
python -m logos --help
```

## The basic model

A LOGOS world contains three domains:

- `domain.001`
- `domain.002`
- `domain.003`

Each domain has infrastructure systems. A beginner mainly needs:

- `firmament`: pressure and temperature regulation
- `deep`: subsurface stress regulation
- `lattice`: available energy

Programs request operations. They do not directly overwrite physical state.
For example, `CHANNEL` changes an allocation now, but pressure, temperature, and
stress change only when you run `logos step`.

Paths look like:

```text
domain.001.firmament.pressure
domain.001.deep.stress
domain.001.firmament.allocation
```

## Starter project

Create a folder for your program:

```powershell
mkdir starter
```

Create `starter/maintenance.logos`:

```logos
# Observe the local region before acting.
LET region = DELIMIT(domain.001);
LET historical_pressure = RECALL(epoch.714, domain.001.firmament.pressure);

INSPECT region;
INSPECT WITNESS(domain.001.firmament.pressure);
INSPECT historical_pressure;

# Ask the resolver to choose an allocation that improves pressure.
RECONCILE domain.001.firmament.pressure TO historical_pressure;
```

Save the file, then initialize a separate world snapshot:

```powershell
python -m logos init --world starter/world.json
```

Expected result:

```text
tick=0
```

The snapshot starts at tick 0 and refuses to overwrite an existing file. Delete
`starter/world.json` if you intentionally want to start over, or use a new path.

Check the program without changing the world:

```powershell
python -m logos check starter/maintenance.logos --world starter/world.json
```

Successful check output:

```text
tick=0
```

`check` proves the complete program parses and type-checks. It does not prove
that every runtime resource or authority request will succeed.

Run it:

```powershell
python -m logos run starter/maintenance.logos --world starter/world.json
```

Typical output:

```text
tick=0
RECONCILE domain.001.firmament.pressure
domain.001
106.000000 kPa
101.000000 kPa
```

The exact event display may vary as the project evolves. The important points
are:

1. The region observation is `domain.001`.
2. Current pressure is `106 kPa`.
3. The archived reference is `101 kPa`.
4. RECONCILE changes a control allocation, not pressure directly.
5. The tick is still 0.

Inspect the saved state:

```powershell
python -m logos status --world starter/world.json
```

For machine-readable output:

```powershell
python -m logos status --world starter/world.json --json
```

Advance one simulated tick:

```powershell
python -m logos step 1 --world starter/world.json
```

Then inspect it again:

```powershell
python -m logos status --world starter/world.json
```

Physical pressure, temperature, and stress now reflect one deterministic tick.
No wall-clock time passed inside the model unless you explicitly stepped it.

## Write a reactive job

Add another file, `starter/restore.logos`:

```logos
LET target = RECALL(epoch.714, domain.001.firmament.pressure);

SUSTAIN pressure_watch EVERY 1 tick FOR 5 tick {
    WHEN WITNESS(domain.001.firmament.pressure) > target + 1 kPa {
        RECONCILE domain.001.firmament.pressure TO target;
    };
} WITH WITNESS(domain.001.lattice.integrity) >= 0.80;
```

Run it:

```powershell
python -m logos run starter/restore.logos --world starter/world.json
```

This registers a job named `pressure_watch`. The job:

- becomes due every tick
- remains active for at most five ticks
- reads current pressure freshly on each due tick
- only attempts RECONCILE when pressure is more than 1 kPa above the target
- is rejected for that tick if its projected guard fails

Advance five ticks:

```powershell
python -m logos step 5 --world starter/world.json
```

Check active jobs:

```powershell
python -m logos status --world starter/world.json
```

After the fifth tick, the job expires. Existing allocation settings remain;
expiration does not roll back prior physical effects.

## Essential statements

### Observe

```logos
INSPECT WITNESS(domain.001.firmament.pressure);
```

`WITNESS` reads the current simulated state.

### Read history

```logos
LET target = RECALL(epoch.714, domain.001.firmament.pressure);
```

`RECALL` reads an immutable archived record. It never substitutes the current
value if the record is missing or corrupt.

### Direct allocation

```logos
CHANNEL 40 EU/tick TO domain.001.firmament.allocation;
```

`CHANNEL` requests a bounded energy allocation. It may fail with
`E_CAPACITY` if the Lattice supply cannot support the combined requests.

### Calibrate

```logos
ATTUNE domain.001.meridian.calibration TO 0.95;
```

Calibration is a dimensionless value from 0 to 1.

### Declare a target

```logos
RECONCILE domain.001.firmament.pressure TO 101 kPa;
```

RECONCILE searches the explicitly modeled finite actuator choices. It reports
an error if no feasible one-tick plan improves the divergence. It never writes
pressure directly.

### Persist behavior

```logos
SUSTAIN vigilance EVERY 2 tick FOR 10 tick {
    RECONCILE domain.001.deep.stress TO 20 SU;
} WITH WITNESS(domain.001.lattice.integrity) >= 0.80;
```

The job fires on ticks 2, 4, 6, 8, and 10, assuming it remains valid.

### Release a job

```logos
RELEASE vigilance;
```

Release removes the job but does not undo allocations or past physical effects.

## Safety and failure behavior

- A missing semicolon or type error rejects the complete program before any
  effect occurs.
- A later runtime failure keeps earlier successful top-level actions committed.
- A failed statement stops the remaining statements.
- Tick simulation is explicit. `run` does not advance time.
- Controls are bounded by Lattice capacity and node availability.
- Observations, writes, and jobs obey actor scope.
- Physical values use explicit units.
- A snapshot is data, never executable Python or LOGOS source.

Common diagnostics:

| Code | Meaning |
|---|---|
| `E_PARSE` | malformed syntax, such as a missing semicolon |
| `E_UNIT` | incompatible unit or dimension |
| `E_AUTH` | actor lacks scope |
| `E_CAPACITY` | combined energy requests exceed available supply |
| `E_OFFLINE` | required node is offline |
| `E_REFERENCE` | archived record is missing or unusable |
| `E_OBSCURED` | Veil clarity is too low for current observation |
| `E_DESYNC` | multi-domain Choir coherence is too low |
| `E_LINK` | no usable Loom path exists between job domains |
| `E_CONSTRAINT` | projected job guard failed |

## Useful next steps

1. Run `examples/01_witness.logos` to learn observation.
2. Run `examples/02_channel.logos` to learn explicit controls.
3. Run `examples/03_reconcile.logos` to compare imperative and declarative
   operation.
4. Run `examples/04_sustain.logos` to register a job.
5. Run `examples/10_wellspring.logos` through `examples/15_loom.logos` only
   after you are comfortable with the base three systems.

Keep programs in separate files and use a fresh world snapshot when exploring a
new example. The fictional phonetics and glyphs in the Phase 6 documents are
not executable yet.
