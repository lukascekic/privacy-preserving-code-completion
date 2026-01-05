"""TinyStarCoder code completion implementation."""

from typing import Any

from .base import BaseCodeCompleter


class StarCoderCompleter(BaseCodeCompleter):
    """Code completion using bigcode/tiny_starcoder_py."""

    def __init__(self, model_name: str = "bigcode/tiny_starcoder_py"):
        super().__init__(model_name)

    @property
    def name(self) -> str:
        """Return the model name."""
        return "tiny_starcoder_py"

    def _get_tokenizer_kwargs(self) -> dict[str, Any]:
        """Return StarCoder-specific tokenizer parameters."""
        return {"max_length": 1024}

    def _get_generation_kwargs(self) -> dict[str, Any]:
        """Return StarCoder-specific generation parameters."""
        return {
            "min_new_tokens": 20,
            "do_sample": True,
            "temperature": 0.2,
            "top_k": 10,
        }
