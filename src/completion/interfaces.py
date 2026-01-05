"""Code completion model interfaces."""

from typing import Protocol


class CodeCompletionModel(Protocol):
    """Protocol for code completion models."""

    @property
    def name(self) -> str:
        """Return the model name."""
        ...

    def complete(self, prompt: str, max_new_tokens: int = 128) -> str:
        """Generate completion for the given prompt."""
        ...

    def complete_batch(self, prompts: list[str], max_new_tokens: int = 128) -> list[str]:
        """Generate completions for multiple prompts."""
        ...
