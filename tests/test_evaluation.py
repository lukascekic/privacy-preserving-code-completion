"""Tests for evaluation metrics."""

import pytest

from src.evaluation import LevenshteinPrivacy, PassAtKUtility, RougeUtility


class TestLevenshteinPrivacy:
    """Tests for LevenshteinPrivacy metric."""

    @pytest.fixture
    def metric(self) -> LevenshteinPrivacy:
        return LevenshteinPrivacy()

    def test_name(self, metric: LevenshteinPrivacy) -> None:
        assert metric.name == "levenshtein"

    def test_identical_strings(self, metric: LevenshteinPrivacy) -> None:
        """Identical strings should have 0 privacy (no change)."""
        score = metric.calculate("def foo(): pass", "def foo(): pass")
        assert score == 0.0

    def test_score_range(self, metric: LevenshteinPrivacy) -> None:
        """Score should always be in [0, 1]."""
        test_cases = [
            ("def foo(): pass", "def bar(): pass"),
            ("x = 1", "v0 = 1"),
            ("long_variable_name", "v0"),
            ("a", "abcdefghij"),
            ("abc", "xyz"),  # completely different
        ]
        for original, obfuscated in test_cases:
            score = metric.calculate(original, obfuscated)
            assert 0.0 <= score <= 1.0


class TestRougeUtility:
    """Tests for RougeUtility metric."""

    @pytest.fixture
    def metric(self) -> RougeUtility:
        return RougeUtility()

    def test_name(self, metric: RougeUtility) -> None:
        assert metric.name == "rouge-l"

    def test_identical_strings(self, metric: RougeUtility) -> None:
        """Identical strings should have perfect utility."""
        score = metric.calculate("def foo(): return 1", "def foo(): return 1")
        assert score == 1.0

    def test_score_range(self, metric: RougeUtility) -> None:
        """Score should always be in [0, 1]."""
        test_cases = [
            ("return x + y", "return a + b"),
            ("for i in range(n):", "for v0 in range(v1):"),
            ("if condition: return True", "return True"),
            ("abc", "xyz"),  # no overlap
        ]
        for generated, reference in test_cases:
            score = metric.calculate(generated, reference)
            assert 0.0 <= score <= 1.0


class TestPassAtKUtility:
    """Tests for PassAtKUtility metric."""

    @pytest.fixture
    def metric(self) -> PassAtKUtility:
        return PassAtKUtility(timeout=2.0)

    def test_name(self, metric: PassAtKUtility) -> None:
        assert metric.name == "pass@k"

    def test_calculate_without_context_returns_zero(self, metric: PassAtKUtility) -> None:
        """Standard calculate() returns 0.0 without context."""
        score = metric.calculate("return 1", "return 1")
        assert score == 0.0

    def test_passing_code(self, metric: PassAtKUtility) -> None:
        """Code that passes tests should return 1.0."""
        prompt = "def add(a, b):\n    "
        completion = "return a + b\n"
        test = "def check(candidate):\n    assert candidate(1, 2) == 3\n"
        entry_point = "add"

        score = metric.calculate_with_context(completion, prompt, test, entry_point)
        assert score == 1.0

    def test_failing_code(self, metric: PassAtKUtility) -> None:
        """Code that fails tests should return 0.0."""
        prompt = "def add(a, b):\n    "
        completion = "return a - b\n"  # Wrong implementation
        test = "def check(candidate):\n    assert candidate(1, 2) == 3\n"
        entry_point = "add"

        score = metric.calculate_with_context(completion, prompt, test, entry_point)
        assert score == 0.0

    def test_syntax_error_returns_zero(self, metric: PassAtKUtility) -> None:
        """Code with syntax errors should return 0.0."""
        prompt = "def foo():\n    "
        completion = "return (("  # Syntax error
        test = "def check(candidate):\n    pass\n"
        entry_point = "foo"

        score = metric.calculate_with_context(completion, prompt, test, entry_point)
        assert score == 0.0

    def test_timeout_returns_zero(self) -> None:
        """Code that times out should return 0.0."""
        metric = PassAtKUtility(timeout=0.1)  # Very short timeout
        prompt = "def slow():\n    "
        completion = "import time; time.sleep(10); return 1\n"
        test = "def check(candidate):\n    assert candidate() == 1\n"
        entry_point = "slow"

        score = metric.calculate_with_context(completion, prompt, test, entry_point)
        assert score == 0.0

    def test_runtime_error_returns_zero(self, metric: PassAtKUtility) -> None:
        """Code with runtime errors should return 0.0."""
        prompt = "def divide():\n    "
        completion = "return 1 / 0\n"  # ZeroDivisionError
        test = "def check(candidate):\n    candidate()\n"
        entry_point = "divide"

        score = metric.calculate_with_context(completion, prompt, test, entry_point)
        assert score == 0.0
