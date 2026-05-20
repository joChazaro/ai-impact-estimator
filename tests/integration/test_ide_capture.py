"""
Integration tests for IDE AI interaction capture.

Tests verify capture of different interaction types from IDE events
in realistic scenarios.
"""

from uuid import UUID

import pytest


class TestIDECapture:
    """Integration tests for capturing AI interactions from IDE events."""

    def test_multiple_interaction_types_captured(self) -> None:
        """Test capturing completion, chat, inline, and refactor interactions (T023)."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        # Test each interaction type
        interaction_types = ["completion", "chat", "inline", "refactor"]
        interaction_ids = []

        for interaction_type in interaction_types:
            interaction_id = capture.capture(
                session_id=session_id,
                model="gpt-4-turbo",
                vendor="openai",
                interaction_type=interaction_type,
                prompt_tokens=100,
                completion_tokens=50,
                file_path="/test/file.py",
            )
            interaction_ids.append(interaction_id)
            assert isinstance(interaction_id, UUID)

        # Verify all interactions recorded
        assert manager.active_session.aggregated_metrics.total_interactions == 4

        # Verify each interaction has correct type
        for i, expected_type in enumerate(interaction_types):
            interaction = capture.get_interaction(interaction_ids[i])
            assert interaction.type == expected_type

    def test_capture_from_mocked_vscode_events(self) -> None:
        """Test capturing interactions from mocked VS Code API events (T021)."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        # Mock VS Code Language Model API event
        mock_vscode_event = {
            "type": "languageModel.request",
            "model": "gpt-4",
            "messages": [{"role": "user", "content": "Write a function to parse JSON"}],
            "response": {"role": "assistant", "content": "Here's a function..."},
            "usage": {"prompt_tokens": 150, "completion_tokens": 200},
        }

        # Capture from mock event
        interaction_id = capture.capture_from_vscode_event(
            session_id=session_id, event=mock_vscode_event, file_path="/test/parser.py"
        )

        assert isinstance(interaction_id, UUID)

        # Verify captured interaction
        interaction = capture.get_interaction(interaction_id)
        assert interaction.model == "gpt-4"
        assert interaction.prompt_tokens == 150
        assert interaction.completion_tokens == 200
        assert interaction.file_path == "/test/parser.py"

    def test_capture_with_file_context(self) -> None:
        """Test interactions capture file path and project context."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="my-awesome-project",
            project_path="/Users/dev/projects/my-awesome-project",
        )

        capture = InteractionCapture(session_manager=manager)

        interaction_id = capture.capture(
            session_id=session_id,
            model="gpt-4-turbo",
            vendor="openai",
            interaction_type="completion",
            prompt_tokens=100,
            completion_tokens=50,
            file_path="/Users/dev/projects/my-awesome-project/src/main.py",
        )

        interaction = capture.get_interaction(interaction_id)
        assert interaction.project_name == "my-awesome-project"
        assert "main.py" in interaction.file_path

    def test_capture_with_git_context(self) -> None:
        """Test interactions capture git branch information when available."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project",
            project_path="/path/to/project",
            git_branch="feature/new-feature",
        )

        capture = InteractionCapture(session_manager=manager)

        interaction_id = capture.capture(
            session_id=session_id,
            model="gpt-4-turbo",
            vendor="openai",
            interaction_type="completion",
            prompt_tokens=100,
            completion_tokens=50,
            file_path="/path/to/project/src/feature.py",
        )

        interaction = capture.get_interaction(interaction_id)
        assert interaction.git_branch == "feature/new-feature"

    def test_rapid_interaction_capture(self) -> None:
        """Test capturing many interactions in quick succession."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        # Rapidly capture 50 interactions
        interaction_ids = []
        for i in range(50):
            interaction_id = capture.capture(
                session_id=session_id,
                model="gpt-4-turbo",
                vendor="openai",
                interaction_type="completion",
                prompt_tokens=100 + i,
                completion_tokens=50 + i,
                file_path=f"/test/file{i % 5}.py",
            )
            interaction_ids.append(interaction_id)

        # Verify all captured
        assert len(interaction_ids) == 50
        assert manager.active_session.aggregated_metrics.total_interactions == 50

    def test_capture_different_models(self) -> None:
        """Test capturing interactions from different AI models."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        models = [
            ("gpt-4-turbo", "openai"),
            ("gpt-3.5-turbo", "openai"),
            ("claude-3-opus", "anthropic"),
            ("claude-3-haiku", "anthropic"),
            ("github-copilot", "github"),
        ]

        for model, vendor in models:
            interaction_id = capture.capture(
                session_id=session_id,
                model=model,
                vendor=vendor,
                interaction_type="completion",
                prompt_tokens=100,
                completion_tokens=50,
                file_path="/test/file.py",
            )

            interaction = capture.get_interaction(interaction_id)
            assert interaction.model == model
            assert interaction.vendor == vendor

    def test_capture_with_phase_detection(self) -> None:
        """Test interactions can include phase detection information."""
        from src.core.models.config import Configuration
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        # Capture with phase hint
        interaction_id = capture.capture(
            session_id=session_id,
            model="gpt-4-turbo",
            vendor="openai",
            interaction_type="completion",
            prompt_tokens=100,
            completion_tokens=50,
            file_path="/path/to/project/tests/test_feature.py",
            phase="test-writing",
            phase_confidence=0.9,
        )

        interaction = capture.get_interaction(interaction_id)
        assert interaction.phase == "test-writing"
        assert interaction.phase_confidence == 0.9
