"""Tests for visualization functions."""

import pytest
from matplotlib.figure import Figure

from src.data.models import (
    CompletionResult,
    EvaluationResult,
    HumanEvalExample,
    ObfuscatedExample,
    ObfuscationLevel,
)
from src.visualization.plots import (
    LEVEL_COLORS,
    calculate_summary_statistics,
    plot_multi_model_comparison,
    plot_privacy_utility,
)


@pytest.fixture
def mock_results() -> list[EvaluationResult]:
    """Create mock evaluation results for all obfuscation levels."""
    results = []
    example = HumanEvalExample(
        task_id="test",
        prompt="def foo(): pass",
        canonical_solution="    return 1",
        entry_point="foo",
        test="assert foo() == 1",
    )

    for level, privacy_base, utility_base in [
        (ObfuscationLevel.NONE, 0.0, 0.8),
        (ObfuscationLevel.LOW, 0.3, 0.6),
        (ObfuscationLevel.MEDIUM, 0.5, 0.4),
        (ObfuscationLevel.HIGH, 0.8, 0.2),
    ]:
        for i in range(3):
            obfuscated = ObfuscatedExample(
                original=example,
                obfuscation_level=level,
                obfuscated_prompt="def foo(): pass",
            )
            completion = CompletionResult(
                example=obfuscated,
                generated_completion="    return 1",
                model_name="test",
            )
            results.append(EvaluationResult(
                completion_result=completion,
                privacy_score=privacy_base + i * 0.05,
                utility_score=utility_base - i * 0.05,
                privacy_metric_name="levenshtein",
                utility_metric_name="rouge-l",
            ))

    return results


class TestPlotPrivacyUtility:
    """Tests for plot_privacy_utility function."""

    def test_returns_figure(self, mock_results: list[EvaluationResult]) -> None:
        """Plot returns a matplotlib Figure object."""
        fig = plot_privacy_utility(mock_results)
        assert isinstance(fig, Figure)

    def test_empty_results(self) -> None:
        """Plot handles empty results list."""
        fig = plot_privacy_utility([])
        assert isinstance(fig, Figure)

    def test_axis_labels(self, mock_results: list[EvaluationResult]) -> None:
        """Axes have correct labels."""
        fig = plot_privacy_utility(mock_results)
        ax = fig.axes[0]
        assert ax.get_xlabel() == "Privacy Score"
        assert ax.get_ylabel() == "Utility Score"


class TestColorMapping:
    """Tests for color mapping by obfuscation level."""

    def test_all_levels_have_colors(self) -> None:
        """All obfuscation levels have defined colors."""
        for level in ObfuscationLevel:
            assert level in LEVEL_COLORS


class TestSummaryStatistics:
    """Tests for calculate_summary_statistics function."""

    def test_returns_dataframe(self, mock_results: list[EvaluationResult]) -> None:
        """Returns a pandas DataFrame."""
        import pandas as pd

        df = calculate_summary_statistics(mock_results)
        assert isinstance(df, pd.DataFrame)

    def test_includes_all_levels(self, mock_results: list[EvaluationResult]) -> None:
        """DataFrame includes all obfuscation levels present in results."""
        df = calculate_summary_statistics(mock_results)
        assert len(df) == 4  # none, low, medium, high


class TestPlotConfidenceIntervals:
    """Tests for confidence interval feature."""

    def test_show_confidence_returns_figure(self, mock_results: list[EvaluationResult]) -> None:
        """Plot with confidence intervals returns a Figure."""
        fig = plot_privacy_utility(mock_results, show_confidence=True)
        assert isinstance(fig, Figure)

    def test_show_confidence_with_trend(self, mock_results: list[EvaluationResult]) -> None:
        """Plot with both confidence and trend line works."""
        fig = plot_privacy_utility(mock_results, show_confidence=True, trend_line=True)
        assert isinstance(fig, Figure)


class TestMultiModelComparison:
    """Tests for multi-model comparison plot."""

    def test_returns_figure(self, mock_results: list[EvaluationResult]) -> None:
        """Multi-model plot returns a Figure."""
        model_results = {
            "model_a": mock_results,
            "model_b": mock_results,
        }
        fig = plot_multi_model_comparison(model_results)
        assert isinstance(fig, Figure)

    def test_empty_dict_returns_figure(self) -> None:
        """Empty dict returns a Figure with 'No data' message."""
        fig = plot_multi_model_comparison({})
        assert isinstance(fig, Figure)

    def test_single_model(self, mock_results: list[EvaluationResult]) -> None:
        """Single model creates single subplot."""
        model_results = {"single_model": mock_results}
        fig = plot_multi_model_comparison(model_results)
        assert isinstance(fig, Figure)
        assert len(fig.axes) == 1
