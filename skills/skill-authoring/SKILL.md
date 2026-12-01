---
name: skill-authoring
description: Create, revise, or review a local SKILL.md and check when it should trigger. Use for local skill authoring and routing problems. Excludes marketplace audits.
---
# Skill authoring

1. Read the project rules and the available skill descriptions. Open the closest match. Use an observed failure or try a representative request. Keep the existing skill if it already handles the task.
2. Put the smallest reusable change in `skills/<name>/SKILL.md`. Match the frontmatter name to the folder. Give the description a one-line job and trigger. In the body, explain what to do, what needs approval, and how to check the result.
3. For a routing change, try a request that should select the skill and a similar one that should go elsewhere. Name an available owner or the base agent. See [this skill’s fixtures](references/triggers.md) for examples.
4. For a workflow change, repeat the original request in a fresh session with the revised skill. Record the date, model, prompt, expected behavior and what happened in [the probe file](../../../BENCHMARKS.md). Mark unrun cases as pending. Report any remaining gap.

In the skills2.0 checkout, update the README and `llms.txt` when adding or renaming a skill. `python3 -B manage.py apply --dry-run` validates frontmatter and inspects client destinations, including paths outside the checkout. Get approval for those reads. With test approval, run `python3 -B -m unittest test_manage.RepoDocsTest` to check the README and `llms.txt` links.
