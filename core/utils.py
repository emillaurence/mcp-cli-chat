"""Shared utilities used across the MCP CLI Chat codebase."""

import asyncio
import sys
from typing import Any, Optional


def get_field(obj: Any, field: str, default: Any = None) -> Any:
    """Extract a field from a dict or an object with attributes."""
    if isinstance(obj, dict):
        return obj.get(field, default)
    return getattr(obj, field, default)


def configure_event_loop() -> None:
    """Set the Windows-compatible event loop policy when needed."""
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())


def parse_slash_command(text: str) -> Optional[tuple[str, list[str]]]:
    """Parse ``/command arg1 arg2`` text.

    Returns ``(command, remaining_parts)`` or ``None`` if *text* does not
    start with ``/``.
    """
    if not text.startswith("/"):
        return None
    parts = text[1:].split()
    command = parts[0] if parts else ""
    return command, parts[1:]


def build_prompt_dict(prompts: list) -> dict:
    """Build a ``{name: prompt}`` lookup from a list of prompt objects."""
    return {prompt.name: prompt for prompt in prompts}
