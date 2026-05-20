"""
Unit tests for tracking components.

Tests verify individual tracking components work correctly in isolation.
"""

from datetime import datetime, timezone
from uuid import UUID

import pytest


class TestEventQueue:
    """Unit tests for async event queue."""

    def test_event_queue_creation(self) -> None:
        """Test EventQueue can be created."""
        from src.core.tracking.queue import EventQueue

        queue = EventQueue()
        assert queue is not None
        assert queue.size() == 0

    def test_event_queue_enqueue_dequeue(self) -> None:
        """Test basic enqueue/dequeue operations."""
        from src.core.tracking.queue import EventQueue

        queue = EventQueue()

        event = {"type": "capture", "data": "test"}
        queue.enqueue(event)

        assert queue.size() == 1

        dequeued = queue.dequeue()
        assert dequeued == event
        assert queue.size() == 0

    def test_event_queue_fifo_order(self) -> None:
        """Test events are processed in FIFO order."""
        from src.core.tracking.queue import EventQueue

        queue = EventQueue()

        events = [{"id": i} for i in range(5)]
        for event in events:
            queue.enqueue(event)

        for i in range(5):
            dequeued = queue.dequeue()
            assert dequeued["id"] == i


class TestInteractionCapture:
    """Unit tests for InteractionCapture class."""

    def test_interaction_capture_initialization(self) -> None:
        """Test InteractionCapture can be initialized."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        capture = InteractionCapture(session_manager=manager)

        assert capture is not None

    def test_capture_creates_valid_interaction(self) -> None:
        """Test capture creates AIInteraction with all required fields."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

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

        interaction = capture.get_interaction(interaction_id)
        assert interaction.model == "gpt-4-turbo"
        assert interaction.vendor == "openai"
        assert interaction.type == "completion"
        assert interaction.prompt_tokens == 100
        assert interaction.completion_tokens == 50
        assert interaction.total_tokens == 150


class TestSessionManager:
    """Unit tests for SessionManager class."""

    def test_session_manager_initialization(self) -> None:
        """Test SessionManager initializes correctly."""
        from src.core.models.config import Configuration
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)

        assert manager is not None
        assert manager.active_session is None

    def test_start_session_creates_new_session(self) -> None:
        """Test starting a session creates DevelopmentSession."""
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
        assert manager.active_session.status == "active"

    def test_cannot_start_session_while_one_active(self) -> None:
        """Test starting a new session while one is active raises error."""
        from src.core.models.config import Configuration
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)

        manager.start_session(project_name="test-1", project_path="/path/1")

        with pytest.raises(RuntimeError):
            manager.start_session(project_name="test-2", project_path="/path/2")

    def test_end_session_updates_status(self) -> None:
        """Test ending a session updates status to completed."""
        from src.core.models.config import Configuration
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)

        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        manager.end_session(session_id)

        completed_session = manager.get_session(session_id)
        assert completed_session.status == "completed"
        assert completed_session.end_time is not None

    def test_get_session_metrics_returns_aggregated_data(self) -> None:
        """Test retrieving aggregated metrics from session."""
        from src.core.models.config import Configuration
        from src.core.models.interaction import AIInteraction
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)

        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        # Create a test interaction
        test_interaction = AIInteraction(
            session_id=session_id,
            model="gpt-4-turbo",
            vendor="openai",
            type="completion",
            prompt_tokens=100,
            completion_tokens=50,
            file_path="/test/file.py",
            project_name="test-project",
        )

        # Add interaction to session
        manager.active_session.add_interaction(test_interaction)

        metrics = manager.get_session_metrics(session_id)

        assert "total_interactions" in metrics
        assert "total_tokens" in metrics
        assert "total_cost_usd" in metrics
        assert metrics["total_interactions"] == 1
        assert metrics["total_tokens"] == 150


class TestSessionStorage:
    """Unit tests for session persistence."""

    def test_session_storage_initialization(self, tmp_path) -> None:
        """Test SessionStorage initializes with storage path."""
        from src.core.tracking.storage import SessionStorage

        storage = SessionStorage(storage_path=tmp_path)
        assert storage is not None
        assert storage.storage_path == tmp_path

    def test_save_session_creates_file(self, tmp_path) -> None:
        """Test saving session creates JSON file."""
        from src.core.models.config import Configuration
        from src.core.tracking.session_manager import SessionManager
        from src.core.tracking.storage import SessionStorage

        config = Configuration()
        storage = SessionStorage(storage_path=tmp_path)
        manager = SessionManager(config=config, storage=storage)

        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        storage.save_session(manager.active_session)

        session_files = list(tmp_path.glob("*.json"))
        assert len(session_files) == 1

    def test_load_session_restores_data(self, tmp_path) -> None:
        """Test loading session restores all data."""
        from src.core.models.config import Configuration
        from src.core.tracking.session_manager import SessionManager
        from src.core.tracking.storage import SessionStorage

        config = Configuration()
        storage = SessionStorage(storage_path=tmp_path)
        manager = SessionManager(config=config, storage=storage)

        # Create and save session
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        storage.save_session(manager.active_session)

        # Load it back
        loaded_session = storage.load_session(session_id)

        assert loaded_session.session_id == session_id
        assert loaded_session.project_name == "test-project"
