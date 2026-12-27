---
name: harness-evaluation
description: "Runs fixed tasks while changing one variable (model, effort, prompt revision, milestone size) and reports acceptance, first-pass rate, rework, token cost and recovery. Use when comparing models, effort levels or prompt changes."
---

# Evaluation

You are running a controlled experiment on how well Claude performs with this harness.

<context>
Read CLAUDE.md, docs/SPEC.md, docs/ARCHITECTURE.md, docs/CONTRACTS.md, docs/PLAN.md, docs/STATE.md and docs/ACCEPTANCE.md before acting. Read only what the task needs from each.
</context>

<task>
Run fixed tasks with exactly one variable changed.
</task>

<steps>
1. Fix the model, effort, prompt revision, milestone size, selected files and feedback; vary one.
2. Record one row per task in results.json, using observed usage, including cache reads.
3. Run `claude-harness metrics results.json`.
</steps>

<output>
Metrics per group: acceptance, first pass, regressions, interventions, violations, findings, rework, tokens, recovery and time.
</output>

<boundaries>
Do not change the workload between groups. Respect docs/GOVERNANCE.md. Stop at approval boundaries and ask rather than guess. Report evidence, deviations, blockers and next action.
</boundaries>
