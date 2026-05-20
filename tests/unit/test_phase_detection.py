"""
Unit tests for phase detection functionality.

Tests file pattern matching, test state analysis, and commit message parsing.
"""

import pytest

from src.core.phase.patterns import FilePatternMatcher
from src.core.phase.test_analyzer import TestExecutionAnalyzer
from src.core.phase.commit_parser import CommitMessageParser


class TestFilePatternMatching:
    """Test file pattern matching for phase detection."""

    def test_specification_phase_detection_from_spec_files(self) -> None:
        """Test specification phase detected from spec.md files."""
        matcher = FilePatternMatcher()

        spec_files = [
            "docs/spec.md",
            "specs/feature-spec.md",
            "requirements-spec.md",
            ".specify/spec.md",
            "SPEC.md",
        ]

        for file_path in spec_files:
            phase = matcher.detect_phase(file_path)
            assert (
                phase == "specification"
            ), f"Expected 'specification' for {file_path}, got {phase}"

    def test_test_writing_phase_detection_from_test_files(self) -> None:
        """Test test-writing phase detected from test files."""
        matcher = FilePatternMatcher()

        test_files = [
            "tests/test_feature.py",
            "test/unit/test_module.py",
            "src/__tests__/component.test.ts",
            "spec/feature_spec.rb",
            "tests/integration/test_api.py",
        ]

        for file_path in test_files:
            phase = matcher.detect_phase(file_path)
            assert (
                phase == "test-writing"
            ), f"Expected 'test-writing' for {file_path}, got {phase}"

    def test_implementation_phase_detection_from_source_files(self) -> None:
        """Test implementation phase detected from source code files."""
        matcher = FilePatternMatcher()

        source_files = [
            "src/core/calculator.py",
            "lib/utils.ts",
            "app/models/user.rb",
            "pkg/server/handler.go",
            "src/components/Button.tsx",
        ]

        for file_path in source_files:
            phase = matcher.detect_phase(file_path)
            assert (
                phase == "implementation"
            ), f"Expected 'implementation' for {file_path}, got {phase}"

    def test_other_phase_for_unrecognized_files(self) -> None:
        """Test 'other' phase for unrecognized file patterns."""
        matcher = FilePatternMatcher()

        other_files = [
            "README.md",
            "package.json",
            ".gitignore",
            "docs/guide.md",
            "config.yaml",
        ]

        for file_path in other_files:
            phase = matcher.detect_phase(file_path)
            assert phase == "other", f"Expected 'other' for {file_path}, got {phase}"

    def test_confidence_scores_for_patterns(self) -> None:
        """Test confidence scores are appropriate for different patterns."""
        matcher = FilePatternMatcher()

        # Strong patterns should have high confidence
        result = matcher.detect_with_confidence("tests/test_feature.py")
        assert result["phase"] == "test-writing"
        assert result["confidence"] >= 0.9

        # Weaker patterns should have moderate confidence
        result = matcher.detect_with_confidence("utils.py")
        assert result["phase"] == "implementation"
        assert 0.5 <= result["confidence"] < 0.9


class TestTestStateTransitionDetection:
    """Test test state analysis for phase detection."""

    def test_debugging_phase_when_tests_failing(self) -> None:
        """Test debugging phase detected when tests are failing."""
        analyzer = TestExecutionAnalyzer()

        # Initial failing state
        analyzer.update_test_state(passed=5, failed=3, total=8)

        phase = analyzer.get_current_phase()
        assert phase == "debugging", "Expected debugging when tests failing"

    def test_test_writing_phase_when_tests_passing(self) -> None:
        """Test test-writing phase when tests are passing."""
        analyzer = TestExecutionAnalyzer()

        # All tests passing
        analyzer.update_test_state(passed=10, failed=0, total=10)

        phase = analyzer.get_current_phase()
        assert phase == "test-writing", "Expected test-writing when all tests pass"

    def test_implementation_phase_after_fixing_failing_tests(self) -> None:
        """Test transition to implementation after fixing tests."""
        analyzer = TestExecutionAnalyzer()

        # Start with failing tests (debugging)
        analyzer.update_test_state(passed=5, failed=3, total=8)
        assert analyzer.get_current_phase() == "debugging"

        # Fix tests (now all passing -> implementation)
        analyzer.update_test_state(passed=8, failed=0, total=8)
        phase = analyzer.get_current_phase()

        # After fixing, could be implementation or test-writing
        assert phase in [
            "implementation",
            "test-writing",
        ], f"Expected implementation or test-writing after fixing, got {phase}"

    def test_confidence_decreases_without_recent_test_execution(self) -> None:
        """Test confidence decreases when no recent test execution."""
        analyzer = TestExecutionAnalyzer()

        # Recent test execution
        analyzer.update_test_state(passed=10, failed=0, total=10)
        result = analyzer.get_phase_with_confidence()
        initial_confidence = result["confidence"]

        # Simulate time passing without test execution
        import time

        time.sleep(0.1)  # Brief delay

        result_later = analyzer.get_phase_with_confidence()

        # Confidence should decrease or signal should become stale
        assert (
            result_later["confidence"] <= initial_confidence
            or result_later["phase"] == "other"
        )


class TestCommitMessageParsing:
    """Test commit message parsing for phase detection."""

    def test_refactoring_phase_from_refactor_prefix(self) -> None:
        """Test refactoring phase detected from 'refactor:' prefix."""
        parser = CommitMessageParser()

        refactor_messages = [
            "refactor: extract utility functions",
            "refactor(api): simplify endpoint handlers",
            "Refactor: reorganize module structure",
        ]

        for message in refactor_messages:
            phase = parser.detect_phase(message)
            assert (
                phase == "refactoring"
            ), f"Expected 'refactoring' for '{message}', got {phase}"

    def test_implementation_phase_from_feat_prefix(self) -> None:
        """Test implementation phase from 'feat:' or 'feature:' prefix."""
        parser = CommitMessageParser()

        feature_messages = [
            "feat: add user authentication",
            "feature: implement payment processing",
            "feat(ui): add dashboard component",
        ]

        for message in feature_messages:
            phase = parser.detect_phase(message)
            assert (
                phase == "implementation"
            ), f"Expected 'implementation' for '{message}', got {phase}"

    def test_debugging_phase_from_fix_prefix(self) -> None:
        """Test debugging phase from 'fix:' prefix."""
        parser = CommitMessageParser()

        fix_messages = [
            "fix: resolve login bug",
            "fix(api): correct response format",
            "bugfix: handle edge case in parser",
        ]

        for message in fix_messages:
            phase = parser.detect_phase(message)
            assert (
                phase == "debugging"
            ), f"Expected 'debugging' for '{message}', got {phase}"

    def test_test_writing_phase_from_test_prefix(self) -> None:
        """Test test-writing phase from 'test:' prefix."""
        parser = CommitMessageParser()

        test_messages = [
            "test: add unit tests for calculator",
            "test(integration): verify API endpoints",
            "tests: improve coverage for user module",
        ]

        for message in test_messages:
            phase = parser.detect_phase(message)
            assert (
                phase == "test-writing"
            ), f"Expected 'test-writing' for '{message}', got {phase}"

    def test_confidence_based_on_conventional_commits(self) -> None:
        """Test confidence higher for conventional commit format."""
        parser = CommitMessageParser()

        # Conventional format (high confidence)
        result = parser.detect_with_confidence("feat: add new feature")
        assert result["confidence"] >= 0.8

        # Non-conventional format (lower confidence)
        result = parser.detect_with_confidence("added a feature")
        assert result["confidence"] < 0.8 or result["phase"] == "other"
