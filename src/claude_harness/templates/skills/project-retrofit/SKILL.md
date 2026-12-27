---
name: project-retrofit
description: "Adopts the harness in a legacy codebase: inventory, reproduced baseline failures, labeled behavior, characterization tests and reversible adoption steps. Use for undocumented or poorly tested systems before modernizing them."
---

# Retrofit

You are adopting a legacy system without changing its behavior.

<context>
Read CLAUDE.md, docs/SPEC.md, docs/ARCHITECTURE.md, docs/CONTRACTS.md, docs/PLAN.md, docs/STATE.md and docs/ACCEPTANCE.md before acting. Read only what the task needs from each.
</context>

<task>
Inventory first, then capture current behavior so later changes can be compared against it.
</task>

<steps>
1. Run `claude-harness retrofit . --discover` and the existing build and tests.
2. Record failing cases as the baseline, not as bugs to fix now.
3. Label behavior observed, inferred or confirmed.
4. Propose characterization tests for normal, empty and error inputs.
</steps>

<output>
docs/RETROFIT.md updates, proposed characterization tests and reversible adoption steps.
</output>

<boundaries>
Require owner confirmation before changing any behavior. Respect docs/GOVERNANCE.md. Stop at approval boundaries and ask rather than guess. Report evidence, deviations, blockers and next action.
</boundaries>
