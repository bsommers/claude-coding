# Legacy adoption

Work in a backed-up branch. Capture existing test results before installing anything.

```sh
claude-harness retrofit legacy --discover
claude-harness retrofit legacy --plan
claude-harness retrofit legacy --apply
cd legacy
claude-harness baseline
```

Inspect docs/RETROFIT.md. Confirm inferred interfaces with maintainers. Document the observed build, dependencies and failures. Replace @pending in .harness/config.toml with a characterization test command. Capture normal, empty and error inputs. Re-run baseline after mapping the check, before changing code. Existing failures remain in .harness/baseline. Compare results with `claude-harness verify --milestone M03`. Resolve unknown requirements before modernizing one boundary at a time. See [rollback](../../INSTALL.md).
