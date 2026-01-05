"""Code obfuscation strategies."""

from src.obfuscation.base import NoObfuscation
from src.obfuscation.high import HighObfuscation
from src.obfuscation.interfaces import ObfuscationStrategy
from src.obfuscation.low import LowObfuscation
from src.obfuscation.medium import MediumObfuscation

__all__ = [
    "ObfuscationStrategy",
    "NoObfuscation",
    "LowObfuscation",
    "MediumObfuscation",
    "HighObfuscation",
]
