"""Tests for core/cli_chat.py — prompt-message converters and CliChat helpers."""

import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from types import SimpleNamespace

from core.cli_chat import (
    convert_prompt_message_to_message_param,
    convert_prompt_messages_to_message_params,
    CliChat,
)


# ── convert_prompt_message_to_message_param ────────────────────────────

class TestConvertPromptMessageToMessageParam:
    def test_text_content_dict(self):
        msg = SimpleNamespace(role="user", content={"type": "text", "text": "hello"})
        result = convert_prompt_message_to_message_param(msg)
        assert result == {"role": "user", "content": "hello"}

    def test_text_content_object(self):
        content = SimpleNamespace(type="text", text="world")
        msg = SimpleNamespace(role="user", content=content)
        result = convert_prompt_message_to_message_param(msg)
        assert result == {"role": "user", "content": "world"}

    def test_assistant_role_mapping(self):
        msg = SimpleNamespace(role="assistant", content={"type": "text", "text": "ok"})
        result = convert_prompt_message_to_message_param(msg)
        assert result["role"] == "assistant"

    def test_non_user_role_maps_to_assistant(self):
        msg = SimpleNamespace(role="system", content={"type": "text", "text": "x"})
        result = convert_prompt_message_to_message_param(msg)
        assert result["role"] == "assistant"

    def test_list_of_text_blocks(self):
        blocks = [
            {"type": "text", "text": "aaa"},
            {"type": "text", "text": "bbb"},
        ]
        msg = SimpleNamespace(role="user", content=blocks)
        result = convert_prompt_message_to_message_param(msg)
        assert result["role"] == "user"
        assert len(result["content"]) == 2
        assert result["content"][0] == {"type": "text", "text": "aaa"}

    def test_list_of_text_block_objects(self):
        blocks = [
            SimpleNamespace(type="text", text="x"),
            SimpleNamespace(type="image", url="http://img"),
        ]
        msg = SimpleNamespace(role="user", content=blocks)
        result = convert_prompt_message_to_message_param(msg)
        # Only text blocks should be included
        assert len(result["content"]) == 1
        assert result["content"][0]["text"] == "x"

    def test_empty_list_returns_empty_content(self):
        msg = SimpleNamespace(role="user", content=[])
        result = convert_prompt_message_to_message_param(msg)
        assert result == {"role": "user", "content": ""}

    def test_string_content_fallback(self):
        msg = SimpleNamespace(role="user", content="just a string")
        result = convert_prompt_message_to_message_param(msg)
        assert result == {"role": "user", "content": ""}

    def test_non_text_dict_falls_through(self):
        msg = SimpleNamespace(role="user", content={"type": "image", "url": "x"})
        result = convert_prompt_message_to_message_param(msg)
        # Not a text type, so it falls through to the end
        assert result == {"role": "user", "content": ""}


# ── convert_prompt_messages_to_message_params ──────────────────────────

class TestConvertPromptMessagesToMessageParams:
    def test_converts_multiple_messages(self):
        msgs = [
            SimpleNamespace(role="user", content={"type": "text", "text": "a"}),
            SimpleNamespace(role="assistant", content={"type": "text", "text": "b"}),
        ]
        result = convert_prompt_messages_to_message_params(msgs)
        assert len(result) == 2
        assert result[0]["content"] == "a"
        assert result[1]["content"] == "b"

    def test_empty_list(self):
        assert convert_prompt_messages_to_message_params([]) == []


# ── CliChat._extract_resources ─────────────────────────────────────────

class TestCliChatExtractResources:
    @pytest.fixture
    def cli_chat(self):
        doc_client = AsyncMock()
        claude = MagicMock()
        chat = CliChat(
            doc_client=doc_client,
            clients={"doc_client": doc_client},
            claude_service=claude,
        )
        return chat

    @pytest.mark.asyncio
    async def test_extracts_mentioned_docs(self, cli_chat):
        cli_chat.doc_client.read_resource = AsyncMock(
            side_effect=lambda uri: (
                ["report.pdf", "plan.md"]
                if uri == "docs://documents"
                else f"content of {uri.split('/')[-1]}"
            )
        )
        result = await cli_chat._extract_resources("Tell me about @report.pdf")
        assert "report.pdf" in result
        assert "content of report.pdf" in result

    @pytest.mark.asyncio
    async def test_no_mentions_returns_empty(self, cli_chat):
        cli_chat.doc_client.read_resource = AsyncMock(
            side_effect=lambda uri: [] if "documents" == uri.split("/")[-1] else ""
        )
        result = await cli_chat._extract_resources("hello world")
        assert result == ""

    @pytest.mark.asyncio
    async def test_unknown_mention_ignored(self, cli_chat):
        cli_chat.doc_client.read_resource = AsyncMock(
            side_effect=lambda uri: (
                ["report.pdf"]
                if uri == "docs://documents"
                else "content"
            )
        )
        result = await cli_chat._extract_resources("@unknown.txt")
        assert result == ""


# ── CliChat._process_command ───────────────────────────────────────────

class TestCliChatProcessCommand:
    @pytest.fixture
    def cli_chat(self):
        doc_client = AsyncMock()
        claude = MagicMock()
        chat = CliChat(
            doc_client=doc_client,
            clients={"doc_client": doc_client},
            claude_service=claude,
        )
        return chat

    @pytest.mark.asyncio
    async def test_non_command_returns_false(self, cli_chat):
        result = await cli_chat._process_command("hello")
        assert result is False

    @pytest.mark.asyncio
    async def test_command_appends_messages(self, cli_chat):
        prompt_msg = SimpleNamespace(
            role="user",
            content={"type": "text", "text": "Reformat doc"},
        )
        cli_chat.doc_client.get_prompt = AsyncMock(return_value=[prompt_msg])
        result = await cli_chat._process_command("/format deposition.md")
        assert result is True
        assert len(cli_chat.messages) >= 1
