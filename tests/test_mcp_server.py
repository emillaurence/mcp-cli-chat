"""Tests for mcp_server.py — document CRUD helpers and prompt builder."""

import pytest
from mcp_server import (
    read_document,
    edit_document,
    list_docs,
    fetch_doc,
    format_document,
    docs,
)


@pytest.fixture(autouse=True)
def _reset_docs():
    """Snapshot and restore the global ``docs`` dict between tests."""
    original = dict(docs)
    yield
    docs.clear()
    docs.update(original)


# ── read_document ──────────────────────────────────────────────────────

class TestReadDocument:
    def test_returns_content_for_valid_id(self):
        result = read_document("deposition.md")
        assert result == docs["deposition.md"]

    def test_raises_for_unknown_id(self):
        with pytest.raises(ValueError, match="not found"):
            read_document("nonexistent.txt")

    def test_returns_each_known_doc(self):
        for doc_id, expected in docs.items():
            assert read_document(doc_id) == expected


# ── edit_document ──────────────────────────────────────────────────────

class TestEditDocument:
    def test_replaces_substring(self):
        edit_document("deposition.md", "Angela Smith", "John Doe")
        assert "John Doe" in docs["deposition.md"]
        assert "Angela Smith" not in docs["deposition.md"]

    def test_noop_when_old_str_absent(self):
        before = docs["report.pdf"]
        edit_document("report.pdf", "ZZZZZ", "replacement")
        assert docs["report.pdf"] == before

    def test_raises_for_unknown_id(self):
        with pytest.raises(ValueError, match="not found"):
            edit_document("missing.md", "a", "b")

    def test_multiple_edits_accumulate(self):
        edit_document("plan.md", "plan", "strategy")
        edit_document("plan.md", "strategy", "blueprint")
        assert "blueprint" in docs["plan.md"]


# ── list_docs ──────────────────────────────────────────────────────────

class TestListDocs:
    def test_returns_all_keys(self):
        result = list_docs()
        assert set(result) == set(docs.keys())

    def test_returns_list_of_strings(self):
        result = list_docs()
        assert isinstance(result, list)
        assert all(isinstance(k, str) for k in result)


# ── fetch_doc ──────────────────────────────────────────────────────────

class TestFetchDoc:
    def test_returns_content_for_valid_id(self):
        assert fetch_doc("report.pdf") == docs["report.pdf"]

    def test_raises_for_unknown_id(self):
        with pytest.raises(ValueError, match="not found"):
            fetch_doc("nope.doc")


# ── format_document (prompt builder) ──────────────────────────────────

class TestFormatDocument:
    def test_returns_list_of_messages(self):
        messages = format_document("deposition.md")
        assert isinstance(messages, list)
        assert len(messages) >= 1

    def test_message_contains_doc_id(self):
        messages = format_document("spec.txt")
        first_msg = messages[0]
        # content is a TextContent object; check its .text attribute
        assert "spec.txt" in first_msg.content.text
