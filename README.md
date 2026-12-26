# LOGOS — The Forgotten Language

> The caretakers were not sorcerers. They were engineers of a world-sized machine.

LOGOS is a fictional ancient engineering language and a real, experimental programming-language project. Its programs operate a simulated planetary infrastructure. Modern inhabitants misinterpret the remnants of that technology as magic. The aim is to discover unexpected phenomena from the interaction of systems, not to implement a catalogue of spells.

**Status:** Phase 6 design checkpoint implemented. The deterministic simulation,
language frontend, typed execution, authority, controls, reconciliation, reactive
scheduling, snapshot persistence, headless CLI, Wellspring, Anchor, Veil, Choir, Archive, and Loom are
available. A provisional precise phonetic lexicon and abstract geometric
inscription grammar now exist under `logos.design`. They are design tooling only:
the executable English lexer, runtime, CLI, and snapshot schema remain unchanged.

## Start here

New to LOGOS? Start with the [beginner walkthrough](docs/GETTING_STARTED.md) and
the runnable [starter project](starter/README.md).

1. [Foundational doctrine](docs/FOUNDATIONAL_DOCTRINE.md) and [world lore](docs/WORLD_LORE.md): creative boundaries.
2. [Language semantics](docs/LANGUAGE_SEMANTICS.md), [grammar](docs/GRAMMAR.md), [execution model](docs/EXECUTION_MODEL.md): language contracts.
3. [Planetary simulation](docs/PLANETARY_SIMULATION.md): concrete MVP model.
4. [Architecture](docs/ARCHITECTURE.md), [interfaces](docs/INTERFACES.md), [roadmap](docs/ROADMAP.md), [acceptance criteria](docs/ACCEPTANCE_CRITERIA.md), [test strategy](docs/TESTING.md).
5. [Decision register](docs/DECISIONS.md): confirmed versus proposed, and open questions.
6. [Copilot instructions](.github/copilot-instructions.md) and [first implementation prompt](docs/COPILOT_START.md).
7. [Example programs](examples/README.md).

## Implemented checkpoints

Phase 1 implements the three-domain chain, typed immutable state, offline
observations, proportional resource delivery, the documented deterministic tick
equations, all five scenario fixtures, and six-decimal `Decimal` quantization.
Phase 2 implements source spans and diagnostics, all provisional grammar forms,
typed unit-aware checking, immutable typed IR, and read-only evaluation of
`LET`, `DELIMIT`, `WITNESS`, `RECALL`, and `INSPECT`. It passes acceptance
requirements A01–A10. Phase 3 adds actor-scoped `CHANNEL` and `ATTUNE`, capacity
and online checks, bounded pressure/stress `RECONCILE`, and exact top-level
transaction semantics. It passes A11–A18.
Phase 4 adds captured `SUSTAIN` jobs, `WHEN`, projected `WITH` guards, conflict
arbitration, `RELEASE`, deterministic stepping, canonical atomic JSON snapshots,
and the `init`, `check`, `run`, `step`, and `status` CLI. It passes A19–A32.
Wellspring adds bounded local reserves, Lattice-backed pumping, WU/WU-tick
accounting, and temperature/stress coupling. It preserves A01 and adds A33–A38.
Anchor adds bounded displacement/load correction, Lattice-backed stabilization,
GU/GU-tick accounting, and Deep-stress coupling. It preserves prior fixtures
and adds A39–A44.
Veil adds deterministic observation interference, energy-backed recovery, and
`E_OBSCURED` without altering physical state. It preserves prior fixtures and
adds A45–A50.
Choir adds deterministic cross-domain phase/coherence, energy-backed drift
reduction, and atomic `E_DESYNC` gating for multi-domain jobs. It adds A51–A56.
Archive turns RECALL into an explicit subsystem-backed operation with node
availability, immutable record integrity, field presence, and bounded capacity.
It adds A57–A62.
Loom stabilizes the fixed adjacency graph, controls pressure/Choir connectivity,
and gates multi-domain jobs with `E_LINK`. It adds A63–A68 without adding
BIND/SEVER or mutable topology syntax.

Phase 6 adds no executable fictional syntax. See
[PHONETICS.md](docs/PHONETICS.md) and [GLYPH_GRAMMAR.md](docs/GLYPH_GRAMMAR.md)
for the reviewable proposals, limitations, and open aesthetic decisions. To
design the real lexicon and glyphs, follow
[LEXICON_CREATION_GUIDE.md](docs/LEXICON_CREATION_GUIDE.md).

Python 3.12+ is required. From the repository root:

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
```

A minimal programmatic step:

```python
from pathlib import Path

from logos import compile_and_execute, create_world

world = create_world()
result = compile_and_execute(
    Path("examples/01_witness.logos").read_text(),
    world,
)
for observation in result.observations:
    print(observation.value, observation.unit)

control = compile_and_execute(
    "CHANNEL 40 EU/tick TO domain.001.firmament.allocation;",
    world,
)
print(control.success, control.world.domain("domain.001").firmament.allocation)
```

The programmatic runtime defaults to actor `caretaker`; pass an actor name or
profile as the third argument to `compile_and_execute` to test `observer`,
`caretaker_peer`, or `administrator`. Reactive jobs can be advanced with
`step_runtime` and persisted with the runtime repository.

## CLI

From the repository root:

```sh
python -m logos --help
python -m logos init --world world.json
python -m logos check examples/03_reconcile.logos --world world.json
python -m logos run examples/03_reconcile.logos --world world.json
python -m logos step 5 --world world.json --json
python -m logos status --world world.json --json
python -m logos run examples/10_wellspring.logos --world world.json
python -m logos init --world anchor.json --scenario anchor-drift
python -m logos run examples/11_anchor.logos --world anchor.json
python -m logos step 1 --world anchor.json
python -m logos init --world veil.json --scenario veil-obscured
python -m logos run examples/12_veil.logos --world veil.json
python -m logos init --world choir.json --scenario choir-desync
python -m logos run examples/13_choir.logos --world choir.json
python -m logos step 1 --world choir.json
python -m logos init --world archive.json --scenario archive-degraded
python -m logos run examples/14_archive.logos --world archive.json
python -m logos init --world loom.json --scenario loom-fractured
python -m logos run examples/15_loom.logos --world loom.json --actor administrator
python -m logos step 1 --world loom.json
```

`run` and `check` default to the caretaker actor. Use `--actor observer`,
`--actor caretaker_peer`, or `--actor administrator` for another mock profile.
Exit code 0 is success, 2 is a command/static/runtime rejection, and 1 is a
storage/internal failure. JSON mode emits one stable envelope on stdout and no
human diagnostics on stderr.

The runtime uses snapshot schema v7. Existing older snapshots are intentionally
rejected with `E_STORAGE`; initialize a new world rather than silently migrating
missing Wellspring, Anchor, or Veil state.

## Future development

Extract the archive so this README and .github are at your repository root. Initialize Git if needed, commit the docs, open the repository in VS Code, and give Copilot the prompt in docs/COPILOT_START.md. Review each phase before the next.

Python 3.12+, standard library only for runtime; unittest for tests; no network,
AI, external APIs, or GUI required:

```sh
python -m venv .venv
# Activate your virtual environment
python -m pip install -e .
python -m unittest discover -s tests -v
python -m logos --help
python -m logos run examples/01_witness.logos --world world.json
```

## North star

A caretaker redirects resources, establishes constraints or reconciles states. The world responds through modeled mechanisms and feedback. A discovered effect should be explainable by infrastructure behavior, not a special-case spell handler.

No direct real-world device control.
