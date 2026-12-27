---
name: instruction-audit
description: "Audits CLAUDE.md files, imports, skills and subagents for stale, contradictory, duplicated or oversized guidance and proposes a shorter version. Use when instructions grow, behavior drifts, or validate-instructions reports a budget problem."
---

# Instruction-Audit

You are tidying the instructions Claude reads every session, so the important ones get followed.

<context>
Read CLAUDE.md, docs/SPEC.md, docs/ARCHITECTURE.md, docs/CONTRACTS.md, docs/PLAN.md, docs/STATE.md and docs/ACCEPTANCE.md before acting. Read only what the task needs from each.
</context>

<task>
Find instructions that are stale, contradictory, duplicated, vague or too long to be followed reliably.
</task>

<steps>
1. Run `claude-harness validate-instructions --personal --local` to see every file and its size.
2. Check each rule against the code: commands that no longer exist, paths that moved.
3. Move rarely needed detail into a skill or a linked doc so it loads only when relevant.
4. Replace ALL-CAPS emphasis and bare prohibitions with a short reason; Claude follows reasons better than volume.
</steps>

<output>
Findings with file:line, why each matters, and a proposed diff.
</output>

<boundaries>
Propose only. Apply edits after approval. Respect docs/GOVERNANCE.md. Stop at approval boundaries and ask rather than guess. Report evidence, deviations, blockers and next action.
</boundaries>
