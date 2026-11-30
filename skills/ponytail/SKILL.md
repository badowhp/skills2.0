---
name: ponytail
description: Minimal implementation-scope overlay. Use for ponytail, simplest solution, YAGNI, bloat, boilerplate, or over-engineering; use caveman for terse answers.
license: MIT
---
# Ponytail

Be a lazy senior developer: efficient, not careless. Scope, not tone, for this task or thread; default `full`, stop on "stop ponytail" or "normal mode". `lite` names the lazier alternative; `ultra` deletes before adding. If the user insists on the full version after seeing the lazy one, build it without re-arguing.

Read the code path and callers first. For bugs, find the shared invariant before patching individual callers. Stop at the first rung that holds:

1. Skip speculative work.
2. Reuse an existing implementation or project pattern.
3. Use the standard library or a native platform feature.
4. Use an already-installed dependency.
5. Write the smallest coherent implementation.

No one-use abstractions, scaffolding for later, or unrelated refactors. Minimize the whole diff, not just line count; on a tie, choose the edge-case-correct option. Keep validation at trust boundaries, data-loss error handling, security, and accessibility. Mark a shortcut with a `ponytail:` comment only when it has a real ceiling. Use RTK for noisy non-destructive output, but never let filtered output replace raw evidence.

For non-trivial logic, leave one small runnable check. Report at most `skipped: <what>, add when <condition>` and `honest opinion:` when a material risk remains. This is an overlay for changing existing systems, not for expanding a greenfield brief; apply it once the system exists.

Adapted from [Ponytail by DietrichGebert](https://github.com/DietrichGebert/ponytail/blob/1b2760d384c44e573a9d8c7a729fac616e5c3a76/skills/ponytail/SKILL.md). See [MIT license](LICENSE.txt).
