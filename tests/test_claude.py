"""Tests for core/claude.py — Claude wrapper helpers."""

import pytest
from unittest.mock import MagicMock, patch
from types import SimpleNamespace

from core.claude import Claude


@pytest.fixture
def claude():
    with patch("core.claude.Anthropic"):
        return Claude(model="claude-test")


# ── add_user_message ───────────────────────────────────────────────────

class TestAddUserMessage:
    def test_appends_from_string(self, claude):
        messages = []
        claude.add_user_message(messages, "hello")
        assert messages == [{"role": "user", "content": "hello"}]

    def test_appends_from_message_object(self, claude):
        from anthropic.types import Message

        content_blocks = [SimpleNamespace(type="text", text="hi")]
        fake_msg = MagicMock(spec=Message)
        fake_msg.content = content_blocks

        messages = []
        claude.add_user_message(messages, fake_msg)
        assert messages[0]["role"] == "user"
        assert messages[0]["content"] == content_blocks

    def test_appends_list_content(self, claude):
        parts = [{"type": "text", "text": "a"}, {"type": "text", "text": "b"}]
        messages = []
        claude.add_user_message(messages, parts)
        assert messages[0]["content"] == parts


# ── add_assistant_message ──────────────────────────────────────────────

class TestAddAssistantMessage:
    def test_appends_from_string(self, claude):
        messages = []
        claude.add_assistant_message(messages, "reply")
        assert messages == [{"role": "assistant", "content": "reply"}]

    def test_appends_from_message_object(self, claude):
        from anthropic.types import Message

        fake_msg = MagicMock(spec=Message)
        fake_msg.content = "bot reply"
        messages = []
        claude.add_assistant_message(messages, fake_msg)
        assert messages[0]["role"] == "assistant"
        assert messages[0]["content"] == "bot reply"


# ── text_from_message ─────────────────────────────────────────────────

class TestTextFromMessage:
    def test_extracts_text_blocks(self, claude):
        blocks = [
            SimpleNamespace(type="text", text="Hello"),
            SimpleNamespace(type="tool_use", id="x", name="y", input={}),
            SimpleNamespace(type="text", text="World"),
        ]
        msg = SimpleNamespace(content=blocks)
        result = claude.text_from_message(msg)
        assert result == "Hello\nWorld"

    def test_empty_content(self, claude):
        msg = SimpleNamespace(content=[])
        assert claude.text_from_message(msg) == ""

    def test_no_text_blocks(self, claude):
        blocks = [SimpleNamespace(type="tool_use", id="a", name="b", input={})]
        msg = SimpleNamespace(content=blocks)
        assert claude.text_from_message(msg) == ""


# ── chat ───────────────────────────────────────────────────────────────

class TestChat:
    def test_basic_call(self, claude):
        expected = MagicMock()
        claude.client.messages.create = MagicMock(return_value=expected)

        result = claude.chat(messages=[{"role": "user", "content": "hi"}])
        assert result is expected
        claude.client.messages.create.assert_called_once()

    def test_includes_system_when_provided(self, claude):
        claude.client.messages.create = MagicMock(return_value=MagicMock())
        claude.chat(
            messages=[{"role": "user", "content": "hi"}],
            system="You are helpful.",
        )
        call_kwargs = claude.client.messages.create.call_args[1]
        assert call_kwargs["system"] == "You are helpful."

    def test_includes_tools_when_provided(self, claude):
        claude.client.messages.create = MagicMock(return_value=MagicMock())
        tools = [{"name": "t", "description": "d", "input_schema": {}}]
        claude.chat(
            messages=[{"role": "user", "content": "hi"}],
            tools=tools,
        )
        call_kwargs = claude.client.messages.create.call_args[1]
        assert call_kwargs["tools"] == tools

    def test_thinking_mode(self, claude):
        claude.client.messages.create = MagicMock(return_value=MagicMock())
        claude.chat(
            messages=[{"role": "user", "content": "hi"}],
            thinking=True,
            thinking_budget=2048,
        )
        call_kwargs = claude.client.messages.create.call_args[1]
        assert call_kwargs["thinking"]["type"] == "enabled"
        assert call_kwargs["thinking"]["budget_tokens"] == 2048

    def test_no_tools_no_system_no_thinking(self, claude):
        claude.client.messages.create = MagicMock(return_value=MagicMock())
        claude.chat(messages=[{"role": "user", "content": "hi"}])
        call_kwargs = claude.client.messages.create.call_args[1]
        assert "tools" not in call_kwargs
        assert "system" not in call_kwargs
        assert "thinking" not in call_kwargs
