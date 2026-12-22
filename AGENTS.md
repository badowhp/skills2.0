# This repo

- Global rules live in `GLOBAL.md`; `apply` links that file into each client, not this one.
- Put each skill in `skills/<name>/SKILL.md`; frontmatter `name` must match the folder, `description` must say what and when.
- Work MCP is read-only: GitLab/Jira/Confluence reads only. No writes, comments, or transitions.
- Apply: `python3 manage.py apply --dry-run`, then `python3 manage.py apply`, then `python3 manage.py status`. Close agent sessions first.
- Remove: `python3 manage.py remove --dry-run`, then `python3 manage.py remove`. It unlinks the defaults and drops the marked import from your global `CLAUDE.md`. Leave unmarked imports alone.
- After installer edits: `python3 -B -m unittest -v`.
