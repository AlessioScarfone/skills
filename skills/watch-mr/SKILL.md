---
name: watch-mr
description: Watches a GitHub pull request or GitLab merge request for new review comments over a set duration, polling at a set interval. Triages each comment as actionable or not and delegates each actionable fix to a sequential subagent, which implements it, runs the project gates and drafts a reply. In manual mode, reports every fix and waits for commit instructions. In auto mode, commits each fix separately and pushes. Never posts replies without explicit approval. Use when asked to watch, monitor or poll a PR/MR for review comments and fix them as they arrive. Do not use for one-off code reviews, writing PR descriptions, fixing CI failures without comments, or merging.
argument-hint: "<pr-url> [duration=30m] [interval=5m] [mode=manual|auto] [model=sonnet]"
disable-model-invocation: true
metadata:
  author: Alessio Scarfone
---

# Watch MR

Poll a PR/MR for new comments, fix each actionable one through a subagent, and gate commits and replies. The main agent owns polling, triage, commits and approvals. Subagents only implement and report.

## Hard Rules

- NEVER post a reply, comment or review to GitHub/GitLab without explicit approval of that exact text and URL, in any mode.
- NEVER force-push, pull, rebase, check out another branch or install a CLI.
- NEVER run the poll with `&`. Always use a tracked background Bash task (`run_in_background: true`), so it can be stopped by id.
- Run subagents one at a time. Wait for each to finish before launching the next.

## Reply Guidelines

Apply to every draft reply, from the main agent and from subagents:

- Keep it short: 2–3 sentences.
- State what was fixed and how, nothing else.
- For a fix, end with the commit hash (short sha, e.g. `Fixed in abc1234`). Drafts carry the placeholder `<sha>` until the commit exists; replace it with the real hash before showing the text for approval. Never post a reply with an unresolved `<sha>`.
- For non-actionable and disputed comments, state only the answer or the reason; no hash.
- No filler: no praise, thanks or openers such as "Good catch", "Great point", "You're right".

## Step 1: Parse Inputs

Accept positional arguments or free text (e.g. "watch this for 2 hours every 10 min in auto with opus"). Extract:

| Input | Rule | Default |
|-------|------|---------|
| `url` | http(s) URL containing `/pull/<n>` (GitHub) or `/-/merge_requests/<n>` (GitLab) | required |
| `duration` | `<n><unit>`, unit `m`/`min`/`h`/`d` (also `minuti`, `ore`, `giorni`) | `30m` |
| `interval` | same format | `5m` |
| `mode` | `manual` or `auto` | `manual` |
| `model` | any string | `Sonnet 5.5` |

1. If `url` is missing or invalid, stop and tell the user what is missing.
2. If two durations appear without labels, treat the first as `duration` and the second as `interval`.
3. Replace an invalid `duration` or `interval` with its default and warn. If `interval` > `duration`, set `interval` = `duration` and warn.
4. Replace an unknown `mode` with `manual` and warn.
5. Accept any `model`. Map known names to the harness's model values (e.g. `Sonnet 5.5` → `sonnet`, `Opus` → `opus`). If the harness rejects the value at the first launch, fall back to the default and warn.

## Step 2: Resolve Access and Preconditions

1. Read `references/github.md` or `references/gitlab.md`, depending on the URL.
2. Check `node --version` (needs ≥ 18). If Node is missing, stop and report.
3. Create a state file path in the scratchpad (e.g. `<scratchpad>/watch-mr-<n>.json`). Run the first fetch now (Step 4); it also resolves access: the `gh`/`glab` CLI when authenticated, else the REST API with the env token, else unauthenticated. If it prints `FAIL`, stop and report the error with the fix from the reference file.
4. Compare `pr.headBranch` from the fetch output with `git branch --show-current`. If they differ, stop and report. Do not check out.
5. If `pr.state` is `merged` or `closed`, stop and report.
6. Run `git status --porcelain`. If the tree is dirty: in `manual`, warn; in `auto`, warn and switch to `manual`.

## Step 3: Report the Run Configuration

Print before doing any fix:

```markdown
**watch-mr started**
- PR/MR: <url> — <title> (branch `<headBranch>`)
- Duration: <duration> (input|default) — ends at <HH:MM local>
- Interval: <interval> (input|default)
- Mode: <mode> (input|default|fallback: <reason>)
- Subagent model: <model> (input|default)
- Access: <access from fetch output>
```

## Step 4: Fetch Comments

Run:

```bash
node <skill-dir>/scripts/fetch-comments.mjs --url <url> --state <state-file>
```

- stdout: JSON `{ pr, access, new: [...] }`. Each comment has `id`, `kind`, `author`, `isBot`, `url`, `path`, `line`, `body`, `createdAt`, `threadId`, `unresolved`.
- First run (no state file): returns unresolved review threads plus comments created after the HEAD commit date. Later runs return only ids not seen before.
- Pass `--since <iso>` only if the user asks for a different starting point.

## Step 5: Triage

Classify every new comment, bot comments included (e.g. review bots), and print the classification:

- **Actionable**: requests a code, test or doc change in this MR.
- **Non-actionable**: questions, discussion, praise, approvals, CI or status summaries, already-addressed points. Draft a reply where one is useful; change no code.
- **Disputed**: requests a change, but after reading the code it points to, the main agent judges it not pertinent or disagrees (wrong premise, out of this MR's scope, would introduce a bug, contradicts project conventions). Launch no subagent, in any mode. Record the reason and draft a reply explaining it. Leave the decision to the user; if the user asks to apply it anyway, treat it as actionable.

Group comments of the same `threadId`, and merge comments that ask for the same change into one task. Give each task the next session id `#1`, `#2`, `#3`, … in order of arrival. Ids run across all polls of the session, are never reused or renumbered, and cover every class. Print one line per task: `#<id> [actionable|non-actionable|disputed] <author> <url> — <one-line summary>`.

## Step 6: Delegate Fixes (Sequential)

For each actionable task, in order:

1. Announce: `→ Subagent for #<id> (<model>): <url> — <summary>`.
2. Read `references/subagent-brief.md` and fill it with the comment(s), file path, line, PR context and mode. Launch one subagent with `model`. Wait for it to finish.
3. Review its report: check that the changed files exist in `git status` and that the gate results are stated. If the subagent failed or changed nothing, record the task as pending with the reason.
4. Apply the mode (Step 7) before launching the next subagent.

## Step 7: Apply the Mode

### `manual`

1. Print the fix summary using `assets/fix-summary.md`.
2. Leave the changes uncommitted. Later subagents work on top of them.
3. Act only on explicit per-id instructions, e.g. "#1: commit, push, reply", "commit #1 and #3 together" or "#2: reply only". Run just the steps requested, in this order: commit, push, reply.
   - **commit**: use the suggested message unless the user gives another. Stage only the files of the named tasks.
   - **push**: run `git push` once. It also publishes earlier local commits of other tasks; list them before pushing. If rejected, report it and do not retry.
   - **reply**: replace `<sha>` in the draft with the real hash of that task's commit, show the exact text and URL, and post only after the user approves that text. A fix not yet committed cannot be replied to with a hash: say so.
   - An id that is unknown, non-actionable (for commit/push) or already done: report it and change nothing.
4. Never commit, push or post without such an instruction.

### `auto`

1. If the gates passed: stage only the files this subagent changed and commit with its suggested message. One commit per fix.
2. If the gates failed: do not commit. Report the failure, switch to `manual` for the rest of the session and tell the user.
3. After the last fix of the batch, run `git push` once. If the push is rejected, report it, switch to `manual` and do not retry.
4. Replies stay gated: the user can approve one by id (e.g. "reply to #1"), following the `reply` rule above.

## Step 8: Poll

1. Start the next wait as a tracked background Bash task:

   ```bash
   sleep <interval-seconds>; node <skill-dir>/scripts/fetch-comments.mjs --url <url> --state <state-file>
   ```

2. Continue processing subagents while it waits. When the task completion notification arrives, read its output and go back to Step 5 with the new comments.
3. Before starting another wait, check the end time. If fewer seconds remain than the interval, sleep only the remaining time for the last check. Never start a wait past the end time.
4. If `pr.state` becomes `merged` or `closed`, stop polling.

## Step 9: Stop and Recap

Stop when the end time passes, the PR/MR is merged or closed, or the user says "stop".

1. On "stop": `TaskStop` the pending poll task by its id. Then confirm that no `fetch-comments.mjs` task of this session is still running.
2. Finish the subagent in progress, if any, and apply its mode step.
3. Print the recap using `assets/final-recap.md`.
4. Offer to post the draft replies not yet posted, **one at a time** and identified by `#<id>`: fill in each `<sha>` with the commit hash of that fix, show the exact text and the destination URL, and post only after the user approves that reply. Use the reply command from the platform reference file.

## Error Handling

- **URL missing or not a PR/MR URL**: stop, show the expected formats, launch nothing.
- **Fetch `FAIL` at startup** (no CLI auth, invalid or expired token, 401/403/404): stop and report the error plus the fix from the platform reference file. Never install a CLI.
- **Fetch `FAIL` mid-session**: report it and retry at the next interval. After two consecutive failures, stop and print the recap.
- **`WARN: review thread resolution unavailable`**: continue. Tell the user that inline comments are selected by date only.
- **Node missing or < 18**: stop and report.
- **Branch mismatch**: stop and report both branch names.
- **PR/MR merged or closed**: stop polling and print the recap.
- **Model rejected by the harness**: relaunch with the default model, warn, and use the default for the rest of the session.
- **Subagent error or no changes**: mark the task pending with the reason and continue with the next task.
- **Gates fail in `auto`**: no commit; switch to `manual`.
- **Push rejected in `auto`**: no retry, no pull or rebase; switch to `manual`.
- **Commit hook fails**: report the hook output, leave the changes staged, switch to `manual`.
