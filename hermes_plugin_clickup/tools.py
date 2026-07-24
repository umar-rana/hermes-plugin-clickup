"""Tool handlers for ClickUp plugin — the code that runs when the LLM calls each tool.

Each handler:
  1. Receives args (dict) — the parameters the LLM passed
  2. Calls the ClickUp REST API
  3. Returns a JSON string — ALWAYS, even on error
  4. Accepts **kwargs for forward compatibility
"""

import json
import os
import urllib.request
import urllib.error
import urllib.parse

BASE_URL = "https://api.clickup.com/api/v2"


def _api_key() -> str:
    """Resolve ClickUp API key from environment."""
    return os.environ.get("CLICKUP_API_KEY") or os.environ.get("CLICKUP_KEY") or ""


def _req(method: str, path: str, body: dict | None = None) -> dict:
    """Make a ClickUp API request. Returns parsed JSON or error dict."""
    url = f"{BASE_URL}{path}"
    data = None
    headers = {
        "Authorization": _api_key(),
        "Accept": "application/json",
    }

    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            # 204 No Content — success with no body
            if resp.status == 204:
                return {"ok": True}
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {"ok": True}
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        try:
            detail = json.loads(body)
        except json.JSONDecodeError:
            detail = {"raw": body[:500]}
        return {"error": f"HTTP {e.code}", "detail": detail}
    except urllib.error.URLError as e:
        return {"error": f"Connection failed: {e.reason}"}
    except Exception as e:
        return {"error": str(e)}


# ──────────────────────────────────────────────
# Tool handlers
# ──────────────────────────────────────────────


def clickup_list_spaces(args: dict, **kwargs) -> str:
    """List all spaces in a team."""
    team_id = args.get("team_id", "").strip()

    # If no team_id, discover the first team
    if not team_id:
        teams_resp = _req("GET", "/team")
        if "error" in teams_resp:
            return json.dumps(teams_resp)
        teams = teams_resp.get("teams", [])
        if not teams:
            return json.dumps({"error": "No teams found. Check your API key."})
        team_id = teams[0]["id"]

    result = _req("GET", f"/team/{team_id}/space")
    if "error" in result:
        return json.dumps(result)

    spaces = result.get("spaces", [])
    summary = [
        {"id": s["id"], "name": s["name"]}
        for s in spaces
    ]
    return json.dumps({"team_id": team_id, "spaces": summary})


def clickup_list_lists(args: dict, **kwargs) -> str:
    """List folders and folderless lists in a space."""
    space_id = args["space_id"].strip()
    output = {"space_id": space_id, "folders": [], "folderless_lists": []}

    # Folders
    folders_resp = _req("GET", f"/space/{space_id}/folder")
    if "error" not in folders_resp:
        for f in folders_resp.get("folders", []):
            folder_entry = {"id": f["id"], "name": f["name"], "lists": []}
            # Lists inside folder
            folder_lists_resp = _req("GET", f"/folder/{f['id']}/list")
            if "error" not in folder_lists_resp:
                for lst in folder_lists_resp.get("lists", []):
                    folder_entry["lists"].append({"id": lst["id"], "name": lst["name"]})
            output["folders"].append(folder_entry)

    # Folderless lists
    lists_resp = _req("GET", f"/space/{space_id}/list")
    if "error" not in lists_resp:
        for lst in lists_resp.get("lists", []):
            output["folderless_lists"].append({"id": lst["id"], "name": lst["name"]})

    return json.dumps(output)


def clickup_list_tasks(args: dict, **kwargs) -> str:
    """List tasks in a ClickUp list, with optional filters."""
    list_id = args["list_id"].strip()
    include_closed = args.get("include_closed", False)
    status_filter = (args.get("status_filter") or "").strip().lower()
    assignee_filter = (args.get("assignee_filter") or "").strip().lower()

    params = urllib.parse.urlencode({
        "subtasks": "true",
        "include_closed": str(include_closed).lower(),
    })
    result = _req("GET", f"/list/{list_id}/task?{params}")

    if "error" in result:
        return json.dumps(result)

    tasks = result.get("tasks", [])
    summary = []
    for t in tasks:
        s = t.get("status", {}).get("status", "?")
        assignees = [a.get("username", "?") for a in t.get("assignees", [])]
        assignee_str = ", ".join(assignees)

        # Apply filters
        if status_filter and s.lower() != status_filter:
            continue
        if assignee_filter and not any(assignee_filter in a.lower() for a in assignees):
            continue

        summary.append({
            "id": t["id"],
            "name": t["name"],
            "status": s,
            "assignees": assignee_str,
            "url": t.get("url", ""),
        })

    return json.dumps({
        "list_id": list_id,
        "total": len(summary),
        "tasks": summary,
    })


def clickup_get_task(args: dict, **kwargs) -> str:
    """Get full details of a single task."""
    task_id = args["task_id"].strip()
    result = _req("GET", f"/task/{task_id}")

    if "error" in result:
        return json.dumps(result)

    t = result
    return json.dumps({
        "id": t.get("id"),
        "name": t.get("name"),
        "status": t.get("status", {}).get("status", "?"),
        "description": t.get("description", ""),
        "assignees": [
            {"id": a.get("id"), "username": a.get("username")}
            for a in t.get("assignees", [])
        ],
        "tags": [tag.get("name") for tag in t.get("tags", [])],
        "list": t.get("list", {}).get("name", "?"),
        "url": t.get("url", ""),
        "custom_fields": t.get("custom_fields", []),
        "linked_tasks": t.get("linked_tasks", []),
        "dependencies": t.get("dependencies", []),
    })


def clickup_create_task(args: dict, **kwargs) -> str:
    """Create a new task in a ClickUp list."""
    list_id = args["list_id"].strip()
    name = args["name"].strip()
    body = {"name": name}

    if args.get("status"):
        body["status"] = args["status"]
    if args.get("description"):
        body["description"] = args["description"]
    if args.get("assignees"):
        body["assignees"] = args["assignees"]

    result = _req("POST", f"/list/{list_id}/task", body)

    if "error" in result:
        return json.dumps(result)

    return json.dumps({
        "ok": True,
        "task": {
            "id": result.get("id"),
            "name": result.get("name"),
            "url": result.get("url"),
        },
    })


def clickup_update_task(args: dict, **kwargs) -> str:
    """Update an existing task — status, name, assignees, description."""
    task_id = args["task_id"].strip()
    body = {}

    if args.get("status"):
        body["status"] = args["status"]
    if args.get("name"):
        body["name"] = args["name"]
    if args.get("description") is not None:
        body["description"] = args["description"]

    # Assignee management
    assignees = {}
    if args.get("add_assignees"):
        assignees["add"] = args["add_assignees"]
    if args.get("remove_assignees"):
        assignees["rem"] = args["remove_assignees"]
    if args.get("set_assignees"):
        body["assignees"] = args["set_assignees"]  # Direct replace
    elif assignees:
        body["assignees"] = assignees

    if not body:
        return json.dumps({"error": "No fields to update — provide at least one of: status, name, description, assignees"})

    result = _req("PUT", f"/task/{task_id}", body)

    if "error" in result:
        return json.dumps(result)

    return json.dumps({
        "ok": True,
        "task_id": task_id,
        "updated_fields": list(body.keys()),
    })


def clickup_add_comment(args: dict, **kwargs) -> str:
    """Add a comment to a ClickUp task."""
    task_id = args["task_id"].strip()
    text = args["text"].strip()

    result = _req("POST", f"/task/{task_id}/comment", {"comment_text": text})

    if "error" in result:
        return json.dumps(result)

    return json.dumps({
        "ok": True,
        "task_id": task_id,
        "comment_id": result.get("id"),
    })


def clickup_get_team_members(args: dict, **kwargs) -> str:
    """Get team members — resolves user IDs needed for task assignment."""
    team_id = args.get("team_id", "").strip()

    if team_id:
        # Single team
        result = _req("GET", f"/team/{team_id}")
        if "error" in result:
            return json.dumps(result)
        team = result.get("team", result)
        members = team.get("members", [])
        return json.dumps({
            "team_id": team.get("id"),
            "team_name": team.get("name"),
            "members": [
                {
                    "user_id": m["user"]["id"],
                    "username": m["user"].get("username", "?"),
                    "email": m["user"].get("email", ""),
                }
                for m in members
            ],
        })

    # All teams
    teams_resp = _req("GET", "/team")
    if "error" in teams_resp:
        return json.dumps(teams_resp)

    all_teams = []
    for team in teams_resp.get("teams", []):
        detail = _req("GET", f"/team/{team['id']}")
        if "error" in detail:
            continue
        t = detail.get("team", detail)
        all_teams.append({
            "team_id": t.get("id"),
            "team_name": t.get("name"),
            "members": [
                {
                    "user_id": m["user"]["id"],
                    "username": m["user"].get("username", "?"),
                    "email": m["user"].get("email", ""),
                }
                for m in t.get("members", [])
            ],
        })

    return json.dumps({"teams": all_teams})


# ──────────────────────────────────────────────
# Registration — called by Hermes plugin loader
# ──────────────────────────────────────────────

def register_tools(register):
    """Register all ClickUp tools with Hermes."""
    from .schemas import (
        CLICKUP_LIST_SPACES,
        CLICKUP_LIST_LISTS,
        CLICKUP_LIST_TASKS,
        CLICKUP_GET_TASK,
        CLICKUP_CREATE_TASK,
        CLICKUP_UPDATE_TASK,
        CLICKUP_ADD_COMMENT,
        CLICKUP_GET_TEAM_MEMBERS,
    )

    register(CLICKUP_LIST_SPACES, clickup_list_spaces)
    register(CLICKUP_LIST_LISTS, clickup_list_lists)
    register(CLICKUP_LIST_TASKS, clickup_list_tasks)
    register(CLICKUP_GET_TASK, clickup_get_task)
    register(CLICKUP_CREATE_TASK, clickup_create_task)
    register(CLICKUP_UPDATE_TASK, clickup_update_task)
    register(CLICKUP_ADD_COMMENT, clickup_add_comment)
    register(CLICKUP_GET_TEAM_MEMBERS, clickup_get_team_members)


def register_hooks(register):
    """Register any lifecycle hooks."""
    pass  # No hooks for now — add post_tool_call logging here later