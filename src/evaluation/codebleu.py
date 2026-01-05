"""CodeBLEU metric for code evaluation."""

import logging

from codebleu import calc_codebleu

from src.utils import get_logger

_logger = get_logger(__name__)


class CodeBLEUUtility:
    """Measures utility using CodeBLEU score.

    CodeBLEU combines:
    - N-gram match (like BLEU)
    - Weighted n-gram match (keywords weighted higher)
    - Syntax match (AST similarity)
    - Dataflow match (semantic similarity)
    """

    @property
    def name(self) -> str:
        return "codebleu"

    def calculate(self, generated: str, reference: str) -> float:
        """Calculate CodeBLEU score.

        Returns value in [0.0, 1.0] where 0 = no match, 1 = perfect match.
        """
        if not generated or not reference:
            return 0.0

        try:
            # Temporarily suppress codebleu's data-flow warning
            root_logger = logging.getLogger()
            old_level = root_logger.level
            root_logger.setLevel(logging.ERROR)
            try:
                result = calc_codebleu(
                    references=[[reference]],
                    predictions=[generated],
                    lang="python",
                )
            finally:
                root_logger.setLevel(old_level)
            return result["codebleu"]
        except SyntaxError as e:
            _logger.warning(f"CodeBLEU falling back to 0.0: SyntaxError - {e}")
            return 0.0
        except ValueError as e:
            _logger.warning(f"CodeBLEU falling back to 0.0: ValueError - {e}")
            return 0.0
        except Exception as e:
            _logger.warning(f"CodeBLEU falling back to 0.0: Unexpected error - {e}")
            return 0.0
