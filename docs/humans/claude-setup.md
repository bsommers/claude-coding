# Claude Code setup

An installed project gives Claude Code everything it loads on its own: project memory in CLAUDE.md, skills, subagents and permission rules. The installer never edits your home directory.

| Path | What Claude Code does with it |
|---|---|
| `CLAUDE.md` | Loaded into every session at startup. Keep it short: commands, workflow, boundaries. |
| `.claude/CLAUDE.md` | Same as CLAUDE.md. Use one location or the other, not both, unless you are splitting deliberately. |
| `CLAUDE.local.md` | Your personal, untracked project notes. Git-ignored. Never sent by the API runner. |
| `service/CLAUDE.md` | Loaded when Claude works in that folder, after the parent rules. |
| `.claude/skills/<name>/SKILL.md` | Loaded on demand when the task matches the description, or invoked as `/<name>`. |
| `.claude/agents/<name>.md` | Subagents with their own context window, tool list and model. |
| `.claude/settings.json` | Shared permission allow and deny rules, plus hooks in the advanced profile. |
| `~/.claude/CLAUDE.md` | Your personal defaults across all projects. See templates/personal/CLAUDE.md. |

Check what Claude will read, in order, with byte sizes.

```sh
claude-harness validate-instructions --personal --local
claude-harness validate-instructions --folder service/api
claude-harness prompt discovery
```

The first command lists every memory file and import from your home directory down to the project root. The second adds service rules for a nested folder. The third prints a read-only discovery prompt. In Claude Code, run `/project-discovery` or just ask "map this repository"; Claude picks the skill from its description. Inspect the evidence before approving architecture.

## Imports

CLAUDE.md can pull in other files with `@path`, relative to the importing file. The harness resolves imports like Claude Code does: up to five levels deep, skipping code spans and fenced blocks, and it counts imported text against the budget. Imports must stay inside the project. `@~/...` imports are personal: the CLI follows them only with `--personal`, and the runner never does.

If the repository already has AGENTS.md, the installer writes `@AGENTS.md` at the top of the new CLAUDE.md, so you keep one source of truth for both tools instead of a copy.

Imported text loads into every session. A plain Markdown link costs nothing until Claude opens it, so link to long specifications and import only rules that must always apply.

```toml
[instructions]
fallback_filenames = ["TEAM.md"]
max_bytes = 40000
```

These settings in .harness/config.toml affect the harness only. A fallback is read in a folder that has no CLAUDE.md. Claude Code itself does not read fallbacks, so import them from CLAUDE.md as well.

## Skills and subagents

Standard and advanced profiles install fifteen skills that mirror the versioned prompts, and three subagents.

- `independent-reviewer` (Opus, read-only) reviews a milestone in a fresh context and emits findings for `claude-harness review --add`.
- `security-reviewer` (Opus, read-only) traces untrusted input to sinks.
- `verifier` (Sonnet) runs checks and maps each acceptance criterion to an assertion.

Ask for one by name, for example "use the independent-reviewer subagent on M02", or let Claude delegate when the description matches. A subagent does not see your conversation, so give it the milestone ID and diff range.

## Permissions and hooks

.claude/settings.json allows the read-only harness commands and git inspection without prompts. It denies reading .env files, secrets, credentials and key files, `git push` and nested `claude-harness run` sessions, which should be started by a person. Edit it the same way you edit CLAUDE.md: one reviewed change at a time. Put personal approvals in .claude/settings.local.json, which is git-ignored and excluded from evidence fingerprints.

The advanced profile also adds a SessionStart hook that runs `claude-harness recover`, so every session opens with phases, the next milestone and the STATE notes in context. Hooks run commands with your privileges. Read them before you trust a repository.

Further reading: [memory](https://code.claude.com/docs/en/memory), [skills](https://code.claude.com/docs/en/skills), [subagents](https://code.claude.com/docs/en/sub-agents), [settings](https://code.claude.com/docs/en/settings) and [hooks](https://code.claude.com/docs/en/hooks). For prompting style see [prompting Claude](../guides/prompting-claude.md).
