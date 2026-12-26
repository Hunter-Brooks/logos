# Copilot kickoff

Open repository root in VS Code, enable Copilot Agent and paste the following. This package is design only. Phase 1 creates the actual code.

> Read README.md, .github/copilot-instructions.md and all files in docs/. Treat the confirmed decisions in DECISIONS.md as binding and technical proposals as the v0.1 contract. Identify any blocking ambiguity or contradiction before editing, and propose a concise implementation plan for Phase 1 only. Implement the headless deterministic planetary simulation in Python 3.12+ with standard-library dependencies, using the topology, resource accounting, tick equations, scenario fixtures and six-decimal Decimal policy in PLANETARY_SIMULATION.md. Create minimal packaging and tests. Meet A01–A05 in ACCEPTANCE_CRITERIA.md. Do not implement the lexer, interpreter, GUI, glyphs, AI or terminal integration yet. Run unit tests, report the exact commands and results, identify assumptions/deviations, and stop at the Phase 1 checkpoint for my review.

## Follow-up prompts

Phase 2: Read updated docs and Phase 1 code. Implement the lexer, parser, typed AST/checker/IR and read-only execution per grammar/semantics. Meet A06–A10; explicitly reject unimplemented write/job execution. Test valid and invalid examples; stop for review.

Phase 3: Implement imperative controls, authority, planner and declarative reconciliation against the existing simulation. Meet A11–A18; include capacity rejection, scope rules, offline behavior, and exact transaction semantics. Do not invent spells. Test and stop for review.

Phase 4: Complete reactive scheduling, durable JSON and CLI. Meet A19–A32, rerun the full matrix, run the emergence demo and document actual setup/commands. Stop before new systems or visual language.

## Review checklist for Hunter

1. Is the code working, not merely scaffolded?
2. Can the output be explained by state transitions and resources?
3. Does the phase respect scope and confirmed lore?
4. Are concrete examples and failure conditions tested?
5. Did Copilot document technical changes instead of making silent assumptions?
