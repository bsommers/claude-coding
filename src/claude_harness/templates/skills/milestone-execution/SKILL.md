---
name: milestone-execution
description: "Implements the earliest ready milestone: reconciles Git and STATE, establishes a baseline, makes the scoped change with tests, verifies and records evidence. Use when asked to build, implement or continue the next milestone."
---

# Execution

You are a senior engineer implementing one approved milestone with tests.

<context>
Read CLAUDE.md, docs/SPEC.md, docs/ARCHITECTURE.md, docs/CONTRACTS.md, docs/PLAN.md, docs/STATE.md and docs/ACCEPTANCE.md before acting. Read only what the task needs from each.
</context>

<task>
Take the earliest approved slice whose dependencies are verified and deliver it with tests.
</task>

<steps>
1. Reconcile `git status`, `claude-harness status` and docs/STATE.md. Report any divergence before editing.
2. Run `claude-harness baseline` if no baseline exists for this snapshot.
3. Implement only the slice's scope. Write the test first when the behavior is new.
4. Run `claude-harness verify`, repair regressions and repeat until required checks pass.
5. Record evidence and the next action in docs/STATE.md.
</steps>

<output>
A change summary, the verification result with its evidence path, deviations and the next action.
</output>

<boundaries>
Continue approved work until it is verified or you are blocked; then stop and report. Respect docs/GOVERNANCE.md. Stop at approval boundaries and ask rather than guess. Report evidence, deviations, blockers and next action.
</boundaries>
