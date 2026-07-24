# Hermes Plugin: ClickUp

[![Hermes Plugin](https://img.shields.io/badge/Hermes-Plugin-blue)](https://hermes-agent.nousresearch.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)

Gives [Hermes Agent](https://hermes-agent.nousresearch.com) full agentic control over ClickUp — create and manage tasks, move them through pipelines, assign developers, post comments, and discover your workspace structure. All from chat, cron, or any Hermes surface.

---

## Quick Start

```bash
# 1. Install
git clone https://github.com/umar-rana/hermes-plugin-clickup.git ~/.hermes/plugins/clickup

# 2. Add your ClickUp API key to ~/.hermes/.env
echo 'CLICKUP_API_KEY=pk_your_key_here' >> ~/.hermes/.env

# 3. Enable
hermes plugins enable clickup

# 4. Restart Hermes (or /reset in chat)
```

That's it. Hermes now has 8 ClickUp tools.

---

## Tools

| Tool | What it does |
|------|-------------|
| `clickup_list_spaces` | List all spaces in a team — discover your workspace |
| `clickup_list_lists` | List folders and lists inside a space |
| `clickup_list_tasks` | List tasks with status/assignee, filter by status or person |
| `clickup_get_task` | Full task details — description, custom fields, dependencies |
| `clickup_create_task` | Create a task in any list |
| `clickup_update_task` | Change status, reassign, rename, update description |
| `clickup_add_comment` | Post a comment on a task |
| `clickup_get_team_members` | Get user IDs for assignment (required for assignees) |

---

## Prerequisites

- **Hermes Agent** installed. Don't have it?
  ```bash
  curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
  ```
- **ClickUp API key** — see [Getting Your API Key](#getting-your-clickup-api-key) below.

---

## Install

### Option 1: Git clone (recommended)

```bash
git clone https://github.com/umar-rana/hermes-plugin-clickup.git ~/.hermes/plugins/clickup
hermes plugins enable clickup
```

### Option 2: Manual download

Download and extract the [latest release](https://github.com/umar-rana/hermes-plugin-clickup/releases) into `~/.hermes/plugins/clickup/`.

The directory should look like:

```
~/.hermes/plugins/clickup/
├── plugin.yaml
├── schemas.py
├── tools.py
└── __init__.py
```

### Option 3: Via pip (once published to PyPI)

```bash
pip install hermes-plugin-clickup
```

---

## Getting Your ClickUp API Key

1. Go to [ClickUp Settings → Apps](https://app.clickup.com/settings/apps)
2. Click **Generate API Token** (or copy an existing one)
3. Add it to `~/.hermes/.env`:

```bash
echo 'CLICKUP_API_KEY=pk_12345678_...' >> ~/.hermes/.env
```

> **Note:** Use the **personal API token**, not an OAuth app key. The token starts with `pk_`.

The plugin gates on this variable — tools won't appear until it's set. Hermes will prompt you for it during `hermes plugins enable clickup` if it's missing.

---

## Enable & Verify

```bash
# Enable the plugin
hermes plugins enable clickup

# Check it's listed
hermes plugins list --plain --no-bundled | grep clickup

# Restart to load the tools
#   In CLI/TUI: type /reset
#   Gateway:    hermes gateway restart
```

After restart, verify the tools are available by asking Hermes:

> "Show me my ClickUp spaces"

If Hermes can list your spaces, everything is working.

---

## Usage

Once enabled, Hermes can use ClickUp tools autonomously in any conversation.

### Example prompts

- *"Show me all tasks in the development pipeline"*
- *"What's Talha working on right now?"*
- *"Move the P0 security task to on staging"*
- *"Create a task 'Fix login timeout' in the backlog"*
- *"Who's assigned to CR-FEAT-FND-010?"*
- *"Post a comment on task 86bb2f213: CI is green, ready for review"*

### Ask Hermes to discover your workspace

```
"Map out my ClickUp workspace — show me teams, spaces, lists, and who's on the team"
```

Hermes will call `clickup_get_team_members` → `clickup_list_spaces` → `clickup_list_lists` → `clickup_list_tasks` and give you a complete picture.

---

## Automation: Cron Pipelines

The real power is autonomous pipelines. Combine ClickUp tools with Hermes cron jobs:

### PR → ClickUp sync (example)

```bash
hermes cron create "every 30m" \
  --prompt "Sweep GitHub PRs, cross-reference with ClickUp tasks by name.
            If CI is green, merge to staging and move task to 'on staging'.
            If CI is failing, comment on the task and move back to 'development'." \
  --skills smefoundation-continuity
```

### Daily standup (example)

```bash
hermes cron create "0 9 * * 1-5" \
  --prompt "List all tasks in development or review. Summarize:
            what was completed yesterday, what's active today, what's blocked.
            Send a concise report."
```

### Watchdog: flag stuck tasks

```bash
hermes cron create "every 4h" \
  --prompt "Check for tasks in 'review' status older than 24 hours.
            If any, comment: '🤖 This task has been in review for over 24 hours — needs attention.'"
```

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| "Plugin not enabled" | Run `hermes plugins enable clickup`, then `/reset` |
| Tools don't appear | Check `CLICKUP_API_KEY` is in `~/.hermes/.env`. Run `hermes plugins list` to confirm the plugin is enabled. Restart Hermes. |
| "HTTP 401" errors | API key is wrong or expired. Regenerate at ClickUp Settings → Apps. |
| "No teams found" | Verify your API key has access to the workspace. Try the key in a browser: `curl -H "Authorization: pk_..." https://api.clickup.com/api/v2/user` |
| Status update rejected | Status names are case-sensitive and must match the list's exact statuses. Use `clickup_list_tasks` first to see valid status names. |
| Assignee not working | ClickUp requires integer user IDs, not usernames. Use `clickup_get_team_members` first to resolve IDs. |

---

## Architecture

```
hermes_plugin_clickup/
├── plugin.yaml     # Manifest — tool names, env requirements (CLICKUP_API_KEY)
├── schemas.py      # JSON schemas — the LLM reads these to decide when to call each tool
├── tools.py        # Handlers — ClickUp REST API calls via urllib (stdlib)
└── __init__.py     # Package entry point, re-exports register_tools/register_hooks
```

- **Zero external dependencies** — uses only Python standard library (`urllib`, `json`, `os`)
- **No hardcoded keys** — API key from `CLICKUP_API_KEY` environment variable only
- **Gated loading** — plugin disabled until key is set; tools invisible to the LLM
- **No network calls except** to `api.clickup.com`

---

## Security

- API key read from environment variable only — never stored in code, config, or git
- `requires_env: [CLICKUP_API_KEY]` in `plugin.yaml` — Hermes prompts for the key on install, plugin stays disabled until it's set
- All HTTP calls go exclusively to `https://api.clickup.com`
- MIT licensed — audit the source, it's ~350 lines of Python

---

## Contributing

Issues and PRs welcome. The plugin follows the [Hermes Plugin SDK](https://hermes-agent.nousresearch.com/docs/developer-guide/plugins) conventions.

To test locally:

```bash
python3 -c "
import json, os
os.environ['CLICKUP_API_KEY'] = 'pk_your_test_key'
from hermes_plugin_clickup.tools import clickup_get_team_members
print(json.dumps(json.loads(clickup_get_team_members({})), indent=2))
"
```

## License

MIT © [Umar Rana](https://github.com/umar-rana)