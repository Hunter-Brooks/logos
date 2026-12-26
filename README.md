# LOGOS — The Forgotten Language

> The caretakers were not sorcerers. They were engineers of a world-sized machine.

LOGOS is a fictional ancient engineering language and a real, experimental programming-language project. Its programs operate a simulated planetary infrastructure. Modern inhabitants misinterpret the remnants of that technology as magic. The aim is to discover unexpected phenomena from the interaction of systems, not to implement a catalogue of spells.

**Status:** design package only, v0.1. No executable interpreter or simulation is included. Code snippets and `*.logos` files are intended test inputs, not working software.

## Start here

1. [Foundational doctrine](docs/FOUNDATIONAL_DOCTRINE.md) and [world lore](docs/WORLD_LORE.md): creative boundaries.
2. [Language semantics](docs/LANGUAGE_SEMANTICS.md), [grammar](docs/GRAMMAR.md), [execution model](docs/EXECUTION_MODEL.md): language contracts.
3. [Planetary simulation](docs/PLANETARY_SIMULATION.md): concrete MVP model.
4. [Architecture](docs/ARCHITECTURE.md), [interfaces](docs/INTERFACES.md), [roadmap](docs/ROADMAP.md), [acceptance criteria](docs/ACCEPTANCE_CRITERIA.md), [test strategy](docs/TESTING.md).
5. [Decision register](docs/DECISIONS.md): confirmed versus proposed, and open questions.
6. [Copilot instructions](.github/copilot-instructions.md) and [first implementation prompt](docs/COPILOT_START.md).
7. [Example programs](examples/README.md).

## Getting started with development (future)

Extract the archive so this README and .github are at your repository root. Initialize Git if needed, commit the docs, open the repository in VS Code, and give Copilot the prompt in docs/COPILOT_START.md. Review each phase before the next.

Proposed environment: Python 3.12+, standard library only for runtime; unittest for initial tests; no network, AI, external APIs, or GUI required. Commands below are target commands, not usable until implementation exists:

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

No direct real-world device control. No implementation is part of this initial package.
