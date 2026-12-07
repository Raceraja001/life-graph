"""Unit tests for bare_name in life_graph.services.llm.vram_budget."""

from __future__ import annotations

from life_graph.services.llm.vram_budget import bare_name


class TestBareName:
    """bare_name strips provider prefixes and ensures a :tag."""

    def test_ollama_chat_prefix(self):
        assert bare_name("ollama_chat/qwen3:14b") == "qwen3:14b"

    def test_ollama_prefix(self):
        assert bare_name("ollama/qwen3:14b") == "qwen3:14b"

    def test_lm_studio_prefix(self):
        assert bare_name("lm_studio/gpt-oss:20b") == "gpt-oss:20b"

    def test_resident_prefix(self):
        assert bare_name("resident/qwen2.5-coder:14b") == "qwen2.5-coder:14b"

    def test_case_insensitive_prefix(self):
        assert bare_name("OLLAMA_CHAT/qwen3:14b") == "qwen3:14b"

    def test_tagless_name_gets_latest(self):
        assert bare_name("qwen3") == "qwen3:latest"

    def test_name_already_has_tag(self):
        assert bare_name("qwen3:14b") == "qwen3:14b"

    def test_strips_whitespace(self):
        assert bare_name("  ollama_chat/qwen3:14b  ") == "qwen3:14b"
