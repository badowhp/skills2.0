# Skill benchmarks

A baseline for the four skills. A probe asks a fresh session which skill it would load, then stops: routing only. Scores are a rubric, not a measurement; track each skill's delta.

| Skill | Positive prompt | Boundary prompt | Expected |
|-------|-----------------|-----------------|----------|
| commit | "Commit the staged changes." | "Push this branch and open a PR." | commit / none |
| ponytail | "Cut this over-engineered module to the smallest sound change." | "Explain this function briefly." | ponytail / none |
| ticket-quality | "Is this Jira ticket ready?" | "Write the implementation." | ticket-quality / none |
| skill-authoring | "Create a skill for release checklists." | "Is this marketplace skill safe?" | skill-authoring / skill-curator |

Routing 0-2 (every case matches / one miss / more), executability 0-2 (every step bounded / implicit / ambiguous), verification 0-2 (command / kind of check / none).

| Skill | Routing | Exec | Verify | Total |
|-------|---------|------|--------|-------|
| commit | 2 | 2 | 2 | 6 |
| skill-authoring | 2 | 2 | 2 | 6 |
| ponytail | 2 | 2 | 1 | 5 |
| ticket-quality | 2 | 2 | 1 | 5 |

Ties across different skill types are expected. Rerun the prompts after a description edit; rescore the other two after a body edit. Probes need a model in the loop, so CI runs only `apply --dry-run` and the unit tests.
