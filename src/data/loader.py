"""HumanEval dataset loader."""

from collections.abc import Iterable

from datasets import load_dataset

from src.data.models import HumanEvalExample
from src.utils import get_logger

_logger = get_logger(__name__)


class DatasetLoadingError(Exception):
    """Raised when dataset loading fails."""

    pass


class HumanEvalLoader:
    """Loads examples from the HumanEval dataset."""

    def __init__(self, limit: int = 20):
        self.limit = limit

    def load(self) -> Iterable[HumanEvalExample]:
        """Load examples from HumanEval dataset."""
        try:
            dataset = load_dataset("openai/openai_humaneval", split="test")
        except Exception as e:
            _logger.error(f"Failed to load HumanEval dataset: {e}")
            raise DatasetLoadingError(f"Failed to load dataset: {e}") from e

        for i, item in enumerate(dataset):
            if i >= self.limit:
                break
            try:
                yield HumanEvalExample(
                    task_id=item["task_id"],
                    prompt=item["prompt"],
                    canonical_solution=item["canonical_solution"],
                    entry_point=item["entry_point"],
                    test=item["test"],
                )
            except KeyError as e:
                _logger.warning(f"Skipping item {i}: missing field {e}")
                continue
