"""Run a milestone through headless Claude Code, billed to your subscription.

The agent works inside the disposable filtered copy. The host, not the agent,
decides what counts: after the session it diffs the copy against the original
files and rejects any change outside the authorized list before anything is
verified or applied.
"""

import json
import os
import shutil
import signal
import subprocess

# Removing these keeps Claude Code on the signed-in subscription instead of
# silently switching to pay-as-you-go API billing.
API_CREDENTIALS = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")


def command(task, system, opts, mode, effort, model):
    tools = ["Read", "Grep", "Glob", "Edit", "Write"]
    allowed = list(tools)
    if mode != "propose":
        tools.append("Bash")
        allowed.append("Bash(claude-harness verify:*)")
    return [
        opts.get("claude_command", "claude"),
        "-p",
        task,
        "--output-format",
        "json",
        "--append-system-prompt",
        system,
        "--model",
        model,
        "--effort",
        effort,
        "--tools",
        ",".join(tools),
        "--allowedTools",
        " ".join(allowed),
        # Anything not pre-approved is denied rather than prompted.
        "--permission-mode",
        "dontAsk",
        "--no-session-persistence",
    ]


def claude_code(work, task, system, opts, mode, effort, model):
    binary = opts.get("claude_command", "claude")
    if not shutil.which(binary):
        raise ValueError(
            "Claude Code not found: install it and run `claude` once to sign in"
        )
    env = {k: v for k, v in os.environ.items() if k not in API_CREDENTIALS}
    p = subprocess.Popen(
        command(task, system, opts, mode, effort, model),
        cwd=work,
        env=env,
        start_new_session=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        out, err = p.communicate(timeout=opts.get("timeout_seconds", 1800))
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.communicate()
        raise ValueError("Claude Code session timed out") from None
    try:
        result = json.loads(out)
    except json.JSONDecodeError:
        raise ValueError(
            f"Claude Code failed (exit {p.returncode}): {err.strip()[:300]}"
        ) from None
    if result.get("is_error") or p.returncode:
        raise ValueError(f"Claude Code error: {str(result.get('result', ''))[:300]}")
    usage = result.get("usage", {})
    return dict(
        report=result.get("result", ""),
        tokens=dict(
            input=usage.get("input_tokens", 0),
            output=usage.get("output_tokens", 0),
            cache_read=usage.get("cache_read_input_tokens", 0),
            cache_write=usage.get("cache_creation_input_tokens", 0),
        ),
    )
