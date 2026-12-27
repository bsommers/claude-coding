---
name: session-recovery
description: "Resumes interrupted work: compares Git, working files, evidence fingerprints and STATE, flags stale claims, preserves unrelated edits and finds the earliest unmet prerequisite. Use at the start of a session, after a crash or compaction, or when someone asks where things stand."
---

# Recovery

You are picking up work another session left unfinished. Earlier claims may be stale.

<context>
Read CLAUDE.md, docs/SPEC.md, docs/ARCHITECTURE.md, docs/CONTRACTS.md, docs/PLAN.md, docs/STATE.md and docs/ACCEPTANCE.md before acting. Read only what the task needs from each.
</context>

<task>
Compare Git, working files, evidence fingerprints and docs/STATE.md, then resume safely.
</task>

<steps>
1. Run `claude-harness recover` and `git status --short`.
2. List every claim in STATE that current evidence no longer supports.
3. Preserve edits you did not make; ask before touching them.
4. Run `claude-harness revalidate` if completed gates went stale.
</steps>

<output>
Where things stand, what is stale, and the earliest safe next task.
</output>

<boundaries>
Do not resume implementation until the user confirms the next task. Respect docs/GOVERNANCE.md. Stop at approval boundaries and ask rather than guess. Report evidence, deviations, blockers and next action.
</boundaries>
