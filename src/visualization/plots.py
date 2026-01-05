"""Visualization functions for privacy-utility trade-off analysis."""

import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from matplotlib.figure import Figure

from src.data.models import EvaluationResult, ObfuscationLevel

# Color mapping for obfuscation levels
LEVEL_COLORS = {
    ObfuscationLevel.NONE: "blue",
    ObfuscationLevel.LOW: "orange",
    ObfuscationLevel.MEDIUM: "green",
    ObfuscationLevel.HIGH: "red",
}

LEVEL_LABELS = {
    ObfuscationLevel.NONE: "None",
    ObfuscationLevel.LOW: "Low",
    ObfuscationLevel.MEDIUM: "Medium",
    ObfuscationLevel.HIGH: "High",
}


def plot_privacy_utility(
    results: list[EvaluationResult],
    trend_line: bool = False,
    show_confidence: bool = False,
) -> Figure:
    """Create scatter plot of privacy vs utility scores.

    Args:
        results: List of evaluation results to plot.
        trend_line: If True, display a linear regression trend line.
        show_confidence: If True, display error bars showing standard error.

    Returns:
        Matplotlib Figure object.
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    # Group results by obfuscation level
    for level in ObfuscationLevel:
        level_results = [
            r for r in results
            if r.completion_result.example.obfuscation_level == level
        ]
        if not level_results:
            continue

        privacy = [r.privacy_score for r in level_results]
        utility = [r.utility_score for r in level_results]

        if show_confidence and len(privacy) > 1:
            # Calculate mean and standard error for error bars
            privacy_mean = np.mean(privacy)
            utility_mean = np.mean(utility)
            privacy_se = np.std(privacy) / np.sqrt(len(privacy))
            utility_se = np.std(utility) / np.sqrt(len(utility))

            ax.errorbar(
                privacy_mean,
                utility_mean,
                xerr=1.96 * privacy_se,  # 95% CI
                yerr=1.96 * utility_se,
                c=LEVEL_COLORS[level],
                label=LEVEL_LABELS[level],
                marker="o",
                markersize=10,
                capsize=5,
                alpha=0.8,
            )
        else:
            ax.scatter(
                privacy,
                utility,
                c=LEVEL_COLORS[level],
                label=LEVEL_LABELS[level],
                alpha=0.7,
                s=60,
            )

    if trend_line and results:
        all_privacy = [r.privacy_score for r in results]
        all_utility = [r.utility_score for r in results]
        if len(all_privacy) > 1:
            coeffs = np.polyfit(all_privacy, all_utility, 1)
            x_line = np.linspace(min(all_privacy), max(all_privacy), 100)
            y_line = np.polyval(coeffs, x_line)
            ax.plot(x_line, y_line, "k--", alpha=0.5, label="Trend")

    ax.set_xlabel("Privacy Score")
    ax.set_ylabel("Utility Score")
    ax.set_title("Privacy-Utility Trade-off")
    ax.legend()
    ax.grid(True, alpha=0.3)

    return fig


# Markers for different models in multi-model plots
MODEL_MARKERS = ["o", "s", "^", "D", "v", "<", ">", "p", "*", "h"]


def plot_multi_model_comparison(
    model_results: dict[str, list[EvaluationResult]],
) -> Figure:
    """Create comparison plot of privacy-utility trade-offs across models.

    Args:
        model_results: Dict mapping model names to their evaluation results.

    Returns:
        Matplotlib Figure object with subplots for each model.
    """
    n_models = len(model_results)
    if n_models == 0:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", ha="center", va="center")
        return fig

    # Create subplots side by side
    fig, axes = plt.subplots(1, n_models, figsize=(6 * n_models, 5), squeeze=False)
    axes = axes.flatten()

    for idx, (model_name, results) in enumerate(model_results.items()):
        ax = axes[idx]

        for level in ObfuscationLevel:
            level_results = [
                r for r in results
                if r.completion_result.example.obfuscation_level == level
            ]
            if not level_results:
                continue

            privacy = [r.privacy_score for r in level_results]
            utility = [r.utility_score for r in level_results]

            ax.scatter(
                privacy,
                utility,
                c=LEVEL_COLORS[level],
                label=LEVEL_LABELS[level],
                alpha=0.7,
                s=60,
            )

        ax.set_xlabel("Privacy Score")
        ax.set_ylabel("Utility Score")
        ax.set_title(f"{model_name}")
        ax.legend()
        ax.grid(True, alpha=0.3)

    plt.tight_layout()
    return fig


def calculate_summary_statistics(
    results: list[EvaluationResult],
) -> pd.DataFrame:
    """Calculate summary statistics per obfuscation level.

    Args:
        results: List of evaluation results.

    Returns:
        DataFrame with columns: level, privacy_mean, privacy_std,
        utility_mean, utility_std.
    """
    rows = []
    for level in ObfuscationLevel:
        level_results = [
            r for r in results
            if r.completion_result.example.obfuscation_level == level
        ]
        if not level_results:
            continue

        privacy = [r.privacy_score for r in level_results]
        utility = [r.utility_score for r in level_results]

        rows.append({
            "level": level.value,
            "privacy_mean": np.mean(privacy),
            "privacy_std": np.std(privacy),
            "utility_mean": np.mean(utility),
            "utility_std": np.std(utility),
        })

    return pd.DataFrame(rows)
