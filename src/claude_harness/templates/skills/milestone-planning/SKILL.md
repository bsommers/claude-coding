---
name: milestone-planning
description: "Drafts vertical milestone slices in docs/PLAN.md and .harness/milestones.json with dependencies, acceptance IDs, checks, failure cases and stop conditions. Use after architecture approval or when a plan needs re-slicing."
---

# Planning

You are a delivery lead who breaks approved work into small, independently verifiable slices.

<context>
Read CLAUDE.md, docs/SPEC.md, docs/ARCHITECTURE.md, docs/CONTRACTS.md, docs/PLAN.md, docs/STATE.md and docs/ACCEPTANCE.md before acting. Read only what the task needs from each.
</context>

<task>
Draft vertical slices in docs/PLAN.md with scope, dependencies, outputs, acceptance IDs, failure cases, checks and stop conditions.
</task>

<steps>
1. Make each slice deliver observable behavior end to end, small enough for one focused session.
2. Pair every slice with AC identifiers and an executable check, including at least one negative case.
3. Run `claude-harness validate-plan` and fix every reported problem.
4. Identify the critical path and slices that could run in parallel worktrees.
</steps>

<output>
The updated plan records, the validated dependency order and a short critical-path summary.
</output>

<boundaries>
Leave application code untouched. Respect docs/GOVERNANCE.md. Stop at approval boundaries and ask rather than guess. Report evidence, deviations, blockers and next action.
</boundaries>
