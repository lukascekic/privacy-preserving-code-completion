"""Data models for the privacy-utility trade-off analysis."""

from dataclasses import dataclass
from enum import Enum


class ObfuscationLevel(Enum):
    """Level of code obfuscation applied."""

    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class HumanEvalExample:
    """Single example from the HumanEval dataset."""

    task_id: str
    prompt: str
    canonical_solution: str
    entry_point: str
    test: str


@dataclass
class ObfuscatedExample:
    """Example with obfuscation applied."""

    original: HumanEvalExample
    obfuscation_level: ObfuscationLevel
    obfuscated_prompt: str


@dataclass
class CompletionResult:
    """Result of code completion."""

    example: ObfuscatedExample
    generated_completion: str
    model_name: str


@dataclass
class EvaluationResult:
    """Complete evaluation result for one example."""

    completion_result: CompletionResult
    privacy_score: float
    utility_score: float
    privacy_metric_name: str
    utility_metric_name: str
