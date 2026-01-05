"""Utility metrics for measuring code completion quality."""

from rouge_score import rouge_scorer


class RougeUtility:
    """Measures utility as ROUGE-L F1 score."""

    def __init__(self) -> None:
        self._scorer = rouge_scorer.RougeScorer(["rougeL"], use_stemmer=False)

    @property
    def name(self) -> str:
        return "rouge-l"

    def calculate(self, generated: str, reference: str) -> float:
        """Calculate ROUGE-L F1 score.

        Returns value in [0.0, 1.0] where 0 = no match, 1 = perfect match.
        """
        if not generated or not reference:
            return 0.0

        scores = self._scorer.score(reference, generated)
        return scores["rougeL"].fmeasure
