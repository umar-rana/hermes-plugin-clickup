"""Tool schemas for ClickUp plugin — what the LLM reads to decide when to call each tool."""

CLICKUP_LIST_SPACES = {
    "name": "clickup_list_spaces",
    "description": (
        "List all ClickUp spaces in a team. Use this to discover the workspace "
        "structure — which spaces exist and their IDs — before drilling into "
        "lists and tasks. Team ID is optional; if omitted, the first available "
        "team is used."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "team_id": {
                "type": "string",
                "description": "ClickUp team ID (optional — defaults to first team). Find with clickup_get_team_members first if unknown.",
            },
        },
        "required": [],
    },
}

CLICKUP_LIST_LISTS = {
    "name": "clickup_list_lists",
    "description": (
        "List all lists (and folders containing lists) in a ClickUp space. "
        "Use this to find the list IDs you need for clickup_list_tasks or "
        "clickup_create_task. Returns both folderless lists and lists inside folders."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "space_id": {
                "type": "string",
                "description": "ClickUp space ID (from clickup_list_spaces).",
            },
        },
        "required": ["space_id"],
    },
}

CLICKUP_LIST_TASKS = {
    "name": "clickup_list_tasks",
    "description": (
        "List tasks in a ClickUp list. Returns task name, status, assignees, "
        "and IDs. Use this to see what's in a pipeline, find tasks by status, "
        "or discover task IDs for updates. Optionally filter by status name "
        "(e.g. 'review', 'in development') or assignee."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "list_id": {
                "type": "string",
                "description": "ClickUp list ID (from clickup_list_lists).",
            },
            "include_closed": {
                "type": "boolean",
                "description": "Include completed/cancelled tasks. Default false.",
            },
            "status_filter": {
                "type": "string",
                "description": "Optional — only return tasks with this exact status name (e.g. 'review', 'on staging').",
            },
            "assignee_filter": {
                "type": "string",
                "description": "Optional — only return tasks assigned to this username (e.g. 'Talha', 'Umar Rana').",
            },
        },
        "required": ["list_id"],
    },
}

CLICKUP_GET_TASK = {
    "name": "clickup_get_task",
    "description": (
        "Get full details of a single ClickUp task: name, description, status, "
        "assignees, tags, custom fields, dependencies, and linked tasks. "
        "Use this when you need the complete picture before updating or commenting."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "task_id": {
                "type": "string",
                "description": "ClickUp task ID (e.g. '86badn5t0'). Use clickup_list_tasks to find it.",
            },
        },
        "required": ["task_id"],
    },
}

CLICKUP_CREATE_TASK = {
    "name": "clickup_create_task",
    "description": (
        "Create a new task in a ClickUp list. Set name, status, description, "
        "and assignees in one call. Use this to add work items to a pipeline "
        "or create follow-up tasks from review feedback."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "list_id": {
                "type": "string",
                "description": "ClickUp list ID to create the task in.",
            },
            "name": {
                "type": "string",
                "description": "Task name/title.",
            },
            "status": {
                "type": "string",
                "description": "Initial status (e.g. 'todo', 'backlog'). Must match the list's configured statuses exactly.",
            },
            "description": {
                "type": "string",
                "description": "Optional task description (markdown supported).",
            },
            "assignees": {
                "type": "array",
                "items": {"type": "integer"},
                "description": "Optional list of ClickUp user IDs to assign. Get IDs from clickup_get_team_members.",
            },
        },
        "required": ["list_id", "name"],
    },
}

CLICKUP_UPDATE_TASK = {
    "name": "clickup_update_task",
    "description": (
        "Update an existing ClickUp task. Change status (e.g. move from 'review' "
        "to 'on staging'), reassign to different developers, update the name, "
        "or modify the description. Only include fields you want to change — "
        "omitted fields are left as-is."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "task_id": {
                "type": "string",
                "description": "ClickUp task ID to update.",
            },
            "status": {
                "type": "string",
                "description": "New status. Must match the list's configured statuses exactly (case-sensitive).",
            },
            "name": {
                "type": "string",
                "description": "New task name (optional).",
            },
            "description": {
                "type": "string",
                "description": "New task description (optional, markdown supported).",
            },
            "add_assignees": {
                "type": "array",
                "items": {"type": "integer"},
                "description": "User IDs to add as assignees (appends, doesn't replace).",
            },
            "remove_assignees": {
                "type": "array",
                "items": {"type": "integer"},
                "description": "User IDs to remove from assignees.",
            },
            "set_assignees": {
                "type": "array",
                "items": {"type": "integer"},
                "description": "User IDs to set as the ONLY assignees (replaces all existing).",
            },
        },
        "required": ["task_id"],
    },
}

CLICKUP_ADD_COMMENT = {
    "name": "clickup_add_comment",
    "description": (
        "Add a comment to a ClickUp task. Use this to post review results, "
        "CI status updates, PR links, or any feedback on a task. "
        "Comments should be prefixed with '🤖 Aion:' when posting on behalf "
        "of the Hermes agent to distinguish from human comments."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "task_id": {
                "type": "string",
                "description": "ClickUp task ID to comment on.",
            },
            "text": {
                "type": "string",
                "description": "Comment text (markdown supported). Prefix with '🤖 Aion:' for agent-authored comments.",
            },
        },
        "required": ["task_id", "text"],
    },
}

CLICKUP_GET_TEAM_MEMBERS = {
    "name": "clickup_get_team_members",
    "description": (
        "Get all members of a ClickUp team with their user IDs, usernames, "
        "and emails. Use this to resolve who to assign tasks to — ClickUp "
        "requires integer user IDs for assignment, not usernames. Team ID "
        "is optional; if omitted, returns all available teams and their members."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "team_id": {
                "type": "string",
                "description": "Optional ClickUp team ID. Omit to list all teams with members.",
            },
        },
        "required": [],
    },
}