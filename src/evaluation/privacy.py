"""Privacy metrics for measuring code obfuscation effectiveness."""

from Levenshtein import distance as levenshtein_distance


class LevenshteinPrivacy:
    """Measures privacy as normalized Levenshtein distance."""

    @property
    def name(self) -> str:
        return "levenshtein"

    def calculate(self, original: str, obfuscated: str) -> float:
        """Calculate normalized Levenshtein distance.

        Returns value in [0.0, 1.0] where 0 = identical, 1 = completely different.
        """
        if not original and not obfuscated:
            return 0.0

        max_len = max(len(original), len(obfuscated))
        if max_len == 0:
            return 0.0

        dist = levenshtein_distance(original, obfuscated)
        return dist / max_len
