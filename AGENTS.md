# AGENTS.md

## Project Overview

Collection of agent skills following the [agentskills.io](https://agentskills.io) spec. No build, package manager, or CI.

```
skills/<skill-name>/
  SKILL.md        # required: YAML frontmatter + procedure
  assets/         # output templates loaded on demand
  references/     # extra context loaded on demand (one level deep)
  scripts/        # small deterministic CLI helpers
```

Only create the subdirectories a skill actually uses.

## Skill Authoring Rules

- Frontmatter `name`: 1–64 chars, `^[a-z0-9]+(-[a-z0-9]+)*$`, equal to the directory name.
- Frontmatter `description`: ≤1024 chars, third person, no `I/we/you/your`. State what it does + "Use when …" + "Don't use for …" (see `skills/skill-creator/SKILL.md`).
- Optional frontmatter keys in use: `argument-hint` (`skills/code-review/SKILL.md`), `disable-model-invocation` (`skills/create-ux-prototype/SKILL.md`), `metadata.credits` (`skills/pr-description/SKILL.md`).
- `SKILL.md` must stay under 500 lines; move large templates or rule sets into `assets/` or `references/`.
- Write steps in imperative mood ("Read…", "Run…"); include a `## Error Handling` section.
- Reference bundled files with relative forward-slash paths and tell the agent when to load them, e.g. "Read `references/content-guidelines.md` before writing…" (`skills/pr-description/SKILL.md`).
- Canonical structure: `skills/skill-creator/assets/skill-template.md`; checklist: `skills/skill-creator/references/checklist.md`.

## Code Style

- Markdown: ATX headings, fenced code blocks with language tags, no long prose.
- Python scripts: stdlib only, `argparse` CLI, print `SUCCESS`/`FAIL`/`WARN` lines, non-zero exit on failure (see `skills/skill-validator/scripts/validate-skill.py`).
- JavaScript scripts: Node ≥ 18 built-ins only (no dependencies), `.mjs`, `node:util` `parseArgs` CLI, same `SUCCESS`/`FAIL`/`WARN` and exit-code rules; tests with `node:test` (see `skills/watch-mr/scripts/fetch-comments.mjs`).
- `skills/skill-creator/scripts/validate-metadata.py` and `skills/skill-validator/scripts/validate-metadata.py` are identical copies — change both together.

## Adding or Changing a Skill

1. Create or edit `skills/<skill-name>/`.
2. Run both validators above for that skill.
3. For a new skill, choose its category using the criteria in "Skill Category" below. If the choice is ambiguous or no category fits, ask the user before continuing.
4. For a new skill, set its status: `experimental`, or `draft` if incomplete (see "Skill Status").
5. Update the "Available Skills" table in `README.md` (name + category + short description + status). Insert a new row in the correct position: rows are grouped by category in the order of the "Skill Category" table (`code`, `planning`, `design`, `docs`, `agent`), then sorted alphabetically by skill name within each category. Do not append new rows at the end.

## Skill Category

Every skill has exactly one category in the `README.md` table, written as emoji + keyword (e.g. `💻 code`). Pick the category by what the skill produces or acts on, not by the tools it uses.

| Category | Scope | Examples |
|----------|-------|----------|
| 💻 `code` | Writing, reviewing, and shipping code: reviews, PRs, git history | `code-review`, `pr-description` |
| 📋 `planning` | Requirements, specs, and implementation plans | `quick-spec`, `quick-plan` |
| 🎨 `design` | UX/UI design and prototyping | `create-ux-prototype` |
| ✍️ `docs` | Writing, editing, and explaining for human readers | `fix-ai-writing`, `show-me` |
| 🤖 `agent` | Tooling for agents themselves: skills, agent context files, subagents | `skill-creator`, `run-subagent` |

- If a skill fits two categories, choose the one matching its main output.
- Do not add a generic `utils` or `misc` category. If no category fits, propose a new specific one and ask the user before adding it.

## Skill Status

Every skill has exactly one status in the `README.md` table, written as emoji + keyword (e.g. `🧪 experimental`). Change it only when the criteria below are met; never promote a skill to `stable` without the user's confirmation.

| Status | Criteria | Allowed changes |
|--------|----------|-----------------|
| 📝 `draft` | Incomplete: missing steps, references, or failing validators | Anything |
| 🧪 `experimental` | Complete, validators pass, used on few or no real tasks | Any change, including breaking ones |
| 🚧 `beta` | Used on several real tasks without major rework | Fixes and improvements; breaking changes only if noted in the commit body |
| ✅ `stable` | Used regularly over weeks with no substantive changes needed | Backward-compatible changes; breaking changes need a `BREAKING CHANGE:` commit footer |
| ⚠️ `deprecated` | Replaced or no longer maintained | Only the README note; state the replacement or removal date in the description |

- Promotion goes one level at a time (`experimental` → `beta` → `stable`). Demote a skill back when a rework changes its interface or output.
- Status changes use a `docs:` commit, e.g. `docs: promote code-review to stable`.

## Commit Guidelines

- Conventional Commits: `feat:`, `fix:`, `docs:` with a lowercase summary, e.g. `feat: add skill-validator for auditing agent skills against specification`.
- One skill per commit when possible.
