---
name: commit
description: Use when asked to inspect, stage, or create a focused local Git commit. Excludes push, amend, rebase, branch changes, and pull requests.
---
# Commit

Stop after the requested operation. For inspection, report what changed. For staging, show the resulting staged patch.

1. Read the project rules. Inspect the branch, `git --no-optional-locks status --short`, and the staged and unstaged diffs. Read the raw patch before staging. Stop on conflicts, suspected credentials, unexpected binaries, or unclear ownership.
2. For staging only, stage the approved paths or hunks in the regular index, show the result, and stop. For a commit, save HEAD once as the base (or use the empty tree for a first commit). If unrelated work is staged, prepare the temporary index below. Otherwise use the regular index. Get approval before changing either.
3. Run relevant checks with approval. Tests normally read the working tree, even with a temporary index. If it differs from the candidate, test an approved isolated copy or report that only the working tree was tested. Stop on a failing required check unless the user accepts it. With approval, run `git write-tree` on the candidate index and save the tree ID. Review `git diff --check <base> <tree>` and the full `git diff --no-ext-diff --no-textconv <base> <tree>`. Stop on any unrequested path or hunk.
4. Give the exact local commit command and wait for one-time approval. Immediately before committing, verify HEAD still matches the original base (or is still unborn) and `git diff --cached --quiet <tree>` succeeds on the candidate index. If either check fails, stop and repeat review and approval. Run the approved `git commit -m <message>` against that same index with no paths or automatic staging. Verify `git rev-parse 'HEAD^{tree}'` equals the reviewed tree ID and the parent equals the original HEAD (no parent for a first commit). Stop on a mismatch. Report the hash, checks, and work left out.

## When unrelated work is staged

Use this procedure for an ordinary commit with an existing HEAD. During a merge or other Git operation, stop and resolve its scope first.

1. Keep the original base from step 2 and save the unstaged diff. With approval, run `git write-tree` on the regular index. Set `staged` to that tree ID, `base` to the original HEAD, and `index` to a fresh, private temporary index path that does not yet exist.
2. With approval, initialize the temporary index from the base. Use exactly one restore mode per path. For a whole staged file, restore its saved version (include both paths for a rename). For selected hunks within one file, use `--patch` against the same saved tree. Read each hunk, accept the requested changes and skip the rest. Split combined hunks when Git offers it. If the selection still includes unwanted changes, stop before committing.

   ```sh
   GIT_INDEX_FILE="$index" git read-tree "$base"
   # Whole staged path
   GIT_INDEX_FILE="$index" git --literal-pathspecs restore --staged --source="$staged" -- 'whole-file'
   # Only selected staged hunks of this path
   GIT_INDEX_FILE="$index" git --literal-pathspecs restore --patch --staged --source="$staged" -- 'partial-file'
   ```

3. Use that same `GIT_INDEX_FILE` for candidate-index checks, `git write-tree`, and the approved commit. Review the full diff from the base to the candidate for the intended commit. Review the diff from the candidate to `$staged` for the changes that should remain staged. With the regular index, `git diff --cached --quiet "$staged"` must succeed before and after the commit. Compare the unstaged diff with the original. Stop on any discrepancy and ask before cleanup or recovery.
