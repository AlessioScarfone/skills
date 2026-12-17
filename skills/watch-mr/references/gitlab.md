# GitLab Reference

## Access Order

1. `glab` CLI, if `glab auth status --hostname <host>` succeeds.
2. REST API (`https://<host>/api/v4`) with `GITLAB_TOKEN` (sent as `PRIVATE-TOKEN`).
3. REST API unauthenticated: gitlab.com returns `401` for MR notes and discussions even on public projects, so expect this to fail there. It may work on self-hosted instances with public access.

`glab` also reads `GITLAB_TOKEN`. An expired env token makes both the CLI and the API fail with `401`.

## Comment Source

| Source | Endpoint | Notes |
|--------|----------|-------|
| Discussions | `projects/<url-encoded-path>/merge_requests/<iid>/discussions` | Each holds `notes[]` |
| MR metadata | `projects/<path>/merge_requests/<iid>` | `state` (`opened`/`merged`/`closed`), `source_branch`, `sha` |

- System notes (`system: true`, e.g. "added 1 commit") are skipped.
- A note is unresolved when `resolvable: true` and `resolved: false`.
- Notes with `position` are inline (diff) notes: `position.new_path`, `position.new_line`.
- Bots: `author.bot == true` or a username containing `bot`.

## Startup Errors

| Error | Fix to suggest |
|-------|----------------|
| `HTTP 401` | Token missing, invalid or expired: run `glab auth login --hostname <host>` or refresh `GITLAB_TOKEN` |
| `HTTP 403` | Token lacks `read_api` / `api` scope |
| `HTTP 404` | No access to the project, or wrong URL |

## Posting Replies (only after explicit approval)

```bash
# Reply in a discussion (discussion id = part after discussion: in threadId)
glab api --hostname <host> -X POST projects/<url-encoded-path>/merge_requests/<iid>/discussions/<discussion-id>/notes -f body='<text>'

# General MR comment
glab mr note <iid> --repo <path> -m '<text>'
```

Without `glab`, POST the same paths to the REST API with `PRIVATE-TOKEN: <token>`.
