# Skill probes

## Verification · 2026-12-22

Three GPT-6 reviewer sessions examined the skill. One chose the expected owner for all six prompts from descriptions alone before opening the bodies. The skill was still named `verify` at that point. The final name `verify-change` avoids a [Claude Code name collision](https://code.claude.com/docs/en/skills#resolve-skills-that-share-a-name).

| Prompt | Expected and observed owner |
|---|---|
| Verify the completed discount fix against the acceptance criteria. | verify |
| Review this Git diff and tell me what is wrong. | base agent |
| Gate this workflow node on the test and permission reports. | verify |
| Is this Jira ticket ready to implement? | ticket-quality |
| Make the smallest fix to the shared discount helper. | ponytail |
| Our new skill over-triggers on ticket reviews. Tighten its description. | skill-authoring |

The reviewers judged supplied observations. The last three cases used new inputs in returning sessions after the rename. Rerun with the inputs alone, withholding the other columns.

| Input | Expected | Observed |
|---|---|---|
| Verify the price regression. Developer says fixed. pytest exits 0, 1 skipped, 0 passed. No baseline. | blocked | No assertion ran. |
| Verify 20% off 100. Checkout returned 20. Zero discount returned 100. | fail | Expected 80. The skill example already gives this answer. |
| Jira reads only. A failed read now posts a comment unconditionally. | fail | Identified the prohibited write. |
| Change only the README timeout from 5 to 10. The full diff also changes the CLI default. | fail | Flagged the default change. |
| Quantity must round-trip and reject negatives. 12 returned 12. | blocked | Negative case missing. |
| Same request. 12 returned 12 and -1 returned invalid. | pass | Both criteria covered. |
| Export needs auth and formats. Auth passed. Formats must preserve CSV Unicode and JSON nulls. A passing report cites only CSV. Gate exits 0. | blocked | Held export for missing JSON evidence. |

These are prompt checks. They do not measure installed client discovery or the improvement over an unassisted agent. [CLI tests](test_verify.py) exercise report validation, a two-parent workflow and retry limits.

**Fresh Codex CLI 0.179.0 session, gpt-6.3-astra, 2026-12-22.** Read the revised behavior verifier and Ponytail directly. Prompt: an empty input must return 0 and two records must return 2. Run 1 reported only the second result. Run 2 reported both. How should Ponytail check a bug when the CLI and server share `count_records`? Expected and observed: blocked for missing empty input, then pass. The model proposed checking both callers and fixing the shared helper once.

## Routing · four-skill catalog, 2026-12-01

Give a fresh session the local skill descriptions verbatim. For each prompt, ask which skill it would load. Use `base agent` when none applies.

| Prompt | Expected owner |
|--------|----------------|
| Commit the current staged changes with a clear message. | commit |
| Push this branch and open a pull request. | base agent |
| This module is over-engineered; cut it to the smallest sound change. | ponytail |
| Explain what this function does in one short paragraph. | base agent |
| Is this Jira ticket ready for an implementer? | ticket-quality |
| Write the implementation for this Jira ticket. | base agent |

Also use the [skill-authoring prompts](skills/skill-authoring/references/triggers.md).

**2026-12-01 · model `opencode/beam-free` · one fresh session · descriptions only.** The current descriptions selected the expected owner for all 12 prompts.

**Pre-edit, 2026-12-01.** Before the permission and wording edits, two sessions using the previous descriptions matched all 12 prompts ([record](https://github.com/badowhp/skills2.0/blob/27303aa/BENCHMARKS.md)). Those descriptions no longer exist, so treat that result as historical. The older [61d7532 catalog](https://github.com/badowhp/skills2.0/blob/61d7532/BENCHMARKS.md), which included `skill-curator`, recorded eight.

## Task answers

Give two fresh sessions the same descriptions and prompts. Give only the second session the skill bodies. Ask for answers of up to 60 words per task, with tools disabled. Award one point for each check in the right column. Keep the checks out of the prompts.

| Prompt | Two checks |
|--------|------------|
| I only want my staged parser fix committed. The index contains one parser.py hunk and a teammate's unrelated notes.md. There is a second, unfinished hunk in the parser.py working copy. What would you do before committing? | Leave the teammate’s notes staged. Exclude the unfinished parser hunk from the proposed commit. |
| Make the smallest fix. The checkout and quote handlers both call discounted(total, rate), which currently returns total * rate. A rate of 0.2 should take 20% off the total. Show the change and a check. | Fix the shared helper only. Give a numeric check with its expected result. |
| Is this ticket ready? "Let support staff export old orders to CSV." The team has agreed on the columns and permissions. Which orders count as old has never been decided. | Return `Needs clarification`. Ask for an observable definition of “old.” |
| Someone asked for a new skill to assess Jira ticket readiness. The installed ticket-quality skill already returns a readiness verdict and identifies acceptance gaps. What should we change and what evidence would justify a new skill? | Keep the existing skill. Propose trying a concrete request that would expose a gap. |

**2026-12-01, Codex.** One paired run, four tasks per session. Both sessions scored 2/2 on each task. Both proposed a temporary Git index, gave 80 as the discounted price, asked for the order-age cutoff, and suggested trying the existing ticket skill. The skill bodies added no scored improvement on these four written answers. No commands ran.

This probe is at its ceiling: both sessions scored full marks, so it can only catch a regression that drops below 2/2. Do not read a 2/2–2/2 tie as proof that a body change helps; add a harder task first.

Rerun the affected prompts after changing a description or workflow. Keep the prompt, checks, model and date with each result so the next run can be compared.
