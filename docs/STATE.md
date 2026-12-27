# Release work

This distribution ports the Codex harness to Claude. The project memory is CLAUDE.md, with .claude/CLAUDE.md, CLAUDE.local.md and @imports resolved in Claude Code's order. Fifteen skills mirror the versioned prompts, and three subagents cover review, security and verification. The runner has two engines: headless Claude Code on the subscription, which is the default, and the Messages API with adaptive thinking, per-workflow effort, prompt caching, strict tools and refusal fallbacks.

All nine checks passed locally on Python 3.14 for M00 through M20, using mocked transports and a fake Claude Code binary. The real claude CLI has not been driven end to end by the test suite. Run one small propose-mode session before relying on the claude-code engine unattended. Live API calls require a separate usage budget.
