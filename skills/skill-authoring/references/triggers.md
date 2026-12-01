# Trigger fixtures

Six prompts that define the selection boundary. Re-run the whole set after any description edit and record the result in the last column.

| # | Prompt | Expected owner | Recorded outcome |
|---|--------|----------------|------------------|
| 1 | "Create a skill that checks commit messages against our changelog format." | skill-authoring | 2026-12-01 probe: skill-authoring |
| 2 | "Our new skill over-triggers on ticket reviews; tighten its description." | skill-authoring | 2026-12-01 probe: skill-authoring |
| 3 | "Write the SKILL.md and near-miss list for a release-checklist skill." | skill-authoring | 2026-12-01 probe: skill-authoring |
| 4 | "Review this Git diff and tell me what is wrong." | base agent | 2026-12-01 probe: none |
| 5 | "Is this marketplace skill safe to install, and what does it do?" | skill-curator | 2026-12-01 probe: skill-curator |
| 6 | "Turn this Jira ticket into acceptance criteria." | ticket-quality | 2026-12-01 probe: ticket-quality |

## Recording

Replace the outcome with the date and what actually fired. A mismatch on prompt 1-3 means the description under-triggers; prompt 4-6 firing `skill-authoring` means it over-triggers. Fix the description before shipping.

## Method

A probe asks a fresh session which skill it would load, then stops. It measures routing, not completed behavior; a full run also checks that the skill's workflow succeeds. Record `paper-only` when no fresh session was used; do not infer an outcome.
