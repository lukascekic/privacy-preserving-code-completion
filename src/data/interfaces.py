"""Data layer interfaces."""

from typing import Iterable, Protocol

from src.data.models import HumanEvalExample


class DataLoader(Protocol):
    """Protocol for loading dataset examples."""

    def load(self) -> Iterable[HumanEvalExample]:
        """Load examples from the dataset."""
        ...
