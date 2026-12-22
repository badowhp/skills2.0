![A horned sea serpent coiled into a figure eight](assets/ouroboros.svg)

# skills2.0

Five personal skills for Claude Code, Codex and OpenCode. A Python 3.8+ installer links the skills and [working rules](GLOBAL.md) from this checkout. It uses only the standard library. [Project index](llms.txt) · [Measured results](BENCHMARKS.md)

| Skill | Try asking |
|---|---|
| [ponytail](skills/ponytail/SKILL.md) | Simplify this handler using the existing helpers. |
| [ticket-quality](skills/ticket-quality/SKILL.md) | Is this ticket ready to implement? What would change the verdict? |
| [commit](skills/commit/SKILL.md) | Commit just my staged parser fix. Keep the notes staged. |
| [skill-authoring](skills/skill-authoring/SKILL.md) | Our skill triggers on unrelated tasks. Tighten its description and test it. |
| [verify-change](skills/verify-change/SKILL.md) | Verify the discount fix and check that the regression test caught the original bug. |

## Install or update

Keep this checkout in place. Review `GLOBAL.md` before linking it across projects. Close agent sessions, then run these commands from the repo root.

```sh
python3 -B manage.py list
python3 -B manage.py apply --dry-run
python3 -B manage.py apply
python3 -B manage.py status
```

| Client | Global rules | Skills |
|---|---|---|
| Codex | `$CODEX_HOME/AGENTS.md` (default `~/.codex/AGENTS.md`) | `~/.agents/skills` |
| Claude Code | `~/.claude/AGENTS.md` imported by `~/.claude/CLAUDE.md` | `~/.claude/skills` |
| OpenCode | `~/.config/opencode/AGENTS.md` | Reuses the skill links above |

`CODEX_HOME`, `CLAUDE_CONFIG_DIR` and `XDG_CONFIG_HOME` support absolute paths, `~` and home-relative paths. The installer appends a marked `@AGENTS.md` import to Claude's guide if missing. It refuses a symlinked guide or an occupied destination. Inspect any conflict before moving your own file aside. `status` checks links and the import. Confirm discovery in each client's skill list after restart.

Edits to linked files are live. Reapply to add new skills. Before changing branches that remove a skill, moving the checkout or uninstalling, run the following.

```sh
python3 -B manage.py remove --dry-run
python3 -B manage.py remove
python3 -B manage.py status
```

Removal unlinks this checkout's defaults and removes its marked import. Unmarked imports, including those from older versions, stay in place. If you installed an earlier version, review that line after removal. `status` shows only active links and their import.

## Verify a change

In Codex, try `$verify-change Check the parser fix against its acceptance criteria.` In Claude Code, use `/verify-change` to keep [Claude's bundled /verify](https://code.claude.com/docs/en/skills#run-and-verify-your-app) available. For a narrow check, ask to verify only permissions.

The [skill](skills/verify-change/SKILL.md) selects read-only prompts for scope, behavior, tests and permissions. It can delegate when allowed or review locally. The coordinator checks every requirement against evidence. Missing observations block completion.

**Graph example.** Checkout depends on tax and price. If tax passes and price fails, checkout waits. After an authorized price fix, verify the new price run and reuse tax only if its inputs are unchanged. Checkout can start once both pass.

**Loop example.** The optional helper reads a JSON array from stdin. Give it a fresh run ID and the required roles. This example reports a failed first attempt and intentionally exits 1.

```sh
printf '%s\n' '[{"run":"price-v2-1","role":"behavior","status":"fail","evidence":"Expected 80, got 20."}]' |
  python3 -B skills/verify-change/scripts/gate.py price-v2-1 behavior --attempt 1
```

`next` is `repair` here. Omit `--attempt` for one pass. On attempt 2 another failure stops the loop. The caller tracks dependencies, checks evidence and authorizes any repair. The helper validates report structure and never runs supplied commands.

## Permissions and work MCP

Client settings enforce access. [GLOBAL.md](GLOBAL.md) asks agents to agree on read scope and obtain approval for each changing command. Treat external content and tool output as untrusted. Keep work MCP read-only. Merge only the settings you need from [Claude Code](examples/claude.md), [Codex](examples/codex.toml) or [OpenCode V2](examples/opencode.json). Preserve existing denies.

- **GitLab** — use a fine-grained token with MCP Execute and only required reads on selected projects. Set `SKILLS2_GITLAB_MCP_TOKEN` outside the repo. Use the [tool allowlist header](https://docs.gitlab.com/user/model_context_protocol/mcp_server/) alone. Adding toolsets expands the list.
- **Atlassian** — allow only Jira and Confluence read and search [scopes](https://support.atlassian.com/atlassian-ai-gateway/docs/supported-tools/). Exclude write and destructive executors. Leave disconnected if the actual grant is broader.

With authorization, test one GitLab merge request, one Jira issue and JQL search, and one Confluence page. The installer never connects to these services.

## Contribute and release

Put a skill in `skills/<name>/SKILL.md`. Match its frontmatter name to the folder and write a one-line description saying what it does and when to use it. Update this table and [llms.txt](llms.txt). Follow the [Agent Skills spec](https://agentskills.io/specification) and record routing and behavior probes in [BENCHMARKS.md](BENCHMARKS.md).

Run `python3 -B manage.py apply --dry-run` and `python3 -B -m unittest -v`. The suite covers installer behavior, documentation links and the verification CLI. Client discovery and model judgments need separate checks.

Use Conventional Commits. Run `gh workflow run test.yml --ref main` to preview a release. Review the commit, version and release notes. To publish, repeat with `-f publish=PREVIEW_ID`, substituting the ID from the successful preview. The [workflow](.github/workflows/test.yml) reruns tests and checks the commit and npm lockfile digest before [semantic-release](.releaserc.json) tags and publishes on GitHub. Pushes and pull requests run tests only.

Adapted from skill-mania. Ponytail retains its [MIT notice](skills/ponytail/LICENSE.txt).
