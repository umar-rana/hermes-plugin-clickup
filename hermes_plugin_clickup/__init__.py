"""Hermes ClickUp Plugin — agentic project management for ClickUp.

Provides 8 tools that give Hermes Agent full control over ClickUp:
    clickup_list_spaces, clickup_list_lists, clickup_list_tasks,
    clickup_get_task, clickup_create_task, clickup_update_task,
    clickup_add_comment, clickup_get_team_members
"""

from .tools import register_tools, register_hooks

__all__ = ["register_tools", "register_hooks"]