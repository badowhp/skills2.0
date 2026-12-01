# Skill-authoring routing prompts

Use these with the skill descriptions listed in the README. The base agent handles requests outside that catalog.

| Prompt | Expected owner |
|--------|----------------|
| Create a skill that checks commit messages against our changelog format. | skill-authoring |
| Our new skill over-triggers on ticket reviews; tighten its description. | skill-authoring |
| Write the SKILL.md and near-miss list for a release-checklist skill. | skill-authoring |
| Review this Git diff and tell me what is wrong. | base agent |
| Is this marketplace skill safe to install, and what does it do? | base agent |
| Turn this Jira ticket into acceptance criteria. | ticket-quality |

The [probe results](../../../BENCHMARKS.md) record the catalog and date for each run.
