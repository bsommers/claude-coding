# First verified project

[Install the CLI](INSTALL.md), then use an unused directory.

```sh
claude-harness init demo
cd demo
claude-harness doctor
claude-harness validate
claude-harness status
claude-harness verify
```

Expect M01 followed by M02 and a passing structure result with a local evidence path. Missing Git or Bubblewrap does not prevent structure validation. Read docs/SPEC.md and replace the initial goals with your own measurable requirements. Open the project in Claude Code with `claude` and ask it to "map this repository" or run `/project-discovery`. Follow the [daily workflow](docs/humans/daily-workflow.md). If demo already has files use [adoption](docs/humans/existing-project.md). See [maintenance](INSTALL.md) for rollback.
