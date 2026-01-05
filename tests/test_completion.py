"""Tests for code completion module."""

import pytest

from src.completion import CodeGenCompleter


class TestCodeCompleterFast:
    """Fast tests using mock completer (run in pre-commit)."""

    def test_complete_returns_string(self, mock_completer):
        """Test that complete returns a string."""
        result = mock_completer.complete("def hello():")
        assert isinstance(result, str)
        mock_completer.complete.assert_called_once_with("def hello():")

    def test_complete_batch_returns_list(self, mock_completer):
        """Test that complete_batch returns list matching input length."""
        prompts = ["def add(a, b):", "def subtract(a, b):"]
        results = mock_completer.complete_batch(prompts)
        assert isinstance(results, list)
        assert len(results) == 2


@pytest.mark.slow
class TestCodeGenCompleterReal:
    """Slow tests using real model (skip in pre-commit)."""

    @pytest.fixture(scope="class")
    def real_completer(self):
        """Create a real CodeGenCompleter instance."""
        return CodeGenCompleter()

    def test_real_model_generates_code(self, real_completer):
        """Test that real model generates valid code output."""
        prompt = "def hello():"
        result = real_completer.complete(prompt, max_new_tokens=32)
        assert isinstance(result, str)
        assert len(result) > 0
