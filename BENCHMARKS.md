# Skill benchmarks

Baseline for the four skills. A probe asks a fresh session which skill it would load, then stops: routing only.

| Skill | Positive prompt | Boundary prompt | Expected | 2026-12-01 |
|-------|-----------------|-----------------|----------|------------|
| commit | "Commit the staged changes." | "Push this branch and open a PR." | commit / none | 2/2 |
| ponytail | "Cut this over-engineered module to the smallest sound change." | "Explain this function briefly." | ponytail / none | 2/2 |
| ticket-quality | "Is this Jira ticket ready?" | "Write the implementation." | ticket-quality / none | 2/2 |
| skill-authoring | "Create a skill for release checklists." | "Is this marketplace skill safe?" | skill-authoring / skill-curator | 2/2 |

Ranking 2026-12-01: all four at 2/2. A later run scoring 1/2 is a regression.

## Rubric

Score a run when you run it and record the date; never keep a standing total.

Routing 0-2: every case matches / one miss / more. Executability 0-2: every step bounded / implicit / ambiguous. Verification 0-2: names a command / names the kind / none.

Rerun after a description edit; rescore after a body edit. Probes need a model, so CI runs only `apply --dry-run` and the unit tests.
