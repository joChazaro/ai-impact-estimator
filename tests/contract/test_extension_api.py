"""
Contract tests for IDE Extension API.

Tests verify that the core library provides the expected API surface
for IDE extensions to interact with the impact estimator.
"""

import json
from pathlib import Path
from uuid import UUID

import pytest


class TestImpactEstimatorAPI:
    """Contract tests for core library API exposed to IDE extensions."""

    def test_session_manager_can_be_imported(self) -> None:
        """Test that SessionManager can be imported from core library."""
        from src.core.tracking.session_manager import SessionManager

        assert SessionManager is not None

    def test_interaction_capture_can_be_imported(self) -> None:
        """Test that InteractionCapture can be imported."""
        from src.core.tracking.capture import InteractionCapture

        assert InteractionCapture is not None

    def test_session_manager_initialization(self) -> None:
        """Test SessionManager can be initialized with configuration."""
        from src.core.models.config import Configuration
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)

        assert manager is not None
        assert manager.active_session is None

    def test_start_session_returns_session_id(self) -> None:
        """Test starting a session returns valid UUID session ID."""
        from src.core.models.config import Configuration
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)

        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        assert isinstance(session_id, UUID)
        assert manager.active_session is not None
        assert manager.active_session.session_id == session_id

    def test_capture_interaction_accepts_required_fields(self) -> None:
        """Test InteractionCapture accepts interaction with required fields."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        # Capture interaction
        interaction_id = capture.capture(
            session_id=session_id,
            model="gpt-4-turbo",
            vendor="openai",
            interaction_type="completion",
            prompt_tokens=100,
            completion_tokens=50,
            file_path="/test/file.py",
        )

        assert isinstance(interaction_id, UUID)

    def test_end_session_marks_session_complete(self) -> None:
        """Test ending a session changes status to completed."""
        from src.core.models.config import Configuration
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)

        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        manager.end_session(session_id)

        assert manager.active_session is None or manager.active_session.status == "completed"

    def test_session_persistence_contract(self, tmp_path: Path) -> None:
        """Test sessions can be persisted and loaded from disk."""
        from src.core.models.config import Configuration
        from src.core.tracking.session_manager import SessionManager
        from src.core.tracking.storage import SessionStorage

        config = Configuration()
        storage = SessionStorage(storage_path=tmp_path)

        manager = SessionManager(config=config, storage=storage)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        # Persist session
        storage.save_session(manager.active_session)

        # Verify session file exists
        session_files = list(tmp_path.glob("*.json"))
        assert len(session_files) > 0

    def test_get_session_metrics_returns_aggregated_data(self) -> None:
        """Test retrieving aggregated metrics from active session."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        # Capture some interactions
        for _ in range(3):
            capture.capture(
                session_id=session_id,
                model="gpt-4-turbo",
                vendor="openai",
                interaction_type="completion",
                prompt_tokens=100,
                completion_tokens=50,
                file_path="/test/file.py",
            )

        # Get metrics
        metrics = manager.get_session_metrics(session_id)

        assert metrics is not None
        assert metrics["total_interactions"] == 3
        assert metrics["total_tokens"] == 450  # (100 + 50) * 3

    def test_performance_contract_capture_latency(self) -> None:
        """Test that interaction capture meets <10ms latency requirement."""
        import time

        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        # Measure capture time
        start = time.perf_counter()
        capture.capture(
            session_id=session_id,
            model="gpt-4-turbo",
            vendor="openai",
            interaction_type="completion",
            prompt_tokens=100,
            completion_tokens=50,
            file_path="/test/file.py",
        )
        end = time.perf_counter()

        latency_ms = (end - start) * 1000
        assert latency_ms < 10.0, f"Capture latency {latency_ms:.2f}ms exceeds 10ms requirement"

    def test_error_handling_unknown_model_graceful(self) -> None:
        """Test that unknown models are handled gracefully without crashing."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        # Should not raise exception for unknown model
        interaction_id = capture.capture(
            session_id=session_id,
            model="totally-unknown-model-xyz",
            vendor="unknown",
            interaction_type="completion",
            prompt_tokens=100,
            completion_tokens=50,
            file_path="/test/file.py",
        )

        assert isinstance(interaction_id, UUID)


class TestAPIPerformanceContract:
    """Performance contract tests."""

    def test_memory_footprint_contract(self) -> None:
        """Test memory footprint stays within bounds for active session."""
        import sys

        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        # Capture 100 interactions (typical for short session)
        for i in range(100):
            capture.capture(
                session_id=session_id,
                model="gpt-4-turbo",
                vendor="openai",
                interaction_type="completion",
                prompt_tokens=100,
                completion_tokens=50,
                file_path=f"/test/file{i % 10}.py",
            )

        # Memory check (rough estimate)
        # Session + 100 interactions should be well under 1MB
        session_size = sys.getsizeof(manager.active_session)
        assert session_size < 1_000_000, f"Session memory {session_size} bytes exceeds limit"
