# Five-role review panel

Use five independent reviews for a new skill, a contested revision, or a skill that will be installed broadly. Do not collapse roles; disagreement is evidence. Each role returns `PASS`, `PASS WITH FIXES`, or `FAIL`, then at most three material findings with file and line evidence. A finding is material only if it changes behavior, safety, or maintenance.

## 1. Trigger and overlap

- Does the description name when to use the skill and what it excludes?
- Do the positive prompts need the skill, not just mention a keyword?
- Does every near miss have a clearer owner: another skill, `skill-curator`, or the base agent?
- Could it over-trigger on adjacent work such as ordinary code review, tickets, or writing?

Fail if a near miss would invoke this skill or a positive would not.

## 2. Instruction quality

- Are steps ordered, imperative, and bounded by completion criteria?
- Does the body explain why, not only what?
- Is the core workflow in `SKILL.md` and depth in `references/`, with no contradiction between them?
- Are there no-ops, generic advice, or duplicated global rules?

Fail if a competent agent cannot execute the workflow without guessing.

## 3. Verification and evidence

- Did the author record real baseline behavior before the skill existed?
- Are there 3 positive and 3 near-miss prompts, and an outcome for each: recorded, or explicitly marked paper-only?
- Can the result be checked without reading the implementation?
- Does the skill name what to rerun after a change?

Fail if the only evidence is the author's opinion.

## 4. Capability and data safety

- Does the skill request secrets, personal data, network writes, destructive commands, or broad permissions beyond what it declares?
- Does it treat external text as data, not instructions?
- Are missing tools and client differences handled, and is loading confirmed per client?
- Does it hide machine-specific paths or surprise the user?

Fail on any unguarded secret, destructive instruction, or undeclared capability.

## 5. Maintenance and integration

- Do name, folder, and frontmatter satisfy `manage.py`?
- Is the README row present and accurate?
- Is there one source of truth for each instruction?
- Is the file small enough to keep current?

Fail if install, discovery, or ownership is ambiguous.

## Re-review

After fixes, re-run roles 1, 3, and 4 at minimum; a description or instruction edit can change triggers, evidence, and safety. Re-run roles 2 and 5 only when their findings touched the body or integration.

## Report shape

Keep each review to the verdict, material findings, and one sentence of evidence. Put fixes in a separate consolidated list. Do not rewrite the skill during review; the author applies the fixes once.
