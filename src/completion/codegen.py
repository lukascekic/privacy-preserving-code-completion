"""CodeGen code completion implementation."""

from typing import Any

from .base import BaseCodeCompleter


class CodeGenCompleter(BaseCodeCompleter):
    """Code completion using Salesforce/codegen-350M-mono.

    Uses CodeGen 350M Mono model which is a decoder-only model
    specifically trained on Python code for code generation.
    """

    def __init__(self, model_name: str = "Salesforce/codegen-350M-mono"):
        super().__init__(model_name)

    @property
    def name(self) -> str:
        """Return the model name."""
        return "codegen-350M-mono"

    def _get_generation_kwargs(self) -> dict[str, Any]:
        """Return CodeGen-specific generation parameters."""
        return {
            "do_sample": False,
            "repetition_penalty": 1.1,
        }


# Backward compatibility alias
CodeT5Completer = CodeGenCompleter
