# Review and remediation

Open a fresh session, or ask Claude Code to use the independent-reviewer subagent, which starts with a clean context. The printed alternative is `claude-harness prompt review`. Compare behavior against the approved matrix. Store one finding in finding.json.

```json
{"id":"REV-001","severity":"high","location":"app.py:8","impact":"wrong total","evidence":"empty input gives one","remediation":"remove offset"}
```

Run `claude-harness review --add finding.json`. Expect open status. Reproduce, add a test, repair and have another engineer rerun it. Use `claude-harness review --resolve REV-001` only after confirmation. Inspect `claude-harness report` before release. Keep confidential findings out of public files.
