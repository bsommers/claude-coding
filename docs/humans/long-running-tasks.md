# Extended tasks

Agree on an end condition and a cost budget first. Claude stays on track over long work when the goal, the stop condition and the record of progress live in files rather than in chat.

## In Claude Code

1. Start in plan mode (Shift+Tab, or `claude --permission-mode plan`). Ask Claude to read docs/STATE.md, propose the slice, and stop for approval.
2. Approve, then let it work one milestone at a time. Use `claude-harness status` between slices.
3. When context fills, run `/compact` with a focus, for example `/compact keep M03 acceptance and failing checks`. Use `/clear` between unrelated milestones. STATE.md and the evidence records carry continuity, not the transcript.
4. Send wide searches and reviews to subagents so their reading stays out of the main context.
5. Resume a session with `claude --continue`, or pick an older one with `claude --resume`. `/rewind` restores code and conversation to an earlier checkpoint.

For an unattended slice on your subscription, prefer the runner. It confines edits to the files you list and applies them only after gates pass:

```sh
claude-harness run --mode direct --milestone M02 --file src/app.py
```

For ad hoc headless work, run Claude Code directly with narrow tools:

```sh
claude -p "Use the milestone-execution skill on M02. Stop when verified or blocked." \
  --allowedTools "Read Edit Bash(claude-harness verify:*)" --permission-mode dontAsk
```

Run one writer per checkout. For parallel milestones, give each session its own git worktree (see [parallel work](../agents/PARALLEL-WORK.md)).

## Pausing API runs

Use one milestone per runner invocation. With the api engine you can pause at the next tool batch with the following billable command.

```sh
claude-harness run --mode direct --milestone M01 --file app.py --pause
```

Expect a paused result if tools are called. Interrupt with Ctrl-C. Only completed tool batches are checkpointed. Review checkpoints before [resuming](recovery.md). Turn limits apply per invocation. Enforce total spend separately, for example with a Console workspace spend limit.
