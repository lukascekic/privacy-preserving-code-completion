"""Tests for data layer."""

import pytest

from src.data import (
    HumanEvalExample,
    HumanEvalLoader,
    ObfuscationLevel,
)


class TestObfuscationLevel:
    """Tests for ObfuscationLevel enum."""

    @pytest.mark.parametrize(
        "level,expected_value",
        [
            (ObfuscationLevel.NONE, "none"),
            (ObfuscationLevel.LOW, "low"),
            (ObfuscationLevel.HIGH, "high"),
        ],
    )
    def test_enum_values(self, level: ObfuscationLevel, expected_value: str):
        assert level.value == expected_value


class TestHumanEvalExample:
    """Tests for HumanEvalExample dataclass."""

    def test_creation_and_fields(self, sample_example: HumanEvalExample):
        assert sample_example.task_id == "HumanEval/0"
        assert sample_example.entry_point == "has_close_elements"
        assert len(sample_example.prompt) > 0
        assert len(sample_example.canonical_solution) > 0


class TestHumanEvalLoader:
    """Tests for HumanEvalLoader."""

    @pytest.mark.slow
    def test_load_returns_humaneval_examples(self):
        loader = HumanEvalLoader(limit=1)
        examples = list(loader.load())
        assert len(examples) == 1
        assert isinstance(examples[0], HumanEvalExample)

    @pytest.mark.slow
    def test_loaded_examples_have_required_fields(self):
        loader = HumanEvalLoader(limit=1)
        examples = list(loader.load())
        example = examples[0]

        assert example.task_id
        assert example.prompt
        assert example.canonical_solution
        assert example.entry_point
        assert example.test
