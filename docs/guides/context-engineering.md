# Context engineering

Everything Claude reads competes for the same window: CLAUDE.md, imports, tool output, files and the conversation. What stays out matters as much as what goes in.

## Layers and when they load

| Layer | Loads | Put here |
|---|---|---|
| `~/.claude/CLAUDE.md` | Every session, every project | Personal style and habits |
| `CLAUDE.md` and imports | Every session in this repository | Commands, workflow, hard boundaries |
| `service/CLAUDE.md` | When working in that folder | Component test commands and owners |
| Skill descriptions | Every session (one line each) | When to use the skill |
| Skill bodies | Only when the task matches | Procedures, checklists, output formats |
| Subagents | In their own window | Wide reading, independent review |
| docs/ (linked, not imported) | When Claude opens them | Specifications, contracts, history |

The rule of thumb: if Claude needs it in every session, write it in CLAUDE.md in one line. If it is a procedure, make it a skill. If it is reference, link it. `claude-harness validate-instructions` enforces a byte budget (40 KB by default) over CLAUDE.md files and their imports.

## Memory that survives sessions

The transcript does not survive a session, so keep anything worth keeping in files:

- docs/STATE.md holds observations, decisions, blockers and the next action.
- .harness/state.json and evidence records bind acceptance to a snapshot fingerprint.
- `claude-harness recover` (or the advanced SessionStart hook) loads both at the start.

After `/compact` or a crash, Claude rebuilds context from these files, not from memory of the chat. The session-recovery skill does exactly this.

## Subagents for isolation

A subagent starts with an empty context, reads what it needs, and returns only its conclusion. Use one when reading is wide and the answer is small: surveying a monorepo, reviewing a diff without the author's framing, or checking security across modules. Its fresh start is also what makes an independent review independent.

## Caching on the API

The runner keeps the system prompt, tool list and first turn byte-stable across a run, and uses automatic prompt caching, so later turns reread them at cache price. Avoid timestamps or random IDs in those parts. `tokens.cache_read` in the run result shows whether caching worked. Changing the model or effort level mid-run would invalidate the cache, so each run keeps one of each.

## Signs of context trouble

- Claude repeats a mistake you corrected: compact with a focus, or clear and restate from STATE.md.
- Claude ignores a CLAUDE.md rule: the file may be oversized or contradictory. Run the instruction-audit skill.
- Answers get vague in a long session: delegate the next search to a subagent.
