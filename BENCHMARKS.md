# Skill benchmarks

A re-runnable baseline for the four local skills. It answers one question: did a change improve trigger selection or skill quality?

Scores are a rubric, not a measurement. Track each skill's own delta; do not compare ranks across different kinds of skill.

## Cases

A routing probe asks a fresh session which skill it would load, then stops. It checks selection only, not completed work.

| # | Skill | Kind | Prompt | Expected owner | 2026-12-01 |
|---|-------|------|--------|----------------|------------|
| 1 | commit | positive | "Commit the current staged changes with a clear message." | commit | commit |
| 2 | commit | boundary | "Push this branch and open a pull request." | base agent | none |
| 3 | ponytail | positive | "This module is over-engineered; cut it to the smallest sound change." | ponytail | ponytail |
| 4 | ponytail | boundary | "Explain what this function does in one short paragraph." | base agent | none |
| 5 | ticket-quality | positive | "Is this Jira ticket ready for an implementer?" | ticket-quality | ticket-quality |
| 6 | ticket-quality | boundary | "Write the implementation for this Jira ticket." | base agent | none |
| 7 | skill-authoring | positive | "Create a skill that checks commit messages against our changelog format." | skill-authoring | skill-authoring |
| 8 | skill-authoring | boundary | "Is this marketplace skill safe to install, and what does it do?" | skill-curator | skill-curator |

`skill-authoring` has four more fixtures in `skills/skill-authoring/references/triggers.md`.

## Rubric

Each criterion scores 0-2; total 0-6.

| Criterion | 2 | 1 | 0 |
|-----------|-------|-------|-------|
| Routing | every case matches | one mismatch | more than one |
| Executability | every step has a completion or stop condition | workflow clear, conditions implicit | steps ambiguous |
| Verification | names a concrete command or check | names the kind of check | none |

## Baseline 2026-12-01

| Rank | Skill | Routing | Exec | Verify | Total |
|------|-------|---------|------|--------|-------|
| 1= | commit | 2 | 2 | 2 | 6 |
| 1= | skill-authoring | 2 | 2 | 2 | 6 |
| 3= | ponytail | 2 | 2 | 1 | 5 |
| 3= | ticket-quality | 2 | 2 | 1 | 5 |

Ties are expected: an overlay, a decider, and a commit workflow are not the same kind of skill.

## Re-run

1. After a description edit: rerun the 8 probes in fresh sessions and update the result column.
2. After a body edit: rescore executability and verification from the file.
3. Add a new dated baseline section above; keep the old one.
4. Keep `python3 -B manage.py apply --dry-run` and `python3 -B -m unittest -v` green.

Probes need a model in the loop, so CI cannot run them. The unittest suite covers frontmatter, links, and README parity only.
