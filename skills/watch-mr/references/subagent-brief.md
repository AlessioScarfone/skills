# Subagent Brief

Fill the `<...>` fields and pass the whole brief as the subagent prompt. Include everything; the subagent has no other context.

```markdown
You are fixing one review comment on <platform> PR/MR <url> ("<title>"), branch `<headBranch>`, in the repository at <repo-root>. Other fixes may already sit uncommitted in the working tree: keep them and build on top.

## Comment(s)
- <author> (<url>), <path>:<line>:
  > <body>
<repeat for merged comments of the same task>

## Do
1. Read the code the comment points to and enough of its callers and tests to understand it.
2. Implement the change the comment asks for, completely. Do not plan only.
3. Add or extend tests when the changed code is testable.
4. Find the project gates (format, lint, typecheck, test) in AGENTS.md, CLAUDE.md, CONTRIBUTING.md or package.json/Makefile scripts, and run them. Run the narrowest scope that covers your change when the full suite is slow.
5. If the comment is wrong or cannot be applied safely, change nothing and explain why.

## Never
- Commit, push, stash, reset, check out or rebase.
- Post anything to GitHub/GitLab.
- Touch files unrelated to this comment.

## Report (exactly these fields)
- **Changed files**: list of paths (empty if none)
- **Comment**: <url>
- **Explanation**: 1–3 sentences on what changed and why
- **Suggested commit message**: one Conventional Commits line (`fix: …`, `test: …`, `refactor: …`)
- **Gates**: each command run and PASS/FAIL (with the first failing lines)
- **Draft reply**: 1–2 sentences on what was fixed and how, ending with the literal placeholder `<sha>` (the main agent fills in the commit hash); or the reason for not applying it. No filler such as "Good catch" or thanks.
```
