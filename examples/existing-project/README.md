# existing-project

From the distribution root, use a fresh demo directory.

```sh
cp -R examples/existing-project demo
claude-harness install demo --apply
claude-harness verify --project demo
```

Expect structure to pass. AGENTS.md is unchanged, and the new CLAUDE.md imports it with `@AGENTS.md`, so Claude Code and other agents share one set of rules. Check with `claude-harness validate-instructions --project demo`.
