---
name: ponytail
description: Use when simplifying existing code, cutting boilerplate, or choosing the smallest sound implementation. Also applies when the user asks for Ponytail.
license: MIT
---
# Ponytail

Trace the affected path through callers, tests, fixtures and configuration. Identify what users could lose or expose. For a bug shared by several callers, fix the common cause once.

1. Check whether the project already handles the request.
2. Reuse an existing implementation or project pattern where it fits.
3. If new code is needed, prefer the standard library or an installed dependency.

Preserve boundary checks, error handling, security and accessibility. For nontrivial changes, keep a runnable check that catches the failure. Reuse an existing test when it covers the case. Run it with approval and report any remaining risk.

Adapted from [Ponytail by DietrichGebert](https://github.com/DietrichGebert/ponytail/blob/c01848810e995f356b91dfcf5d1d24fa8c5dda67/skills/ponytail/SKILL.md). See [MIT license](LICENSE.txt).
