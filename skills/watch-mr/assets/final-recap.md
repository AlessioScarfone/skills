# Final Recap Template

```markdown
## watch-mr recap — <url>
Stopped: <time> (<end time reached | merged | closed | user stop | fetch failures>). Polls run: <n>. Mode at end: <mode> (<switched from auto: reason>).

### Handled
| # | Comment | Class | Result | Commit |
|---|---------|-------|--------|--------|
| 1 | <url> (<author>) | actionable | fixed | <sha or uncommitted> |
| 2 | <url> (<author>) | non-actionable | reply drafted | — |

### Pushes
- <sha range pushed | none>

### Pending
- <uncommitted files and the fixes they belong to>
- <tasks not done and why>

### Draft replies (not posted)
1. <url>
   > <text>
```

Then ask, for each draft reply in turn: `Post this reply to <url>?` Post only that one after an explicit yes.
