"""Claude Messages API transport and tool definitions for the runner.

The core harness has no runtime dependencies. The runner imports the official
Anthropic SDK lazily, so install it with ``pip install 'claude-harness[runner]'``.
Credentials come from the SDK's normal chain: ``ant auth login``,
ANTHROPIC_API_KEY or ANTHROPIC_AUTH_TOKEN. They never live in the repository.
"""


def request(payload):
    try:
        import anthropic  # type: ignore[import-not-found]
    except ImportError:
        raise ValueError(
            "install the runner extra: pip install 'claude-harness[runner]'"
        ) from None
    client = anthropic.Anthropic(max_retries=3)
    try:
        if payload.get("betas"):
            reply = client.beta.messages.create(**payload)
        else:
            reply = client.messages.create(**payload)
    except anthropic.AuthenticationError:
        raise ValueError(
            "authentication failed: run `ant auth login` or set ANTHROPIC_API_KEY"
        ) from None
    except anthropic.NotFoundError:
        raise ValueError("model not found: check runner.model") from None
    except anthropic.RateLimitError:
        raise ValueError("rate limited after retries: wait and resume") from None
    except anthropic.BadRequestError as e:
        raise ValueError(f"request rejected: {e.message}") from None
    except anthropic.APIStatusError as e:
        raise ValueError(f"API {e.status_code}: retry later") from None
    except anthropic.APIConnectionError:
        raise ValueError("Claude API unreachable after retries") from None
    return reply.model_dump(mode="json", by_alias=True, exclude_none=True)


def tool(name, description, fields):
    return dict(
        name=name,
        description=description,
        strict=True,
        input_schema=dict(
            type="object",
            properties={k: {"type": "string"} for k in fields},
            required=fields,
            additionalProperties=False,
        ),
    )


TOOLS = [
    tool(
        "replace_file",
        "Stage a complete UTF-8 replacement for one file. Only paths listed in "
        "<authorized_files> are accepted; anything else ends the run. Send the "
        "whole file, never a fragment or diff. Call it once per file; several "
        "calls in one turn are fine.",
        ["path", "content"],
    ),
    tool(
        "verify",
        "Run the project's approved checks against the staged files in an "
        "isolated read-only copy. Returns pass/fail per check with exit codes, "
        "not raw logs. Call it after staging edits and before your final report.",
        [],
    ),
]
