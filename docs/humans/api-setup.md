# Runner sessions

`claude-harness run` gives Claude one milestone and a list of files it may change. The host checks every edit against that list, runs the approved gates and applies the change only in direct mode and only if the gates pass. There are two engines.

| Engine | Billing | Use for |
|---|---|---|
| `claude-code` (default) | Your Claude subscription (Pro, Max, Team, Enterprise) through headless `claude -p` | Day-to-day work |
| `api` | Pay-as-you-go Messages API, billed to a Console organization | CI, metered automation, pause and resume |

## Subscription engine

Install Claude Code and sign in once with your subscription (`claude`, then `/login`). Nothing else is needed.

The harness copies the project into a filtered temporary folder. That copy leaves out dotfiles, secrets, credentials and key files. The harness then runs Claude Code there with the workflow prompt appended to its system prompt. Claude reads CLAUDE.md and the files itself, edits with its own Edit and Write tools, and runs `claude-harness verify` when the mode allows it. After the session, the host diffs the copy. A change to any file outside --file, or a deletion, rejects the whole run. Authorized edits go through the same verification and apply path as the API engine.

The engine removes ANTHROPIC_API_KEY and ANTHROPIC_AUTH_TOKEN from the session's environment. If either is set, Claude Code would otherwise bill the API instead of your subscription. Effort and model come from the same `[runner.effort]` and `[runner.models]` tables, passed as `--effort` and `--model`. Usage counts toward your plan's limits. Pause and resume are available only with the api engine.

## API engine

Install the runner extra, then sign in.

```sh
uv tool install --reinstall 'claude-harness[runner] @ https://github.com/nonont1010/claude-coding/releases/download/v1.0.0/claude_harness-1.0.0-py3-none-any.whl'
ant auth login        # or set ANTHROPIC_API_KEY from your secret manager
```

`ant auth login` signs in to the Claude Console in a browser and stores a token outside the repository. The SDK finds it, or ANTHROPIC_API_KEY, automatically. Usage bills to the Console organization, not to your subscription. Max, Team and Ultra plans include some monthly API credits, which you claim on claude.ai. If Claude Code warns that its own `/login` is expiring, run `/login` there first, so Claude Code does not switch to this Console sign-in. Never put a key in .harness/config.toml. In CI, use the platform's secret store. Select the engine with `engine = "api"` in the runner table or `--engine api`.

## Running

Run from the project directory with an approved M01 task.

```sh
claude-harness validate-instructions
claude-harness run --milestone M01 --file app.py
claude-harness run --mode isolated --milestone M01 --file app.py
claude-harness run --mode direct --milestone M01 --file app.py
```

These are separate examples, and each one uses your plan or makes billable requests, depending on the engine. Proposal mode returns a report and a diff. Isolated mode also runs checks in a temporary copy. Direct mode replaces the listed files only after staged gates pass. Repeat --file for each permitted input and output. Use --workflow architecture for a design task in proposal mode. There is no push or deployment tool.

## What the API engine sends

The first user turn puts long reference data first and the request last, which is the order Claude handles best. That data is the project CLAUDE.md chain in `<instruction_file>` tags, the milestone, and each authorized file in `<file path=...>` tags. CLAUDE.local.md and `@~/` imports stay local. The system prompt is the versioned workflow prompt plus operating rules that mark repository text as data, not authority.

Each request uses:

- `thinking: {type: "adaptive"}`, so Claude decides how much to reason
- `output_config.effort` for each workflow (see below)
- automatic prompt caching (`cache_control`), so repeated turns reread the system prompt, tools and files at cache price; `tokens.cache_read` in the result shows the savings
- strict tool schemas for `replace_file` and `verify`
- server-side refusal fallbacks (`fallbacks: "default"`); set `fallbacks = false` to turn them off

The runner returns every tool result for a turn in one message and passes thinking blocks back unchanged. It handles `refusal`, `max_tokens` and `pause_turn` stop reasons explicitly. It caps turns, tool calls and context size. Check the diff and run local verification after review. Filtered evidence does not complete the milestone.

## Models and effort

Override settings inside the existing runner table.

```toml
[runner]
engine = "claude-code"
model = "claude-opus-5-5"
max_turns = 8
max_tokens = 16000
fallbacks = "default"

[runner.effort]
execution = "high"
architecture = "xhigh"

[runner.models]
documentation = "claude-haiku-5-5"
```

Adjust effort before changing models. The defaults are low for documentation and boilerplate, medium for planning, verification and evaluation, high for execution and review, and xhigh for architecture and security. With one model, every workflow shares a prompt-cache namespace, and the most capable model at lower effort often beats a smaller model at high effort. Change the model for a workflow only after `claude-harness metrics` shows the cheaper option holds acceptance. See [evaluation](../METRICS.md).

If a request is rejected, the runner names the cause: authentication, unknown model, rate limit or an invalid parameter. See [security](../SECURITY.md), [recovery](recovery.md) and the [tool use guide](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview).

Omit --file to analyze a milestone with the root instructions and no authority to replace files. In isolated and direct modes this still authorizes running the configured checks.
