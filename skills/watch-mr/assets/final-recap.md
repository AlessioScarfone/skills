# Final Recap Template

```markdown
## watch-mr recap — <url>
Stopped: <time> (<end time reached | merged | closed | user stop | fetch failures>). Polls run: <n>. Mode at end: <mode> (<switched from auto: reason>).

### Handled
| # | Comment | Class | Result | Commit |
|---|---------|-------|--------|--------|
| 1 | <url> (<author>) | actionable | fixed | <sha or uncommitted> |
| 2 | <url> (<author>) | non-actionable | reply drafted | — |
| 3 | <url> (<author>) | disputed | not applied, see below | — |

### Disputed (your decision)
1. <url> (<author>): <requested change>
   - Why not applied: <reason>

### Pushes
- <sha range pushed | none>

### Pending
- <uncommitted files and the fixes they belong to>
- <tasks not done and why>

### Draft comment replies (not posted)
1. <url> (<class>)
   > <text; for disputed comments, why the change was not applied>
```

Then ask, for each draft reply in turn: `Post this reply to <url>?` Post only that one after an explicit yes.
