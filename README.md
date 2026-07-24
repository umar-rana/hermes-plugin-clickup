# Hermes Plugin: ClickUp

[![Hermes Plugin](https://img.shields.io/badge/Hermes-Plugin-blue)](https://hermes-agent.nousresearch.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Gives Hermes Agent full agentic control over ClickUp — list, create, and update tasks, manage statuses and assignees, post comments, and discover workspace structure.

## Tools

| Tool | What Hermes can do |
|------|-------------------|
| `clickup_list_spaces` | Discover workspaces (spaces) in a team |
| `clickup_list_lists` | Find lists and folders inside a space |
| `clickup_list_tasks` | List tasks with status/assignee filters |
| `clickup_get_task` | Full task details — description, custom fields, dependencies |
| `clickup_create_task` | Create tasks in any list |
| `clickup_update_task` | Move status, reassign, rename |
| `clickup_add_comment` | Post comments on tasks |
| `clickup_get_team_members` | Resolve user IDs for assignment |

## Install

### Via pip (recommended)

```bash
pip install hermes-plugin-clickup
# Plugin auto-discovered on next hermes startup
```

### Manual (drop-in directory)

```bash
git clone https://github.com/Umar-Rana/hermes-plugin-clickup.git ~/.hermes/plugins/clickup
```

### Enable

```bash
hermes plugins enable clickup
```

Then restart Hermes (`/reset` in chat, or restart the gateway).

## Setup

Get a ClickUp API key from [ClickUp Settings → Apps](https://app.clickup.com/settings/apps).

Add to `~/.hermes/.env`:

```env
CLICKUP_API_KEY=pk_...
```

The plugin gates on this env var — tools won't appear until it's set.

## Usage

Once enabled, Hermes can use ClickUp tools autonomously. Example prompts:

- "Show me all tasks in the development pipeline"
- "Move the security P0 task to on staging"
- "Create a task for the new CR document in the backlog"
- "Who's assigned to the Custom Fields task?"

### Agentic Pipelines

Combine with Hermes cron for autonomous project management:

- **PR → ClickUp sync**: Sweep GitHub PRs, cross-reference with ClickUp tasks, verify CI, route reviews, merge to staging
- **Daily standup**: Summarize yesterday's completions and today's active work
- **Sprint tracking**: Monitor task velocity and flag stuck items

## Architecture

```
clickup/
├── plugin.yaml     # Manifest — declares tools and env requirements
├── schemas.py      # JSON schemas — what the LLM reads to decide tool use
├── tools.py        # Handlers — ClickUp REST API integration
└── __init__.py
```

Zero external dependencies — uses only Python stdlib (`urllib`).

## Security

- API key read from `CLICKUP_API_KEY` environment variable only — never hardcoded
- Plugin gates on env var via `requires_env` in manifest — disabled until key is set
- No external network calls except to `api.clickup.com`

## License

MIT