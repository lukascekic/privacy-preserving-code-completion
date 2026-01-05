"""Pytest fixtures for testing."""

import matplotlib
matplotlib.use("Agg")

from unittest.mock import MagicMock

import pytest

from src.data.models import (
    CompletionResult,
    EvaluationResult,
    HumanEvalExample,
    ObfuscatedExample,
    ObfuscationLevel,
)


@pytest.fixture
def sample_example() -> HumanEvalExample:
    """Sample HumanEval example for testing."""
    return HumanEvalExample(
        task_id="HumanEval/0",
        prompt='def has_close_elements(numbers: List[float], threshold: float) -> bool:\n    """Check if any two numbers are closer than threshold."""\n',
        canonical_solution="    for i, n1 in enumerate(numbers):\n        for n2 in numbers[i+1:]:\n            if abs(n1 - n2) < threshold:\n                return True\n    return False\n",
        entry_point="has_close_elements",
        test="def check(candidate):\n    assert candidate([1.0, 2.0], 0.5) == False\n",
    )


@pytest.fixture
def sample_obfuscated(sample_example: HumanEvalExample) -> ObfuscatedExample:
    """Sample obfuscated example for testing."""
    return ObfuscatedExample(
        original=sample_example,
        obfuscation_level=ObfuscationLevel.LOW,
        obfuscated_prompt='def has_close_elements(v0: List[float], v1: float) -> bool:\n    """Check if any two numbers are closer than threshold."""\n',
    )


@pytest.fixture
def sample_completion(sample_obfuscated: ObfuscatedExample) -> CompletionResult:
    """Sample completion result for testing."""
    return CompletionResult(
        example=sample_obfuscated,
        generated_completion="    for i, n1 in enumerate(v0):\n        pass\n",
        model_name="codet5-small",
    )


@pytest.fixture
def sample_evaluation(sample_completion: CompletionResult) -> EvaluationResult:
    """Sample evaluation result for testing."""
    return EvaluationResult(
        completion_result=sample_completion,
        privacy_score=0.3,
        utility_score=0.5,
        privacy_metric_name="levenshtein",
        utility_metric_name="rouge-l",
    )


@pytest.fixture
def mock_completer() -> MagicMock:
    """Mock completer for fast tests."""
    mock = MagicMock()
    mock.name = "mock-model"
    mock.complete.return_value = "    return True\n"
    mock.complete_batch.return_value = ["    return a + b\n", "    return a - b\n"]
    return mock
