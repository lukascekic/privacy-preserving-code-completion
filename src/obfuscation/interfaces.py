"""Obfuscation strategy interfaces."""

from typing import Protocol


class ObfuscationStrategy(Protocol):
    """Protocol for code obfuscation strategies."""

    @property
    def name(self) -> str:
        """Return the name of the obfuscation strategy."""
        ...

    def obfuscate(self, code: str) -> str:
        """Apply obfuscation to the given code. Result must be valid Python."""
        ...
