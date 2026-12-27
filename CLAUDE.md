# claude-coding

This repository distributes claude-harness, a stdlib-only Python CLI,
plus the CLAUDE.md, skills, subagents and prompts it installs into projects.

## Commands

- `make verify`: every gate (structure, ruff, mypy, benchmark and five unittest suites)
- `make test-unit` (and test-integration, test-contract, test-security, test-e2e)
- `python3 scripts/gen-workflows.py`: regenerate prompts and skills

## Rules

- Edit workflows in scripts/gen-workflows.py and regenerate. Never hand-edit
  src/claude_harness/prompts or templates/skills; the two must stay identical
  in substance, and a contract test counts them.
- .claude/skills and .claude/agents are symlinks to the shipped templates, so
  this repository runs on its own skills. Changing a template changes them.
- The core must stay importable without third-party packages (NFR-001).
  Only messages.py may import `anthropic`, and only lazily.
- Tests never call a model. Use the transport and agent injection points in
  execution.run.
- Mention a `claude-harness <command>` in docs only if the CLI has it; the
  contract test checks every mention and every relative link.
