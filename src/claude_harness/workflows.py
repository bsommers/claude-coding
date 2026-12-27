from pathlib import Path

PROMPTS = Path(__file__).parent / "prompts"
EFFORTS = ["low", "medium", "high", "xhigh", "max"]

# Effort is the first lever: keep one capable model and vary depth per task.
# Routine edits run well at medium; design, security and review repay more.
DEFAULT_EFFORT = {
    "documentation": "low",
    "boilerplate": "low",
    "planning": "medium",
    "execution": "high",
    "verification": "medium",
    "evaluation": "medium",
    "architecture": "xhigh",
    "architecture-review": "xhigh",
    "security-review": "xhigh",
    "review": "high",
}


def prompt(name):
    if name not in [p.stem for p in PROMPTS.glob("*.md")]:
        raise ValueError("unknown workflow")
    return (PROMPTS / (name + ".md")).read_text()


def effort(task, options):
    value = options.get("effort", {}).get(task, DEFAULT_EFFORT.get(task, "high"))
    if value not in options.get("supported_efforts", EFFORTS):
        raise ValueError(
            "unsupported effort, configure runner.effort and supported_efforts"
        )
    return value


def model(task, options):
    """Per-workflow override, else the runner default."""
    value = options.get("models", {}).get(task, options.get("model", "claude-opus-5-5"))
    if not isinstance(value, str) or not value.startswith("claude-"):
        raise ValueError("runner model must be a Claude model id")
    return value
