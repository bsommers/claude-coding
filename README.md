# Claude Engineering Harness

Turn a requirement into a tested milestone with a record another engineer, or another Claude session, can resume. Adopt the workflow in an empty directory, keep an existing team's conventions, or document a legacy system before changing it. The harness speaks Claude Code natively: it installs CLAUDE.md project memory, skills, subagents and permission rules. Its runner works inside your Claude subscription by default.

Python 3.11+ runs the core offline with no dependencies. Install for your account with [uv](https://docs.astral.sh/uv/).

```sh
uv tool install https://github.com/nonont1010/claude-coding/releases/download/v1.0.0/claude_harness-1.0.0-py3-none-any.whl
```

For a **system-wide installation** on Linux or macOS, run `make install-system` from this checkout. See [installation options](INSTALL.md) for prerequisites, upgrades and offline setup.

Then run from any directory you own.

```sh
claude-harness init demo
cd demo
claude-harness doctor
claude-harness verify
claude                      # Claude Code loads CLAUDE.md, skills and subagents
```

The first check verifies project structure. Add application tests before you claim product acceptance.

## What Claude gets

| Installed | Purpose |
|---|---|
| `CLAUDE.md` | Short project memory: workflow, gates and what needs approval. Imports an existing AGENTS.md instead of copying it. |
| `.claude/skills/` | Fifteen skills (discovery, planning, execution, verification, review, retrofit, recovery and more) that load only when relevant, or run as `/milestone-execution` and similar |
| `.claude/agents/` | `independent-reviewer` and `security-reviewer` (Opus, read-only) and `verifier` (Sonnet), each in its own context window |
| `.claude/settings.json` | Pre-approved read-only harness and git commands, with denies for .env, secrets, keys and `git push`. The advanced profile adds a SessionStart recovery hook. |
| `docs/` | SPEC, CONTRACTS, ACCEPTANCE, PLAN and STATE, so progress lives in files, not in a transcript |

## Subscription or API

Everything above runs inside Claude Code on your subscription. `claude-harness run` hands one milestone and an explicit file list to Claude, verifies the result, and applies it only if the gates pass. By default it drives headless Claude Code, so it also uses your subscription. Set `engine = "api"` to use the Messages API instead, for CI or metered automation. That engine uses adaptive thinking, per-workflow effort, prompt caching, strict tools and refusal fallbacks. See [runner sessions](docs/humans/api-setup.md).

| Goal | Start here |
|---|---|
| Understand the lifecycle | [Methodology](docs/guides/methodology.md) |
| Prompt Claude well | [Prompting Claude](docs/guides/prompting-claude.md) · [Context engineering](docs/guides/context-engineering.md) |
| Create a project | [Quickstart](QUICKSTART.md) |
| Adopt in place | [Existing projects](docs/humans/existing-project.md) |
| Recover undocumented behavior | [Retrofit](docs/humans/retrofit.md) |
| Configure Claude Code | [Memory, skills, subagents and permissions](docs/humans/claude-setup.md) |
| Run milestones through Claude | [Runner](docs/humans/api-setup.md) |
| Work over many sessions | [Extended tasks](docs/humans/long-running-tasks.md) · [Recovery](docs/humans/recovery.md) |
| Start an agent | [Agent entry point](docs/agents/START-HERE.md) |
| Set authority | [Governance](docs/GOVERNANCE.md) |
| Explore the distribution | [Documentation index](docs/INDEX.md) · [Examples](docs/tutorials/examples.md) · [Install](INSTALL.md) |

```mermaid
flowchart LR
 Discovery --> Architecture --> Planning --> Implementation --> Verification --> Review --> Hardening --> Release
 Verification -->|Failures| Implementation
 Review -->|Findings| Implementation
```

Use a trusted, single-writer checkout. Read the [security model](docs/SECURITY.md) before enabling hooks or automation, or running commands from a repository. A port of [codex-coding](https://github.com/bsommers/codex-coding) for Claude. MIT licensed. Contributions welcome via [CONTRIBUTING.md](CONTRIBUTING.md).
