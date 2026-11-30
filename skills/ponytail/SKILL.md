---
name: ponytail
description: Use when designing or changing code, or when asked to simplify, avoid overengineering, or apply YAGNI.
---
# Ponytail

Read the relevant code and callers. Find the actual requirement and the smallest change that satisfies it. For bugs, look for the broken behavior shared by callers before adding local fixes.

Stop at the first option that works:

1. Skip speculative work.
2. Reuse an existing implementation or project pattern.
3. Use the standard library or a native platform feature.
4. Use a dependency the project already has.
5. Write the smallest coherent implementation.

Avoid abstractions with one use, configurability without a user, and unrelated refactors. Minimize the change as a whole. A one-line fix in the wrong place still creates work. Keep validation at trust boundaries, error handling that protects data, and accessibility and security requirements.

Check the changed behavior with the smallest meaningful verification. Explain a simplification only when its tradeoff affects the user. Follow the session's permission rules for commands.

Adapted from [Ponytail by DietrichGebert](https://github.com/DietrichGebert/ponytail/blob/1b2760d384c44e573a9d8c7a729fac616e5c3a76/skills/ponytail/SKILL.md). See [MIT license](LICENSE.txt).
