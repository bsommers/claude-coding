# Engineering instructions

This project uses claude-harness. Requirements, plans and evidence live in
files so any session, human or Claude, can resume without chat history.

## Before you edit

- Read docs/INDEX.md, then reconcile docs/STATE.md against `git status` and
  `claude-harness status`. Trust observed checks over notes when they disagree.
- Approved docs/SPEC.md, docs/SECURITY.md and docs/CONTRACTS.md outrank
  docs/ARCHITECTURE.md and docs/PLAN.md. Report contradictions instead of
  picking one silently.
- For anything larger than a small fix, plan first (plan mode or the
  milestone-planning skill) and get the plan approved.

## While you work

- Work on the earliest milestone whose dependencies are Completed. Keep the
  change inside its scope; leave unrelated edits and files alone.
- Write or update a test for each behavior change, including a failure path.
  Run `claude-harness verify` and fix regressions before you report success.
- Delegate wide read-only searches to a subagent so the main context stays
  focused on the change.

## Before you hand off

Record evidence, decisions, blockers and the next action in docs/STATE.md.
Say plainly what you verified and what you did not.

## Ask first

Never weaken or skip a gate, send secrets, publish, deploy, delete data or
change a public contract without explicit approval. These have consequences
outside the repository, so a human owns them.

## Python projects

Prefer uv for new Python projects. Use `uv init --bare` only when starting a
Python project without a manifest. Use `uv add` for dependencies, `uv add --dev`
for development tools, and `uv run` for tests and scripts. Commit `uv.lock` and
keep `.venv/` out of Git. Use `uv sync --locked` to reproduce a committed lockfile.
Respect existing tooling and lockfiles. Ask before migrating package managers.
If uv is unavailable, use the project's documented setup or a virtual environment
for a new unlocked project. Report missing uv for locked checks.
