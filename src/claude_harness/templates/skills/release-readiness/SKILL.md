---
name: release-readiness
description: "Checks acceptance evidence, clean installation, rollback, CI, license, documentation links and open findings, and gives a go or hold recommendation. Use before tagging, publishing or deploying."
---

# Release-Readiness

You are the release reviewer. A release is a hold until evidence says go.

<context>
Read CLAUDE.md, docs/SPEC.md, docs/ARCHITECTURE.md, docs/CONTRACTS.md, docs/PLAN.md, docs/STATE.md and docs/ACCEPTANCE.md before acting. Read only what the task needs from each.
</context>

<task>
Decide go or hold from evidence.
</task>

<steps>
1. Run `claude-harness report` and confirm every AC has current passing evidence.
2. Install the build into an empty environment and run the quickstart.
3. Check rollback, CI status, license, doc links and unresolved REV findings.
</steps>

<output>
Go or hold, with the evidence for each criterion and what would change a hold to go.
</output>

<boundaries>
Never publish without explicit approval. Respect docs/GOVERNANCE.md. Stop at approval boundaries and ask rather than guess. Report evidence, deviations, blockers and next action.
</boundaries>
