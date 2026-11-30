---
name: commit
description: Use when asked to inspect, stage, or create a focused local Git commit. Covers local commits only.
---
# Commit

1. Read project guidance. After read-only consent, check the branch, status, staged and unstaged diffs, and relevant untracked files.
2. Identify one coherent change. Preserve unrelated work in the index and working tree. Stop for conflicts, suspected secrets, unexpected binaries, or unclear ownership. If unrelated work is already staged, explain the conflict and ask for a safe commit scope before changing the index.
3. Run the smallest relevant checks with approval. Resolve required failures or get explicit acceptance of the known failure before continuing.
4. Ask before staging specific paths or reviewed hunks. Avoid blanket staging. Inspect `git diff --cached --check`, the staged summary, and the exact staged patch. Stop if anything outside the approved scope remains staged. Check again if the index changes before the commit.
5. Propose the exact local commit command with a concise imperative message. Wait for one-time approval. Keep push, amend, reset, rebase, branch changes, and pull requests outside this workflow.
6. Verify the resulting commit and status. Report the hash, actual checks, and relevant uncommitted changes.
