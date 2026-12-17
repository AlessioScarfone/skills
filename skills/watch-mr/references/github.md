# GitHub Reference

## Access Order

1. `gh` CLI, if `gh auth status --hostname <host>` succeeds.
2. REST API with `GH_TOKEN` or `GITHUB_TOKEN`.
3. REST API unauthenticated: public repos only, 60 requests/hour, no review thread resolution (GraphQL needs a token).

`scripts/fetch-comments.mjs` picks the first that works and reports it in `access`. GitHub Enterprise hosts use `https://<host>/api/v3` and `https://<host>/api/graphql`.

## Comment Sources

Review comments do not all show up in `gh pr view`. The script reads all of these:

| Source | Endpoint | Notes |
|--------|----------|-------|
| Issue comments | `repos/<owner>/<repo>/issues/<n>/comments` | General PR conversation |
| Reviews | `repos/<owner>/<repo>/pulls/<n>/reviews` | Body often empty; empty bodies are skipped |
| Inline comments | `repos/<owner>/<repo>/pulls/<n>/comments` | Usually hold the real requests |
| Thread resolution | GraphQL `pullRequest.reviewThreads { isResolved }` | Needs `gh` or a token |

Bots have `user.type == "Bot"` or a login ending in `[bot]`.

## Startup Errors

| Error | Fix to suggest |
|-------|----------------|
| `HTTP 401` | Token invalid or expired: run `gh auth login` or refresh `GH_TOKEN`/`GITHUB_TOKEN` |
| `HTTP 403` | Rate limit (unauthenticated) or missing scope: authenticate `gh` or set a token with `repo` scope |
| `HTTP 404` | Private repo without access, or wrong URL |

## Posting Replies (only after explicit approval)

```bash
# Reply in an inline review thread (comment id = numeric part of review_comment:<id>)
gh api repos/<owner>/<repo>/pulls/<n>/comments/<id>/replies -f body='<text>'

# General PR comment (for issue comments and review bodies)
gh pr comment <n> --repo <owner>/<repo> --body '<text>'
```

Without `gh`, POST the same paths to the REST API with `Authorization: Bearer <token>`.
