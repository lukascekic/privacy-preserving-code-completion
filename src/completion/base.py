"""Base code completer abstract class."""

from abc import ABC, abstractmethod
from typing import Any

from transformers import AutoModelForCausalLM, AutoTokenizer

from src.utils import get_logger


class ModelLoadingError(Exception):
    """Raised when model or tokenizer loading fails."""

    pass


class BaseCodeCompleter(ABC):
    """Abstract base class for code completion models.

    Handles common tokenizer/model loading and generation logic.
    Subclasses must implement `name` and `_get_generation_kwargs()`.
    """

    def __init__(self, model_name: str):
        self._model_name = model_name
        self._logger = get_logger(__name__)
        self._logger.info(f"Loading model: {model_name}")

        try:
            self._tokenizer = AutoTokenizer.from_pretrained(model_name)
        except Exception as e:
            self._logger.error(f"Failed to load tokenizer for {model_name}: {e}")
            raise ModelLoadingError(f"Failed to load tokenizer: {e}") from e

        try:
            self._model = AutoModelForCausalLM.from_pretrained(model_name)
        except Exception as e:
            self._logger.error(f"Failed to load model {model_name}: {e}")
            raise ModelLoadingError(f"Failed to load model: {e}") from e

        self._logger.info(f"Model loaded: {model_name}")

        # Set pad token if not set
        if self._tokenizer.pad_token is None:
            self._tokenizer.pad_token = self._tokenizer.eos_token

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the model name."""
        ...

    @abstractmethod
    def _get_generation_kwargs(self) -> dict[str, Any]:
        """Return model-specific generation parameters."""
        ...

    def _get_tokenizer_kwargs(self) -> dict[str, Any]:
        """Return model-specific tokenizer parameters. Override if needed."""
        return {}

    def complete(self, prompt: str, max_new_tokens: int = 128) -> str:
        """Generate completion for a single prompt."""
        tokenizer_kwargs = {"return_tensors": "pt", "truncation": True}
        tokenizer_kwargs.update(self._get_tokenizer_kwargs())

        inputs = self._tokenizer(prompt, **tokenizer_kwargs)
        input_length = inputs.input_ids.shape[1]

        generation_kwargs = {
            "max_new_tokens": max_new_tokens,
            "num_return_sequences": 1,
            "pad_token_id": self._tokenizer.pad_token_id,
        }
        generation_kwargs.update(self._get_generation_kwargs())

        outputs = self._model.generate(
            inputs.input_ids,
            attention_mask=inputs.attention_mask,
            **generation_kwargs,
        )

        # Return only the generated part (exclude the prompt)
        generated = outputs[0][input_length:]
        return self._tokenizer.decode(generated, skip_special_tokens=True)

    def complete_batch(self, prompts: list[str], max_new_tokens: int = 128) -> list[str]:
        """Generate completions for multiple prompts."""
        tokenizer_kwargs = {"return_tensors": "pt", "padding": True, "truncation": True}
        tokenizer_kwargs.update(self._get_tokenizer_kwargs())

        inputs = self._tokenizer(prompts, **tokenizer_kwargs)
        input_lengths = [
            (ids != self._tokenizer.pad_token_id).sum().item()
            for ids in inputs.input_ids
        ]

        generation_kwargs = {
            "max_new_tokens": max_new_tokens,
            "num_return_sequences": 1,
            "pad_token_id": self._tokenizer.pad_token_id,
        }
        generation_kwargs.update(self._get_generation_kwargs())

        outputs = self._model.generate(
            inputs.input_ids,
            attention_mask=inputs.attention_mask,
            **generation_kwargs,
        )

        results = []
        for output, input_len in zip(outputs, input_lengths):
            generated = output[input_len:]
            results.append(self._tokenizer.decode(generated, skip_special_tokens=True))
        return results
