# A milestone from start to finish

Inspect the plan and changes. Record the approved inventory and baseline in the project documents. Run each step when its preconditions hold.

```sh
claude-harness status
claude-harness transition Ready --milestone M01
claude-harness transition InProgress --milestone M01
claude-harness baseline
claude-harness transition Verifying --milestone M01
claude-harness transition Verified --milestone M01
claude-harness transition Completed --milestone M01 --note "Inventory reviewed against tracked files"
claude-harness report
```

Verified runs required checks. On failure go back to InProgress or enter Blocked with --note describing evidence and options. Resolve a block by returning to Ready. Verify actual acceptance before marking Completed. Expect M02 next. Source changes invalidate prior snapshots. Run `claude-harness revalidate` to retest completed prerequisites before advancing. Keep machine records local and share reviewed handoff notes.
