"""Tests for core/tools.py — ToolManager helpers."""

import json
import pytest
from unittest.mock import AsyncMock, MagicMock
from types import SimpleNamespace

from core.tools import ToolManager


# ── _build_tool_result_part ────────────────────────────────────────────

class TestBuildToolResultPart:
    def test_success(self):
        result = ToolManager._build_tool_result_part("id-1", "output text", "success")
        assert result == {
            "tool_use_id": "id-1",
            "type": "tool_result",
            "content": "output text",
            "is_error": False,
        }

    def test_error(self):
        result = ToolManager._build_tool_result_part("id-2", "err", "error")
        assert result["is_error"] is True
        assert result["content"] == "err"

    def test_preserves_tool_use_id(self):
        result = ToolManager._build_tool_result_part("abc-xyz", "", "success")
        assert result["tool_use_id"] == "abc-xyz"


# ── get_all_tools ─────────────────────────────────────────────────────

class TestGetAllTools:
    @pytest.mark.asyncio
    async def test_aggregates_tools_from_multiple_clients(self):
        tool_a = SimpleNamespace(
            name="tool_a", description="desc_a", inputSchema={"type": "object"}
        )
        tool_b = SimpleNamespace(
            name="tool_b", description="desc_b", inputSchema={"type": "object"}
        )
        client1 = AsyncMock()
        client1.list_tools = AsyncMock(return_value=[tool_a])
        client2 = AsyncMock()
        client2.list_tools = AsyncMock(return_value=[tool_b])

        tools = await ToolManager.get_all_tools({"c1": client1, "c2": client2})
        names = [t["name"] for t in tools]
        assert "tool_a" in names
        assert "tool_b" in names

    @pytest.mark.asyncio
    async def test_empty_clients(self):
        tools = await ToolManager.get_all_tools({})
        assert tools == []


# ── _find_client_with_tool ─────────────────────────────────────────────

class TestFindClientWithTool:
    @pytest.mark.asyncio
    async def test_finds_correct_client(self):
        tool = SimpleNamespace(name="my_tool")
        client1 = AsyncMock()
        client1.list_tools = AsyncMock(return_value=[])
        client2 = AsyncMock()
        client2.list_tools = AsyncMock(return_value=[tool])

        found = await ToolManager._find_client_with_tool([client1, client2], "my_tool")
        assert found is client2

    @pytest.mark.asyncio
    async def test_returns_none_if_not_found(self):
        client = AsyncMock()
        client.list_tools = AsyncMock(return_value=[])
        found = await ToolManager._find_client_with_tool([client], "missing_tool")
        assert found is None


# ── execute_tool_requests ──────────────────────────────────────────────

class TestExecuteToolRequests:
    @pytest.mark.asyncio
    async def test_tool_not_found_returns_error(self):
        tool_block = SimpleNamespace(
            type="tool_use", id="tu-1", name="unknown", input={}
        )
        message = SimpleNamespace(content=[tool_block])
        client = AsyncMock()
        client.list_tools = AsyncMock(return_value=[])

        results = await ToolManager.execute_tool_requests({"c": client}, message)
        assert len(results) == 1
        assert results[0]["is_error"] is True
        assert "Could not find" in results[0]["content"]

    @pytest.mark.asyncio
    async def test_successful_tool_call(self):
        from mcp.types import TextContent

        tool_model = SimpleNamespace(name="read_doc")
        tool_block = SimpleNamespace(
            type="tool_use", id="tu-2", name="read_doc", input={"doc_id": "a.md"}
        )
        text_block = TextContent(type="text", text="doc contents")
        call_result = SimpleNamespace(content=[text_block], isError=False)

        client = AsyncMock()
        client.list_tools = AsyncMock(return_value=[tool_model])
        client.call_tool = AsyncMock(return_value=call_result)

        message = SimpleNamespace(content=[tool_block])
        results = await ToolManager.execute_tool_requests({"c": client}, message)
        assert len(results) == 1
        assert results[0]["is_error"] is False
        parsed = json.loads(results[0]["content"])
        assert "doc contents" in parsed

    @pytest.mark.asyncio
    async def test_ignores_non_tool_use_blocks(self):
        text_block = SimpleNamespace(type="text", text="hello")
        message = SimpleNamespace(content=[text_block])
        results = await ToolManager.execute_tool_requests({}, message)
        assert results == []

    @pytest.mark.asyncio
    async def test_tool_call_exception_surfaces(self):
        """The except block in execute_tool_requests references ``tool_output``
        before it is assigned, so an exception from ``call_tool`` propagates
        as an ``UnboundLocalError``.  This test documents that bug."""
        tool_model = SimpleNamespace(name="broken_tool")
        tool_block = SimpleNamespace(
            type="tool_use", id="tu-3", name="broken_tool", input={}
        )

        client = AsyncMock()
        client.list_tools = AsyncMock(return_value=[tool_model])
        client.call_tool = AsyncMock(side_effect=RuntimeError("boom"))

        message = SimpleNamespace(content=[tool_block])
        with pytest.raises((RuntimeError, UnboundLocalError)):
            await ToolManager.execute_tool_requests({"c": client}, message)
