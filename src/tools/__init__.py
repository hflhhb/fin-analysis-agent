"""Tools module.

Note: Deep Agents has built-in skill loading via SkillsMiddleware.
Custom tools can be added here as needed.
"""

from typing import List


def get_all_tools() -> List:
    """
    Get all available custom tools for the agent.

    Deep Agents already provides built-in tools:
    - write_todos: Task planning
    - ls, read_file, write_file, edit_file, glob, grep: File operations
    - task: Subagent delegation

    Returns:
        List of custom tool instances
    """
    return []


__all__ = ["get_all_tools"]
