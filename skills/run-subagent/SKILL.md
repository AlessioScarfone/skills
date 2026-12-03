---
name: run-subagent
description: Run a subagent for handling specific tasks
argument-hint: "[model] [agent:<type>] <task>"
disable-model-invocation: true
metadata: 
  author: Alessio Scarfone
---

# Subagent

Run a subagent to implement a specific task.

## Inputs

- `model`: the model/type of subagent to run. If not specified, use: `Sonnet 5.5`.
- `agent` (optional): the custom agent type to run (e.g. `test-engineer`), passed as `agent:<type>`. If not specified, ignore it and use the default subagent.
- `task`: the task the subagent must implement.

## Instructions

1. Parse the arguments: the first argument is `model`, an optional `agent:<type>` argument (e.g. `agent:test-engineer`) defines `agent`, the remaining text is `task`. If `model` is not provided, use `Sonnet 5.5`. Explicitly report to the user the `model` used for the subagent. If `agent` is provided, also explicitly report to the user the `agent` used; if absent, do not mention it.
2. Launch a subagent using `model`, and of the custom agent type defined by `agent` if provided.
3. Pass the `task` to the subagent with all the context needed to implement it (relevant files, constraints, expected outcome).
4. Instruct the subagent to implement the task completely, not just plan it.
5. When the subagent finishes, review its result and report to the user a short summary of the changes made and any open issues.

