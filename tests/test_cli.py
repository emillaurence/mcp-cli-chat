"""Tests for core/cli.py — CommandAutoSuggest and UnifiedCompleter."""

import pytest
from unittest.mock import MagicMock
from types import SimpleNamespace

from prompt_toolkit.document import Document
from prompt_toolkit.buffer import Buffer

from core.cli import CommandAutoSuggest, UnifiedCompleter


# ── CommandAutoSuggest ─────────────────────────────────────────────────

class TestCommandAutoSuggest:
    def _make_prompt(self, name, arg_name="doc_id"):
        return SimpleNamespace(
            name=name,
            arguments=[SimpleNamespace(name=arg_name)],
        )

    def test_suggests_argument_for_known_command(self):
        prompt = self._make_prompt("format")
        suggest = CommandAutoSuggest([prompt])

        doc = Document("/format")
        buf = MagicMock(spec=Buffer)
        result = suggest.get_suggestion(buf, doc)
        assert result is not None
        assert result.text == " doc_id"

    def test_returns_none_for_unknown_command(self):
        prompt = self._make_prompt("format")
        suggest = CommandAutoSuggest([prompt])

        doc = Document("/unknown")
        buf = MagicMock(spec=Buffer)
        result = suggest.get_suggestion(buf, doc)
        assert result is None

    def test_returns_none_for_non_slash_input(self):
        suggest = CommandAutoSuggest([])
        doc = Document("hello")
        buf = MagicMock(spec=Buffer)
        assert suggest.get_suggestion(buf, doc) is None

    def test_returns_none_when_already_has_args(self):
        prompt = self._make_prompt("format")
        suggest = CommandAutoSuggest([prompt])
        doc = Document("/format deposition.md")
        buf = MagicMock(spec=Buffer)
        assert suggest.get_suggestion(buf, doc) is None


# ── UnifiedCompleter ──────────────────────────────────────────────────

class TestUnifiedCompleter:
    def test_resource_completion_on_at_sign(self):
        completer = UnifiedCompleter()
        completer.update_resources(["report.pdf", "plan.md", "spec.txt"])

        doc = Document("Tell me about @rep")
        completions = list(completer.get_completions(doc, None))
        texts = [c.text for c in completions]
        assert "report.pdf" in texts

    def test_resource_completion_case_insensitive(self):
        completer = UnifiedCompleter()
        completer.update_resources(["Report.pdf"])

        doc = Document("@rep")
        completions = list(completer.get_completions(doc, None))
        assert len(completions) == 1
        assert completions[0].text == "Report.pdf"

    def test_command_completion_on_slash(self):
        prompt = SimpleNamespace(name="format", description="Format doc")
        completer = UnifiedCompleter()
        completer.update_prompts([prompt])

        doc = Document("/fo")
        completions = list(completer.get_completions(doc, None))
        names = [c.text for c in completions]
        assert "format" in names

    def test_command_completion_shows_all_when_empty(self):
        prompts = [
            SimpleNamespace(name="format", description="desc1"),
            SimpleNamespace(name="summarize", description="desc2"),
        ]
        completer = UnifiedCompleter()
        completer.update_prompts(prompts)

        doc = Document("/")
        completions = list(completer.get_completions(doc, None))
        names = [c.text for c in completions]
        assert "format" in names
        assert "summarize" in names

    def test_resource_after_command_space(self):
        prompt = SimpleNamespace(name="format", description="desc")
        completer = UnifiedCompleter()
        completer.update_prompts([prompt])
        completer.update_resources(["report.pdf", "plan.md"])

        doc = Document("/format ")
        completions = list(completer.get_completions(doc, None))
        texts = [c.text for c in completions]
        assert "report.pdf" in texts
        assert "plan.md" in texts

    def test_no_completions_for_plain_text(self):
        completer = UnifiedCompleter()
        completer.update_resources(["report.pdf"])
        doc = Document("hello world")
        completions = list(completer.get_completions(doc, None))
        assert completions == []
