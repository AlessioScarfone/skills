# Agent Skills

Skills for AI-assisted - [Agent Skills Documentation](https://agentskills.io)

## Installation

Install skills from this repo with [npx skills](https://github.com/vercel-labs/skills):

```bash
# List the skills available in this repo
npx skills add AlessioScarfone/skills --list

# Install all skills
npx skills add AlessioScarfone/skills

# Install a single skill (e.g. code-review)
npx skills add AlessioScarfone/skills --skill code-review
```


## Available Skills

| Skill | Description | Status |
|-------|-------------|--------|
| `code-review` | Reviews local changes or diffs for bugs, security vulnerabilities, and code quality issues, reporting only verified, high-impact findings with confidence scoring. | ✅ stable |
| `create-agents-md` | Generate an AGENTS.md file for a repository | ✅ stable |
| `fix-ai-writing` | Detects and fixes common signs of AI-generated writing (inflated significance, AI vocabulary, negative parallelisms, chatbot leftovers, placeholders, citation artifacts, formatting tics) based on Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing). Produces a findings report and an optional rewrite. <br/><br/> ⚠️ **English text only.** | 🧪 experimental |
| `skill-creator` | Authors and structures professional-grade agent skills following the agentskills.io spec. Use when creating new skill directories, drafting procedural instructions, or optimizing metadata for discoverability. Don't use for general documentation, non-agentic library code, or README files. | ✅ stable |
| `skill-validator` | Validates an existing agent skill against the agentskills.io specification. Audits SKILL.md structure, metadata, file hierarchy, instruction tone, and checklist compliance, producing a pass/fail report with remediation steps. | ✅ stable |
| `show-me` | Helps the user understand the current topic visually with concise diagrams, code-shape sketches, and focused HTML artifacts. | ✅ stable |
| `quick-spec` | Creates a standalone, one-shot feature spec (`<spec-name>.spec.yaml`) through codebase analysis and a round-based interview, embedding the gathered context in the spec itself. | ✅ stable |
| `quick-plan` | Generates a self-contained, requirement-tagged implementation plan (`<name>.plan.md`) from a `quick-spec` spec or, without a spec, with the requirements defined inline in the plan itself, ready to hand to a coding agent. | ✅ stable |
| `pr-description`| Generate pull/merge request titles and descriptions from diffs and context. Use when creating a PR, writing PR description, drafting merge request, or summarizing changes for review. | ✅ stable |
| `run-subagent` | Runs a subagent on a specific task with a chosen model (default `GPT-6 Luna`) and optional custom agent type (`agent:<type>`), then reviews its result and reports a summary of changes and open issues. | ✅ stable |
| `create-ux-prototype` | Facilitate UX design sessions with structured brainstorming, design decision workshops, UX specification writing, and standalone HTML/CSS prototyping | 🧪 experimental |
| `git-commit-authors-rewrite` | Audits which author and committer identities appear in a git repository's commits and rewrites them to a chosen identity across all branches, with a mirror backup, repo-local git config and a confirmed force-push. <br/><br/> ⚠️ **Danger:** rewrites git history (all commit hashes change) and needs a force-push; without an old email it also rewrites other people's commits. **Use only on repos you own and pass the old email to change only your own commits.** | 🧪 experimental |

Status levels (criteria in [AGENTS.md](AGENTS.md#skill-status)):

| Status | Meaning |
|--------|---------|
| 📝 `draft` | Incomplete, work in progress. Do not install. |
| 🧪 `experimental` | Complete but barely used; behavior and interface may change without notice. |
| 🚧 `beta` | Used on real tasks and works; edge cases and minor breaking changes still possible. |
| ✅ `stable` | Reliable and widely used; interface and output are frozen, breaking changes are announced. |
| ⚠️ `deprecated` | No longer maintained; see the description for the replacement or removal date. |

## Other skills
- [ponytail](https://github.com/dietrichgebert/ponytail)
- [diagram-design](https://github.com/cathrynlavery/diagram-design)
- [mattpocock skills](https://github.com/mattpocock/skills)
- [skills-best-practices](https://github.com/mgechev/skills-best-practices) -> "skill-creator"
