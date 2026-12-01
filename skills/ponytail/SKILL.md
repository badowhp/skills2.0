---
name: ponytail
description: Use when simplifying existing code, cutting boilerplate, or choosing the smallest sound implementation. Also applies when the user asks for Ponytail.
license: MIT
---
# Ponytail

Read the existing path and its callers. For a bug shared by several callers, look for a common cause before changing each one.

1. Check whether the project already handles the request.
2. Reuse an existing implementation or project pattern where it fits.
3. If new code is needed, prefer the standard library or an installed dependency.

Keep the change focused. Preserve boundary checks, error handling, security, and accessibility. Run the smallest check that demonstrates the requested behavior, with approval. Mention a shortcut only when its limit matters.

Adapted from [Ponytail by DietrichGebert](https://github.com/DietrichGebert/ponytail/blob/1b2760d384c44e573a9d8c7a729fac616e5c3a76/skills/ponytail/SKILL.md). See [MIT license](LICENSE.txt).
