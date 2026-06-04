"""Tests for mcp_client.py — MCPClient session management and read_resource."""

import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from types import SimpleNamespace

from mcp_client import MCPClient


# ── MCPClient.session() ───────────────────────────────────────────────

class TestMCPClientSession:
    def test_raises_when_not_connected(self):
        client = MCPClient(command="python", args=["server.py"])
        with pytest.raises(ConnectionError, match="not initialized"):
            client.session()

    def test_returns_session_when_set(self):
        client = MCPClient(command="python", args=["server.py"])
        fake_session = MagicMock()
        client._session = fake_session
        assert client.session() is fake_session


# ── MCPClient.__init__ ────────────────────────────────────────────────

class TestMCPClientInit:
    def test_stores_command_and_args(self):
        client = MCPClient(command="uv", args=["run", "server.py"])
        assert client._command == "uv"
        assert client._args == ["run", "server.py"]

    def test_env_defaults_to_none(self):
        client = MCPClient(command="python", args=[])
        assert client._env is None

    def test_env_can_be_set(self):
        env = {"KEY": "VALUE"}
        client = MCPClient(command="python", args=[], env=env)
        assert client._env == env


# ── MCPClient.read_resource ──────────────────────────────────────────

class TestReadResource:
    @pytest.mark.asyncio
    async def test_json_resource(self):
        from mcp.types import TextResourceContents

        client = MCPClient(command="python", args=[])
        fake_session = AsyncMock()

        json_data = ["report.pdf", "plan.md"]
        text_resource = TextResourceContents(
            uri="docs://documents",
            text=json.dumps(json_data),
            mimeType="application/json",
        )

        fake_result = SimpleNamespace(contents=[text_resource])
        fake_session.read_resource = AsyncMock(return_value=fake_result)
        client._session = fake_session

        result = await client.read_resource("docs://documents")
        assert result == json_data

    @pytest.mark.asyncio
    async def test_plain_text_resource(self):
        from mcp.types import TextResourceContents

        client = MCPClient(command="python", args=[])
        fake_session = AsyncMock()

        text_resource = TextResourceContents(
            uri="docs://documents/report.pdf",
            text="Some document content",
            mimeType="text/plain",
        )

        fake_result = SimpleNamespace(contents=[text_resource])
        fake_session.read_resource = AsyncMock(return_value=fake_result)
        client._session = fake_session

        result = await client.read_resource("docs://documents/report.pdf")
        assert result == "Some document content"


# ── MCPClient.list_tools / call_tool / list_prompts / get_prompt ─────

class TestMCPClientDelegation:
    @pytest.mark.asyncio
    async def test_list_tools_delegates(self):
        client = MCPClient(command="python", args=[])
        fake_session = AsyncMock()
        fake_tools = [SimpleNamespace(name="tool1")]
        fake_session.list_tools = AsyncMock(
            return_value=SimpleNamespace(tools=fake_tools)
        )
        client._session = fake_session

        result = await client.list_tools()
        assert result == fake_tools

    @pytest.mark.asyncio
    async def test_call_tool_delegates(self):
        client = MCPClient(command="python", args=[])
        fake_session = AsyncMock()
        expected = SimpleNamespace(content=[], isError=False)
        fake_session.call_tool = AsyncMock(return_value=expected)
        client._session = fake_session

        result = await client.call_tool("read_doc", {"doc_id": "a.md"})
        assert result is expected

    @pytest.mark.asyncio
    async def test_list_prompts_delegates(self):
        client = MCPClient(command="python", args=[])
        fake_session = AsyncMock()
        fake_prompts = [SimpleNamespace(name="format")]
        fake_session.list_prompts = AsyncMock(
            return_value=SimpleNamespace(prompts=fake_prompts)
        )
        client._session = fake_session

        result = await client.list_prompts()
        assert result == fake_prompts

    @pytest.mark.asyncio
    async def test_get_prompt_delegates(self):
        client = MCPClient(command="python", args=[])
        fake_session = AsyncMock()
        fake_messages = [SimpleNamespace(role="user", content="Reformat")]
        fake_session.get_prompt = AsyncMock(
            return_value=SimpleNamespace(messages=fake_messages)
        )
        client._session = fake_session

        result = await client.get_prompt("format", {"doc_id": "a.md"})
        assert result == fake_messages


# ── MCPClient.cleanup ─────────────────────────────────────────────────

class TestMCPClientCleanup:
    @pytest.mark.asyncio
    async def test_cleanup_resets_session(self):
        client = MCPClient(command="python", args=[])
        client._session = MagicMock()
        client._exit_stack = AsyncMock()

        await client.cleanup()
        assert client._session is None
