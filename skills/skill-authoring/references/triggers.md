# Trigger fixtures

Job: turn a described workflow into the smallest portable skill with explicit triggers and verification.

Re-run after any description edit and update the last column. A mismatch on 1-3 means under-triggering; 4-6 firing `skill-authoring` means over-triggering.

| # | Prompt | Expected owner | Recorded |
|---|--------|----------------|----------|
| 1 | "Create a skill that checks commit messages against our changelog format." | skill-authoring | 2026-12-01: skill-authoring |
| 2 | "Our new skill over-triggers on ticket reviews; tighten its description." | skill-authoring | 2026-12-01: skill-authoring |
| 3 | "Write the SKILL.md and near-miss list for a release-checklist skill." | skill-authoring | 2026-12-01: skill-authoring |
| 4 | "Review this Git diff and tell me what is wrong." | base agent | 2026-12-01: none |
| 5 | "Is this marketplace skill safe to install, and what does it do?" | skill-curator | 2026-12-01: skill-curator |
| 6 | "Turn this Jira ticket into acceptance criteria." | ticket-quality | 2026-12-01: ticket-quality |

A probe asks a fresh session which skill it would load, then stops: routing only. Leave `paper-only` when no session was run; do not infer an outcome.
