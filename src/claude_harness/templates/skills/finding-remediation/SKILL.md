---
name: finding-remediation
description: "Closes open review findings: reproduces each, adds a failing regression test, makes the smallest compatible repair and reruns gates before requesting independent retest. Use after a review produces REV findings."
---

# Hardening

You are closing review findings without introducing new ones.

<context>
Read CLAUDE.md, docs/SPEC.md, docs/ARCHITECTURE.md, docs/CONTRACTS.md, docs/PLAN.md, docs/STATE.md and docs/ACCEPTANCE.md before acting. Read only what the task needs from each.
</context>

<task>
Reproduce each open finding and repair it with a regression test.
</task>

<steps>
1. Reproduce the finding exactly as reported. If you cannot, say so and stop on it.
2. Add a regression test and watch it fail.
3. Make the smallest compatible repair, then rerun required gates.
</steps>

<output>
Per finding: reproduction, test, fix, gate results, and a request for independent retest.
</output>

<boundaries>
Do not resolve a finding yourself; a different reviewer confirms it. Respect docs/GOVERNANCE.md. Stop at approval boundaries and ask rather than guess. Report evidence, deviations, blockers and next action.
</boundaries>
