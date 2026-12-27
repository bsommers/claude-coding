# Prompting Claude for engineering work

These habits make Claude Code sessions and runner prompts more reliable. Each one is applied in this distribution's CLAUDE.md, skills, prompts and runner.

## Say what done looks like

Claude does what you ask, precisely. "Fix the bug" invites a minimal patch. "Fix the bug, add a regression test that fails before the fix, run `claude-harness verify` and report the evidence path" gets the whole job. Name the deliverable, the checks and the stop condition. Every skill here ends with an `<output>` and a `<boundaries>` section for that reason.

## Give the reason, not just the rule

"Never push" is followed. "Ask before pushing, because a push publishes to other people" is followed and also generalizes to cases the rule did not list, such as publishing a release. Short reasons beat ALL-CAPS emphasis. Modern Claude models take instructions seriously, so shouting tends to make them over-apply a rule rather than follow it better. The instruction-audit skill flags heavy emphasis for this reason.

## Structure long input with XML tags

Wrap distinct material in descriptive tags so instructions, data and examples cannot blur together: `<milestone>`, `<file path="src/app.py">`, `<instruction_file>`, `<task>`. Claude does not need special tag names; consistent, descriptive ones are enough. The runner builds every request this way.

## Put long documents first and the question last

With large context, place reference material at the top and the request at the end. In Claude Code, paste the log or spec, then ask. The runner's first turn puts instruction files, milestone and files first and closes with `<task>`.

## Ask for evidence

Ask Claude to quote the line it relies on, cite `path:line`, or separate observed, inferred and confirmed facts. This keeps answers tied to the repository and makes review fast. Discovery and review prompts require it.

## Let it plan, then let it work

For anything non-trivial, use plan mode or ask for a plan and stop. Approve or correct the plan, then ask for implementation. Mixing "design this" and "build this" in one ambiguous request is the most common source of rework.

## Give Claude a way to check itself

Claude's work improves sharply when it can run tests, a linter or `claude-harness verify` and see results. Prefer "make this test pass" to "make this work". Keep checks fast and deterministic so Claude runs them often.

## Use effort and thinking deliberately

Claude decides how much to reason with adaptive thinking. Effort sets how hard it tries: low for boilerplate, medium for planning, high for implementation and review, xhigh for architecture and security. Raise effort on hard problems before you switch models. In Claude Code, words such as "think hard about the failure modes" also invite deeper reasoning for one request.

## Parallelize independent work

Claude can run independent tool calls at the same time. Say so when it helps: "read these four files in parallel", or "use subagents to survey each service". Fan out reading, not writing. Keep one writer per checkout.

## Keep the main context clean

Context is the scarcest resource in a long session. Delegate searches and reviews to subagents, `/clear` between unrelated tasks, and keep CLAUDE.md short. See [context engineering](context-engineering.md).

## Show, do not just tell

One concrete example of the output you want, such as a finding in REV JSON or a test in house style, constrains format better than a paragraph of description. Make examples varied enough that Claude copies the pattern, not the specifics.

Further reading: [Claude prompt engineering overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview) and [Claude Code best practices](https://code.claude.com/docs/en/best-practices).
