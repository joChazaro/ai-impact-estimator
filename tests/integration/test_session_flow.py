"""
Integration tests for session flow.

Tests verify session lifecycle management, interaction tracking,
and data persistence in realistic scenarios.
"""

import json
from pathlib import Path
from uuid import UUID

import pytest


class TestSessionFlow:
    """Integration tests for session lifecycle and interaction tracking."""

    def test_session_starts_automatically_on_first_interaction(self) -> None:
        """Test session auto-starts when first interaction is captured (T022)."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        capture = InteractionCapture(session_manager=manager)

        # No active session initially
        assert manager.active_session is None

        # Capture first interaction - should auto-start session
        interaction_id = capture.capture_with_auto_session(
            project_name="test-project",
            project_path="/path/to/project",
            model="gpt-4-turbo",
            vendor="openai",
            interaction_type="completion",
            prompt_tokens=100,
            completion_tokens=50,
            file_path="/test/file.py",
        )

        # Session should now be active
        assert manager.active_session is not None
        assert manager.active_session.status == "active"
        assert isinstance(interaction_id, UUID)

    def test_session_data_persists_to_disk(self, tmp_path: Path) -> None:
        """Test session data is persisted to .ai-impact/sessions/ (T025)."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager
        from src.core.tracking.storage import SessionStorage

        sessions_dir = tmp_path / "sessions"
        sessions_dir.mkdir(parents=True)

        config = Configuration()
        storage = SessionStorage(storage_path=sessions_dir)
        manager = SessionManager(config=config, storage=storage)

        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        # Capture interactions
        for i in range(5):
            capture.capture(
                session_id=session_id,
                model="gpt-4-turbo",
                vendor="openai",
                interaction_type="completion",
                prompt_tokens=100 + i * 10,
                completion_tokens=50 + i * 5,
                file_path="/test/file.py",
            )

        # Persist session
        storage.save_session(manager.active_session)

        # Verify file exists
        session_files = list(sessions_dir.glob("*.json"))
        assert len(session_files) > 0

        # Load and verify contents
        with open(session_files[0], "r") as f:
            data = json.load(f)
            assert data["project_name"] == "test-project"
            assert len(data["interactions"]) == 5

    def test_multiple_sessions_in_sequence(self, tmp_path: Path) -> None:
        """Test multiple sessions can be created and tracked sequentially."""
        from src.core.models.config import Configuration
        from src.core.tracking.session_manager import SessionManager
        from src.core.tracking.storage import SessionStorage

        sessions_dir = tmp_path / "sessions"
        sessions_dir.mkdir(parents=True)

        config = Configuration()
        storage = SessionStorage(storage_path=sessions_dir)
        manager = SessionManager(config=config, storage=storage)

        session_ids = []

        # Create 3 sessions sequentially
        for i in range(3):
            session_id = manager.start_session(
                project_name=f"project-{i}", project_path=f"/path/to/project-{i}"
            )
            session_ids.append(session_id)

            storage.save_session(manager.active_session)
            manager.end_session(session_id)

        # Verify all sessions persisted
        session_files = list(sessions_dir.glob("*.json"))
        assert len(session_files) == 3

    def test_session_metrics_update_incrementally(self) -> None:
        """Test session metrics update as interactions are added."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)

        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        # Check initial metrics
        metrics = manager.get_session_metrics(session_id)
        assert metrics["total_interactions"] == 0
        assert metrics["total_tokens"] == 0

        # Add interaction
        capture.capture(
            session_id=session_id,
            model="gpt-4-turbo",
            vendor="openai",
            interaction_type="completion",
            prompt_tokens=100,
            completion_tokens=50,
            file_path="/test/file.py",
        )

        # Metrics should update
        metrics = manager.get_session_metrics(session_id)
        assert metrics["total_interactions"] == 1
        assert metrics["total_tokens"] == 150

        # Add another
        capture.capture(
            session_id=session_id,
            model="gpt-3.5-turbo",
            vendor="openai",
            interaction_type="chat",
            prompt_tokens=200,
            completion_tokens=100,
            file_path="/test/file.py",
        )

        # Metrics should update again
        metrics = manager.get_session_metrics(session_id)
        assert metrics["total_interactions"] == 2
        assert metrics["total_tokens"] == 450  # 150 + 300

    def test_session_end_updates_status_and_timestamp(self) -> None:
        """Test ending a session updates status and end_time."""
        from src.core.models.config import Configuration
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)

        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        # Initially active with no end time
        assert manager.active_session.status == "active"
        assert manager.active_session.end_time is None

        # End session
        manager.end_session(session_id)

        # Should be completed with end time set
        completed_session = manager.get_session(session_id)
        assert completed_session.status == "completed"
        assert completed_session.end_time is not None
        assert completed_session.end_time > completed_session.start_time

    def test_session_crash_recovery(self, tmp_path: Path) -> None:
        """Test session can be recovered after IDE crash (T035)."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager
        from src.core.tracking.storage import SessionStorage

        sessions_dir = tmp_path / "sessions"
        sessions_dir.mkdir(parents=True)

        config = Configuration()
        storage = SessionStorage(storage_path=sessions_dir)

        # First instance - create session and save
        manager1 = SessionManager(config=config, storage=storage)
        session_id = manager1.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture1 = InteractionCapture(session_manager=manager1)
        capture1.capture(
            session_id=session_id,
            model="gpt-4-turbo",
            vendor="openai",
            interaction_type="completion",
            prompt_tokens=100,
            completion_tokens=50,
            file_path="/test/file.py",
        )

        # Save session and session ID
        storage.save_session(manager1.active_session)
        storage.save_active_session_id(session_id)

        # Simulate crash - create new manager instance
        manager2 = SessionManager(config=config, storage=storage)

        # Recover last active session
        recovered_id = storage.load_active_session_id()
        assert recovered_id == session_id

        recovered_session = storage.load_session(recovered_id)
        assert recovered_session is not None
        assert recovered_session.session_id == session_id
        assert len(recovered_session.interactions) == 1

    def test_real_time_metrics_update_within_one_second(self) -> None:
        """Test metrics update within 1 second of interaction capture (T040)."""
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

        # Record start time
        start_time = time.time()

        # Capture interaction
        capture.capture(
            session_id=session_id,
            model="gpt-4-turbo",
            vendor="openai",
            interaction_type="completion",
            prompt_tokens=1000,
            completion_tokens=500,
            file_path="/test/file.py",
        )

        # Check metrics were updated
        metrics = manager.get_session_metrics(session_id)
        elapsed_time = time.time() - start_time

        # Verify metrics are non-zero (updated)
        assert metrics["total_interactions"] == 1
        assert metrics["total_tokens"] == 1500
        assert metrics["total_cost_usd"] > 0

        # Verify update happened within 1 second
        assert elapsed_time < 1.0, f"Metrics update took {elapsed_time}s, expected <1s"

    def test_calculation_uses_correct_model_profile(self) -> None:
        """Test impact calculation uses correct model-specific profile (T041)."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        # Capture interaction with gpt-4-turbo
        capture.capture(
            session_id=session_id,
            model="gpt-4-turbo",
            vendor="openai",
            interaction_type="completion",
            prompt_tokens=1000,
            completion_tokens=500,
            file_path="/test/file.py",
        )

        metrics_gpt4 = manager.get_session_metrics(session_id)
        cost_gpt4 = metrics_gpt4["total_cost_usd"]

        # Start new session for different model
        manager.end_session(session_id)
        session_id2 = manager.start_session(
            project_name="test-project-2", project_path="/path/to/project"
        )

        # Capture same token count with gpt-3.5-turbo (cheaper)
        capture.capture(
            session_id=session_id2,
            model="gpt-3.5-turbo",
            vendor="openai",
            interaction_type="completion",
            prompt_tokens=1000,
            completion_tokens=500,
            file_path="/test/file.py",
        )

        metrics_gpt35 = manager.get_session_metrics(session_id2)
        cost_gpt35 = metrics_gpt35["total_cost_usd"]

        # Verify different models have different costs
        # GPT-4 Turbo is more expensive than GPT-3.5 Turbo
        assert cost_gpt4 > cost_gpt35, (
            f"Expected gpt-4-turbo (${cost_gpt4}) to cost more than "
            f"gpt-3.5-turbo (${cost_gpt35})"
        )

        # Both should have same token count
        assert metrics_gpt4["total_tokens"] == metrics_gpt35["total_tokens"] == 1500


class TestInteractionCapture:
    """Integration tests for interaction capture functionality."""

    def test_token_count_extraction_accuracy(self) -> None:
        """Test token counts are accurately extracted and stored (T024)."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        # Test various token counts
        test_cases = [
            (100, 50, 150),
            (0, 0, 0),
            (1000, 500, 1500),
            (1, 1, 2),
        ]

        for prompt_tokens, completion_tokens, expected_total in test_cases:
            interaction_id = capture.capture(
                session_id=session_id,
                model="gpt-4-turbo",
                vendor="openai",
                interaction_type="completion",
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                file_path="/test/file.py",
            )

            # Verify interaction has correct token counts
            interaction = capture.get_interaction(interaction_id)
            assert interaction.prompt_tokens == prompt_tokens
            assert interaction.completion_tokens == completion_tokens
            assert interaction.total_tokens == expected_total
