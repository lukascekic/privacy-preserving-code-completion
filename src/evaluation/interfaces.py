"""Evaluation metric interfaces."""

from typing import Protocol


class PrivacyMetric(Protocol):
    """Protocol for privacy metrics."""

    @property
    def name(self) -> str:
        """Return the metric name."""
        ...

    def calculate(self, original: str, obfuscated: str) -> float:
        """Calculate privacy score. 0 = no privacy (identical), 1 = max privacy."""
        ...


class UtilityMetric(Protocol):
    """Protocol for utility metrics."""

    @property
    def name(self) -> str:
        """Return the metric name."""
        ...

    def calculate(self, generated: str, reference: str) -> float:
        """Calculate utility score. 0 = no utility, 1 = perfect match."""
        ...
