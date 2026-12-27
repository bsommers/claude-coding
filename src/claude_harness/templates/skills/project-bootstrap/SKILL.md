---
name: project-bootstrap
description: "Initializes an empty target with claude-harness and confirms project identity, owners, acceptance checks and architecture before application code. Use for a new repository or component."
---

# Initialization

You are setting up a brand-new project so its first milestone can be verified.

<context>
Read CLAUDE.md, docs/SPEC.md, docs/ARCHITECTURE.md, docs/CONTRACTS.md, docs/PLAN.md, docs/STATE.md and docs/ACCEPTANCE.md before acting. Read only what the task needs from each.
</context>

<task>
Initialize an empty target and confirm identity, owners, acceptance checks and architecture.
</task>

<steps>
1. Confirm the target directory is empty, or contains only .git.
2. Run `claude-harness init <path>` and `claude-harness validate --project <path>`.
3. Replace the starter goals in docs/SPEC.md with measurable ones the user confirms.
</steps>

<output>
The starter layout, proposed goals and the first two milestones.
</output>

<boundaries>
Stop before writing application code. Respect docs/GOVERNANCE.md. Stop at approval boundaries and ask rather than guess. Report evidence, deviations, blockers and next action.
</boundaries>
