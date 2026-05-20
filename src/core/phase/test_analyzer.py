"""
Test state analysis for phase detection.

Analyzes test execution results to determine development phase.
"""

import time


class TestExecutionAnalyzer:
    """
    Analyzes test execution state to detect development phase.

    Tracks test pass/fail status and transitions to infer whether
    the developer is writing new tests, debugging failures, or
    implementing features.
    """

    def __init__(self, staleness_threshold: float = 300.0) -> None:
        """
        Initialize test state analyzer.

        Args:
            staleness_threshold: Seconds after which test data is considered stale
        """
        self.staleness_threshold = staleness_threshold
        self.current_state: dict[str, any] | None = None
        self.last_update_time: float | None = None
        self.previous_state: dict[str, any] | None = None

    def update_test_state(self, passed: int, failed: int, total: int) -> None:
        """
        Update test execution state.

        Args:
            passed: Number of passing tests
            failed: Number of failing tests
            total: Total number of tests
        """
        self.previous_state = self.current_state

        self.current_state = {
            "passed": passed,
            "failed": failed,
            "total": total,
            "pass_rate": passed / total if total > 0 else 0.0,
        }

        self.last_update_time = time.time()

    def get_current_phase(self) -> str:
        """
        Get current phase based on test state.

        Returns:
            Detected phase name
        """
        result = self.get_phase_with_confidence()
        return result["phase"]

    def get_phase_with_confidence(self) -> dict[str, any]:
        """
        Get phase with confidence score.

        Returns:
            Dictionary with 'phase' and 'confidence' keys
        """
        # Check if we have recent test data
        if not self._has_recent_data():
            return {"phase": "other", "confidence": 0.0}

        assert self.current_state is not None

        failed = self.current_state["failed"]
        total = self.current_state["total"]
        pass_rate = self.current_state["pass_rate"]

        # Calculate confidence based on data freshness
        confidence = self._calculate_confidence()

        # Determine phase based on test state
        if failed > 0:
            # Tests are failing -> debugging
            return {"phase": "debugging", "confidence": confidence}

        elif pass_rate == 1.0:
            # All tests passing
            if self.previous_state and self.previous_state.get("failed", 0) > 0:
                # Just fixed failing tests -> implementation
                return {"phase": "implementation", "confidence": confidence * 0.9}
            else:
                # Tests passing, writing more tests or implementing
                return {"phase": "test-writing", "confidence": confidence * 0.8}

        else:
            # Edge case: no test results
            return {"phase": "other", "confidence": 0.3}

    def _has_recent_data(self) -> bool:
        """Check if test data is recent enough to be relevant."""
        if self.last_update_time is None or self.current_state is None:
            return False

        elapsed = time.time() - self.last_update_time
        return elapsed < self.staleness_threshold

    def _calculate_confidence(self) -> float:
        """Calculate confidence based on data freshness."""
        if self.last_update_time is None:
            return 0.0

        elapsed = time.time() - self.last_update_time

        # Confidence decays linearly from 0.95 to 0.5 over threshold period
        if elapsed < self.staleness_threshold:
            decay_factor = elapsed / self.staleness_threshold
            return 0.95 - (0.45 * decay_factor)
        else:
            return 0.3  # Stale data, low confidence
