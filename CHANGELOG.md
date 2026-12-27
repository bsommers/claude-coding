# Changes

## 1.0.1

- The Claude Code engine now tells Claude what the run allows: no shell in propose mode, only `claude-harness verify` in isolated and direct modes, and suggested docs/STATE.md entries go in the report instead of the file. Before this, workflow prompts asked for commands the run denies.
- First end-to-end run of the subscription engine against the real `claude` CLI.

## 1.0.0

Initial Claude distribution, ported from codex-coding 1.0.1.

- CLAUDE.md memory chain: `.claude/CLAUDE.md`, `CLAUDE.local.md`, nested folders, `~/.claude/CLAUDE.md` and `@path` imports resolved in Claude Code's order with a byte budget. Existing AGENTS.md files are imported, not copied.
- Fifteen Claude Code skills generated from the same source as the versioned prompts, including the new instruction-audit, plus finding-remediation for hardening.
- Subagents: independent-reviewer, security-reviewer and verifier.
- `.claude/settings.json` permission rules. The advanced profile adds a SessionStart recovery hook.
- Runner engines: headless Claude Code on the user's subscription (default) and the Messages API with adaptive thinking, per-workflow effort and model, automatic prompt caching, strict tools, refusal fallbacks and explicit stop-reason handling.
- Guides for prompting Claude and context engineering.
