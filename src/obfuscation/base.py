"""No obfuscation strategy (passthrough with normalized formatting)."""

import ast


class NoObfuscation:
    """Passthrough strategy that normalizes formatting via ast.unparse()."""

    @property
    def name(self) -> str:
        return "none"

    def obfuscate(self, code: str) -> str:
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return code

        return ast.unparse(tree)
