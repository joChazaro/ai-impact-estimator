"""
Commit message parsing for phase detection.

Analyzes git commit messages to infer development phase.
"""

import re


class CommitMessageParser:
    """
    Parses commit messages to detect development phase.

    Uses conventional commit patterns and keywords to infer
    which phase of development is active.
    """

    def __init__(self) -> None:
        """Initialize commit message parser with patterns."""
        # Define patterns with (regex, phase, confidence) tuples
        self.patterns = [
            # Conventional commits format
            (r"^refactor(\(.*\))?:", "refactoring", 0.95),
            (r"^fix(\(.*\))?:", "debugging", 0.90),
            (r"^feat(\(.*\))?:", "implementation", 0.90),
            (r"^feature(\(.*\))?:", "implementation", 0.90),
            (r"^test(\(.*\))?:", "test-writing", 0.90),
            (r"^tests(\(.*\))?:", "test-writing", 0.90),
            (r"^docs(\(.*\))?:.*spec", "specification", 0.85),
            # Non-conventional patterns
            (r"^refactor:", "refactoring", 0.85),
            (r"refactor:", "refactoring", 0.70),
            (r"^fix:", "debugging", 0.80),
            (r"^bugfix:", "debugging", 0.85),
            (r"bug\s*fix", "debugging", 0.70),
            (r"^add.*test", "test-writing", 0.75),
            (r"^test:", "test-writing", 0.80),
            (r"writing tests", "test-writing", 0.75),
            (r"^implement", "implementation", 0.75),
            (r"^add.*feature", "implementation", 0.75),
            (r"spec|specification", "specification", 0.70),
        ]

    def detect_phase(self, commit_message: str) -> str:
        """
        Detect phase from commit message.

        Args:
            commit_message: Git commit message

        Returns:
            Detected phase name
        """
        result = self.detect_with_confidence(commit_message)
        return result["phase"]

    def detect_with_confidence(self, commit_message: str) -> dict[str, any]:
        """
        Detect phase with confidence score.

        Args:
            commit_message: Git commit message

        Returns:
            Dictionary with 'phase' and 'confidence' keys
        """
        # Normalize message
        normalized = commit_message.lower().strip()

        # Try each pattern
        for pattern, phase, confidence in self.patterns:
            if re.search(pattern, normalized, re.IGNORECASE):
                return {"phase": phase, "confidence": confidence}

        # Default: other with low confidence
        return {"phase": "other", "confidence": 0.3}
