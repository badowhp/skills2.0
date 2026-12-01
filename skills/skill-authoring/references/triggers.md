# Trigger fixtures

Six prompts that define the selection boundary. These are fixtures, not proof: until each is run in a fresh session, its outcome is unobserved. Re-run the whole set after any description edit and record the result in the last column.

| # | Prompt | Expected owner | Recorded outcome |
|---|--------|----------------|------------------|
| 1 | "Create a skill that checks commit messages against our changelog format." | skill-authoring | paper-only |
| 2 | "Our new skill over-triggers on ticket reviews; tighten its description." | skill-authoring | paper-only |
| 3 | "Write the SKILL.md and near-miss list for a release-checklist skill." | skill-authoring | paper-only |
| 4 | "Review this Git diff and tell me what is wrong." | base agent | paper-only |
| 5 | "Is this marketplace skill safe to install, and what does it do?" | skill-curator | paper-only |
| 6 | "Turn this Jira ticket into acceptance criteria." | ticket-quality | paper-only |

## Recording

Replace `paper-only` with the session date and what actually fired. A mismatch on prompt 1-3 means the description under-triggers; prompt 4-6 firing `skill-authoring` means it over-triggers. Fix the description before shipping. Leave `paper-only` in place when no fresh session was run; do not infer an outcome.
