"""
Phase detector with rule-based priority system.

Coordinates multiple signal sources to detect development phase.
"""

from typing import Any

from .commit_parser import CommitMessageParser
from .patterns import FilePatternMatcher
from .test_analyzer import TestExecutionAnalyzer


class PhaseDetector:
    """
    Rule-based phase detector with signal prioritization.

    Combines multiple signal sources (file patterns, test state, commit messages)
    and resolves conflicts using a priority system to determine the current
    development phase.

    Signal Priority (highest to lowest):
    1. Test state (failing tests override all else -> debugging)
    2. Commit messages (explicit intent from developer)
    3. File patterns (contextual clues from edited files)
    """

    def __init__(self) -> None:
        """Initialize phase detector with signal analyzers."""
        self.file_matcher = FilePatternMatcher()
        self.test_analyzer = TestExecutionAnalyzer()
        self.commit_parser = CommitMessageParser()

    def detect_phase(self, signals: dict[str, Any]) -> dict[str, Any]:
        """
        Detect development phase from available signals.

        Args:
            signals: Dictionary of available signals:
                - file_path: str - path to file being edited (optional)
                - test_state: dict - test execution results (optional)
                    - failed: int - number of failed tests
                    - passed: int - number of passed tests
                    - total: int - total number of tests
                - commit_message: str - recent commit message (optional)

        Returns:
            Dictionary with 'phase' and 'confidence' keys
        """
        signal_results = []

        # Collect signals with priorities
        # Priority 1: Test state (highest - overrides all else)
        if "test_state" in signals and signals["test_state"]:
            test_state = signals["test_state"]
            self.test_analyzer.update_test_state(
                passed=test_state.get("passed", 0),
                failed=test_state.get("failed", 0),
                total=test_state.get("total", 0),
            )

            test_result = self.test_analyzer.get_phase_with_confidence()
            if test_result["confidence"] > 0.5:
                signal_results.append(
                    {
                        "phase": test_result["phase"],
                        "confidence": test_result["confidence"],
                        "priority": 1,
                        "source": "test_state",
                    }
                )

        # Priority 2: Commit messages (medium - explicit developer intent)
        if "commit_message" in signals and signals["commit_message"]:
            commit_result = self.commit_parser.detect_with_confidence(
                signals["commit_message"]
            )
            if commit_result["confidence"] > 0.5:
                signal_results.append(
                    {
                        "phase": commit_result["phase"],
                        "confidence": commit_result["confidence"],
                        "priority": 2,
                        "source": "commit_message",
                    }
                )

        # Priority 3: File patterns (lower - contextual clues)
        if "file_path" in signals and signals["file_path"]:
            file_result = self.file_matcher.detect_with_confidence(signals["file_path"])
            if file_result["confidence"] > 0.5:
                signal_results.append(
                    {
                        "phase": file_result["phase"],
                        "confidence": file_result["confidence"],
                        "priority": 3,
                        "source": "file_pattern",
                    }
                )

        # Resolve conflicts using priority system
        if not signal_results:
            # No signals, default to "other"
            return {"phase": "other", "confidence": 0.0, "signals": []}

        # Sort by priority (lower number = higher priority), then by confidence
        signal_results.sort(key=lambda x: (x["priority"], -x["confidence"]))

        # Take highest priority signal
        best_signal = signal_results[0]

        # Check for signal agreement (boosts confidence)
        agreeing_signals = [
            s for s in signal_results if s["phase"] == best_signal["phase"]
        ]

        # Boost confidence if multiple signals agree
        final_confidence = best_signal["confidence"]
        if len(agreeing_signals) > 1:
            # Boost by up to 0.15 for multiple agreeing signals
            boost = min(0.15, (len(agreeing_signals) - 1) * 0.075)
            final_confidence = min(1.0, final_confidence + boost)

        return {
            "phase": best_signal["phase"],
            "confidence": final_confidence,
            "signals": signal_results,
        }

    def get_detection_signals_for_logging(
        self, detection_result: dict[str, Any]
    ) -> list[dict[str, Any]]:
        """
        Convert detection result to loggable detection signals.

        Args:
            detection_result: Result from detect_phase()

        Returns:
            List of detection signal dictionaries
        """
        if "signals" not in detection_result:
            return []

        detection_signals = []

        for signal in detection_result["signals"]:
            detection_signals.append(
                {
                    "signal_type": signal["source"],
                    "signal_value": signal.get("value", f"{signal['source']}_signal"),
                    "confidence": signal["confidence"],
                }
            )

        return detection_signals
