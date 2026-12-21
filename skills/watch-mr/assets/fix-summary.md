# Fix Summary Template

Print after each subagent finishes.

```markdown
### #<id> — <one-line summary>
- **Comment**: <url> (<author>)
- **Changed files**: `<path>`, `<path>`
- **Explanation**: <1–3 sentences>
- **Gates**: <PASS | FAIL: command — first failing line>
- **Suggested commit**: `<message>`
- **Draft reply** (not posted; `<sha>` replaced once committed):
  > <text ending with the commit hash>
- **Status**: <uncommitted (manual) | committed <sha> (auto) | not committed: <reason>>
```

In `manual`, end the summary with: `Tell me what to do per id (e.g. "#1: commit, push, reply" or "commit #1 and #3 together").`
