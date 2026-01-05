"""Functional correctness evaluation using HumanEval test cases."""

import subprocess
import sys


class PassAtKUtility:
    """Measures functional correctness by executing code against test cases.

    Uses subprocess with timeout for safe execution of generated code.
    """

    def __init__(self, timeout: float = 5.0):
        self._timeout = timeout

    @property
    def name(self) -> str:
        return "pass@k"

    def calculate(self, generated: str, reference: str) -> float:
        """Standard interface - returns 0.0 without execution context."""
        return 0.0

    def calculate_with_context(
        self,
        generated: str,
        prompt: str,
        test: str,
        entry_point: str,
    ) -> float:
        """Execute generated code against test cases.

        Args:
            generated: The generated completion (function body)
            prompt: The original prompt (function signature + docstring)
            test: The test code from HumanEval
            entry_point: The function name to test

        Returns:
            1.0 if all tests pass, 0.0 otherwise
        """
        code = self._build_executable(prompt, generated, test, entry_point)
        return 1.0 if self._execute_with_timeout(code) else 0.0

    def _build_executable(
        self, prompt: str, completion: str, test: str, entry_point: str
    ) -> str:
        """Build executable code combining prompt, completion, and tests."""
        full_function = prompt + completion
        return f"""{full_function}

{test}
check({entry_point})
"""

    def _execute_with_timeout(self, code: str) -> bool:
        """Execute code in subprocess with timeout."""
        try:
            result = subprocess.run(
                [sys.executable, "-c", code],
                capture_output=True,
                timeout=self._timeout,
                text=True,
            )
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False
        except Exception:
            return False
