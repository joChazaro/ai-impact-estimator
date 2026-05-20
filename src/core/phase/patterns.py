"""
File pattern matching for phase detection.

Analyzes file paths to determine likely development phase.
"""

import re
from pathlib import Path


class FilePatternMatcher:
    """
    Matches file patterns to detect development phases.

    Uses file path patterns to infer which phase of development
    the developer is likely in.
    """

    def __init__(self) -> None:
        """Initialize pattern matcher with phase patterns."""
        # Define patterns with (regex, phase, confidence) tuples
        self.patterns = [
            # Specification patterns (high confidence)
            (r".*(spec|specification).*\.md$", "specification", 0.95),
            (r".*requirements.*\.md$", "specification", 0.90),
            (r".*SPEC\.md$", "specification", 0.95),
            (r"\.specify/.*\.md$", "specification", 0.95),
            # Test patterns (high confidence)
            (r".*/tests?/.*\.(py|ts|js|rb|go|rs|java|kt)$", "test-writing", 0.90),
            (r".*/test/.*\.(py|ts|js|rb|go|rs|java|kt)$", "test-writing", 0.90),
            (r".*test_.*\.(py|go)$", "test-writing", 0.90),
            (r".*_test\.(py|go)$", "test-writing", 0.90),
            (r".*\.test\.(ts|js|tsx|jsx)$", "test-writing", 0.90),
            (r".*_spec\.rb$", "test-writing", 0.90),
            (r".*/__tests__/.*", "test-writing", 0.90),
            # Implementation patterns (moderate confidence)
            (r".*/src/.*\.(py|ts|js|rb|go|rs|java|kt|cpp|c|swift|tsx|jsx)$", "implementation", 0.75),
            (r".*/lib/.*\.(py|ts|js|rb|go|rs|tsx|jsx)$", "implementation", 0.75),
            (r".*/app/.*\.(py|rb|php|tsx|jsx)$", "implementation", 0.75),
            (r".*/pkg/.*\.go$", "implementation", 0.75),
            (r".*/components/.*\.(tsx|jsx|ts|js)$", "implementation", 0.75),
            # Configuration and documentation (other)
            (r".*README.*\.md$", "other", 0.95),
            (r".*\.(json|yaml|yml|toml|ini|cfg|env)$", "other", 0.95),
            (r".*\.(gitignore|dockerignore|npmignore)$", "other", 0.95),
            (r"\.(git|vscode|idea)/.*", "other", 0.95),
            (r".*package\.json$", "other", 0.95),
            (r".*Dockerfile.*", "other", 0.95),
            # Generic source files (low confidence)
            (r".*\.(py|ts|js|rb|go|rs|java|kt|cpp|c|swift)$", "implementation", 0.55),
        ]

    def detect_phase(self, file_path: str) -> str:
        """
        Detect phase from file path.

        Args:
            file_path: Path to the file being edited

        Returns:
            Detected phase name
        """
        result = self.detect_with_confidence(file_path)
        return result["phase"]

    def detect_with_confidence(self, file_path: str) -> dict[str, any]:
        """
        Detect phase with confidence score.

        Args:
            file_path: Path to the file being edited

        Returns:
            Dictionary with 'phase' and 'confidence' keys
        """
        # Normalize path
        normalized = file_path.lower().replace("\\", "/")

        # Try each pattern
        for pattern, phase, confidence in self.patterns:
            if re.match(pattern, normalized, re.IGNORECASE):
                return {"phase": phase, "confidence": confidence}

        # Default: other with low confidence (unrecognized file)
        return {"phase": "other", "confidence": 0.40}
