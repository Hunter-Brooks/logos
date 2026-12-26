# Copilot project instructions

You are implementing LOGOS, an experimental language for fictional planetary engineering.

## Read before editing
Start at README.md. Read docs/DECISIONS.md, FOUNDATIONAL_DOCTRINE.md, LANGUAGE_SEMANTICS.md, GRAMMAR.md, EXECUTION_MODEL.md, PLANETARY_SIMULATION.md, ARCHITECTURE.md, ROADMAP.md, ACCEPTANCE_CRITERIA.md, TESTING.md and relevant interface/lore docs. Treat C decisions as binding; P as provisional technical contract; O as unresolved. If two normative documents disagree, surface the conflict and propose a small reconciliation, do not invent canon.

## Scope and discipline
- Only implement the requested phase. Do not leap to UI, glyphs, voice, AI, terminal integration, or later simulation systems.
- Python 3.12+ standard library; unittest; typed dataclasses/Enums/Decimal where helpful.
- Keep language, runtime, planner and simulation independent.
- All physical effects must originate in the simulation's modeled infrastructure and dynamics. Never add named spells or direct physical state writes to language operations.
- No eval, exec, dynamic imports, external network, device control, host execution or pickle.
- A valid expression can still fail. Preserve source spans, explicit diagnostics, deterministic order, accounting, authority and locality.
- Implement tests with each feature and relate them to acceptance IDs.
- Examples are fixtures, not working code until their phase is implemented. Do not weaken tests to fit incorrect implementation.
- Preserve existing creative decisions and terminology; provisional vocabulary is not final lexicon.
- Document assumptions, deviations and new decisions in DECISIONS.md. Ask before changing confirmed worldbuilding, high-impact architecture, dependencies or scope; reasonable local implementation decisions may be documented without blocking.
- Keep secrets out of repo. No external service or paid dependency.
- After a phase, run tests, report exact results (or inability to run), demonstrate changes and stop for review.

## Architectural constraints
Simulation owns physical state. Parser creates syntax, checker lowers typed IR, resolver plans concrete allowed controls, authority/guard/capacity validate plans, execution commits controls, ticks advance physics. Persistent jobs revalidate each time. Store deterministic JSON, never host objects or arbitrary executable payloads.

## Working style
Small coherent commits, type annotations for public APIs, concise docstrings for non-obvious semantics. Prefer simple and inspectable structures over premature framework abstraction. Keep README commands accurate. Do not claim a feature is implemented or tested if it is not.
