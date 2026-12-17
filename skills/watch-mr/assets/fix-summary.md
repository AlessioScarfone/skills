# Fix Summary Template

Print after each subagent finishes.

```markdown
### Fix <k>/<total> — <one-line summary>
- **Comment**: <url> (<author>)
- **Changed files**: `<path>`, `<path>`
- **Explanation**: <1–3 sentences>
- **Gates**: <PASS | FAIL: command — first failing line>
- **Suggested commit**: `<message>`
- **Draft reply** (not posted):
  > <text>
- **Status**: <uncommitted (manual) | committed <sha> (auto) | not committed: <reason>>
```

In `manual`, end the summary with: `Tell me how to commit (e.g. "one commit", "commit 1+3, then 2").`
