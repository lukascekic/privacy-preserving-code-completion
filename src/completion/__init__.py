"""Code completion module."""

from .base import BaseCodeCompleter, ModelLoadingError
from .codegen import CodeGenCompleter, CodeT5Completer
from .interfaces import CodeCompletionModel
from .starcoder import StarCoderCompleter

__all__ = [
    "BaseCodeCompleter",
    "CodeCompletionModel",
    "CodeGenCompleter",
    "CodeT5Completer",  # Backward compatibility alias
    "ModelLoadingError",
    "StarCoderCompleter",
]
