# skills2.0

Sleek personal agent-skill manager for Claude Code, Codex, and OpenCode. Python 3, no dependencies. Keep this checkout until you run `remove`.

Compared to [skill-mania](https://github.com/badowhp/skill-mania) (the full Go skill library with a Docker visual manager), skills2.0 is the **sleek counterpart**: three skills, a single-file Python manager, reversible symlinks, no state file, no daemon.

## Apply or remove

Close agent sessions, then:

```sh
python3 manage.py apply --dry-run
python3 manage.py apply
python3 manage.py status

# later
python3 manage.py remove --dry-run
python3 manage.py remove
```

`apply` links `AGENTS.md` and the skills into the client defaults below. It also appends one `@AGENTS.md` line to your `~/.claude/CLAUDE.md` if that line is missing, leaving the rest of the file alone. `remove` undoes exactly that. No state file, backups, or migration logic. Remove before moving the checkout: the links point here.

| Client | Global rules | Skills |
|--------|--------------|--------|
| Codex | `~/.codex/AGENTS.md` | `~/.agents/skills` |
| Claude Code | `~/.claude/AGENTS.md`, plus the import in `~/.claude/CLAUDE.md` | `~/.claude/skills` |
| OpenCode | `~/.config/opencode/AGENTS.md` | reuses the links above |

An occupied destination stops the run with its exact path. Your existing `commit` and `ponytail` directories under `~/.claude/skills` need a one-time move aside before the first apply. `CODEX_HOME`, `CLAUDE_CONFIG_DIR`, and `XDG_CONFIG_HOME` are honored.

`manage.py list` prints every skill with its description.

## Skills

| Skill | What it does |
|-------|--------------|
| [ponytail](skills/ponytail/SKILL.md) | Smallest sound change; no speculative scaffolding. |
| [ticket-quality](skills/ticket-quality/SKILL.md) | `Ready`, `Needs clarification`, or `Blocked` for a work ticket. |
| [commit](skills/commit/SKILL.md) | Focused local Git commit; inspects and stages only approved scope. |

To add a skill, create `skills/<name>/SKILL.md` with frontmatter `name` matching the folder and a `description` saying what and when, then rerun `apply`. Keep the workflow in the skill, not in global rules. [Agent Skills spec](https://agentskills.io/specification).

## Permissions and read-only work MCP

[AGENTS.md](AGENTS.md) asks for one scoped read-only command approval per session and fresh approval for every state-changing command. Markdown guides the agent; it does not enforce. Merge the [Claude](examples/claude.md), [Codex](examples/codex.toml), and [OpenCode V2](examples/opencode.json) examples into your client settings for the real boundary. Approve shell calls once, never "always"; review saved approvals. Claude Code already auto-allows its built-in read-only commands and has no single bulk session-read grant. Codex `workspace-write` can run sandboxed commands without a prompt. OpenCode V2 uses `permissions[]`; last match wins.

Enable only read paths for work context:

- **GitLab.com.** Allow MCP in the top-level group. Create a fine-grained PAT with MCP tool **Execute** plus read on selected projects or groups. The examples use `X-Gitlab-Enabled-Mcp-Server-Tools` to expose only reads; `X-Gitlab-Enabled-Mcp-Server-Toolsets` is also supported. Supply the token as `SKILLS2_GITLAB_MCP_TOKEN`. [GitLab MCP](https://docs.gitlab.com/user/model_context_protocol/mcp_server/)
- **Jira and Confluence Cloud.** Atlassian remote MCP with only the four read/search scopes from the examples; deny `executeWrite` and `executeDestructive` in the client. Verify the OAuth grant before use and leave the connection disabled if it includes more. [Tools](https://support.atlassian.com/atlassian-ai-gateway/docs/supported-tools/) · [Scopes](https://support.atlassian.com/atlassian-ai-gateway/docs/configure-oauth-2-1/)

Check with one GitLab MR read, one Jira issue read plus JQL search, and one Confluence page read.

## Verification

Run `python3 -B -m unittest -v` for manager checks. In each client, try a fresh-session read, a separate request for a changing command, a ticket review with missing context, and a commit with unrelated work already staged.

Adapted from [skill-mania](https://github.com/badowhp/skill-mania); ponytail keeps its [MIT notice](skills/ponytail/LICENSE.txt). Athena's code graph skips Markdown, so there is no indexer here; RTK filters noisy command output when installed.
