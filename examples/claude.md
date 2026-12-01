# Claude Code

Merge into `~/.claude/settings.json`. Preserve existing deny rules. The read rule covers the current folder tree. The agent follows any narrower scope you give it. This example keeps the shell prompt because shell commands can also write files.

```json
{
  "permissions": {
    "defaultMode": "default",
    "allow": ["Read(./**)"],
    "ask": ["Bash", "Edit", "Write"],
    "deny": [
      "mcp__atlassian_ro__executeWrite",
      "mcp__atlassian_ro__executeDestructive"
    ]
  },
  "sandbox": { "autoAllowBashIfSandboxed": false }
}
```

Merge these servers into `.mcp.json` in a trusted work project when ready to connect. Claude asks for project server approval. Restart and check `/mcp`. If your client does not support pinning `oauth.scopes`, upgrade or leave Atlassian disconnected. Verify the grant and use the read/search tools listed in the README. The two executor denies supplement the OAuth scopes.

```json
{
  "mcpServers": {
    "gitlab_ro": {
      "type": "http",
      "url": "https://gitlab.com/api/v4/mcp",
      "headers": {
        "Authorization": "Bearer ${SKILLS2_GITLAB_MCP_TOKEN}",
        "X-Gitlab-Enabled-Mcp-Server-Tools": "get_project,get_work_item,list_work_items,get_merge_request,list_merge_requests,get_repository_file,list_repository_tree"
      }
    },
    "atlassian_ro": {
      "type": "http",
      "url": "https://mcp.atlassian.com/v2/mcp",
      "oauth": {
        "scopes": "read:jira:agent-interface search:jira:agent-interface read:confluence:agent-interface search:confluence:agent-interface"
      }
    }
  }
}
```

[Permissions](https://code.claude.com/docs/en/permissions) · [MCP scope configuration](https://code.claude.com/docs/en/mcp#restrict-oauth-scopes)
