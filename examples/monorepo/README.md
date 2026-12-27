# monorepo

From the distribution root, use a fresh demo directory.

```sh
cp -R examples/monorepo demo
claude-harness install demo --apply
claude-harness verify --project demo
```

Expect structure to pass. Check service instructions with claude-harness validate-instructions --project demo --folder service/api.
