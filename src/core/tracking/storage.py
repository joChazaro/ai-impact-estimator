"""
Session storage for persistence to disk.

Handles saving and loading sessions to/from JSON files.
"""

import json
from pathlib import Path
from uuid import UUID

from ..models.session import DevelopmentSession


class SessionStorage:
    """
    Handles session persistence to local JSON files.

    Stores sessions in .ai-impact/sessions/ directory with batched writes
    to minimize I/O overhead.
    """

    def __init__(self, storage_path: Path) -> None:
        """
        Initialize SessionStorage.

        Args:
            storage_path: Directory path for session storage
        """
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

        # File for tracking active session ID
        self._active_session_file = self.storage_path / ".active_session"

    def save_session(self, session: DevelopmentSession) -> None:
        """
        Save session to disk.

        Args:
            session: DevelopmentSession to save
        """
        file_path = self.storage_path / f"{session.session_id}.json"

        # Convert session to dict
        session_data = session.to_dict()

        # Write to file
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(session_data, f, indent=2, default=str)

    def load_session(self, session_id: UUID) -> DevelopmentSession | None:
        """
        Load session from disk.

        Args:
            session_id: Session UUID to load

        Returns:
            DevelopmentSession or None if not found
        """
        from ..models.interaction import AIInteraction

        file_path = self.storage_path / f"{session_id}.json"

        if not file_path.exists():
            return None

        with open(file_path, "r", encoding="utf-8") as f:
            session_data = json.load(f)

        # Convert back to DevelopmentSession
        session = DevelopmentSession(
            project_name=session_data["project_name"],
            project_path=session_data["project_path"],
        )
        session.session_id = UUID(session_data["session_id"])

        # Restore interactions
        if "interactions" in session_data:
            for interaction_data in session_data["interactions"]:
                interaction = AIInteraction(
                    session_id=UUID(interaction_data["session_id"]),
                    model=interaction_data["model"],
                    vendor=interaction_data["vendor"],
                    type=interaction_data["type"],
                    prompt_tokens=interaction_data["prompt_tokens"],
                    completion_tokens=interaction_data["completion_tokens"],
                    file_path=interaction_data.get("file_path", ""),
                    project_name=interaction_data["project_name"],
                    git_branch=interaction_data.get("git_branch"),
                    phase=interaction_data.get("phase"),
                    phase_confidence=interaction_data.get("phase_confidence", 0.0),
                )
                interaction.interaction_id = UUID(interaction_data["interaction_id"])
                session.interactions.append(interaction)

        return session

    def save_active_session_id(self, session_id: UUID) -> None:
        """
        Save active session ID for crash recovery.

        Args:
            session_id: Session UUID to mark as active
        """
        with open(self._active_session_file, "w", encoding="utf-8") as f:
            f.write(str(session_id))

    def load_active_session_id(self) -> UUID | None:
        """
        Load last active session ID for crash recovery.

        Returns:
            UUID of last active session or None
        """
        if not self._active_session_file.exists():
            return None

        with open(self._active_session_file, "r", encoding="utf-8") as f:
            session_id_str = f.read().strip()
            return UUID(session_id_str) if session_id_str else None

    def list_sessions(self) -> list[UUID]:
        """
        List all stored session IDs.

        Returns:
            List of session UUIDs
        """
        session_files = self.storage_path.glob("*.json")
        session_ids = []

        for file_path in session_files:
            try:
                session_id = UUID(file_path.stem)
                session_ids.append(session_id)
            except ValueError:
                # Skip invalid filenames
                continue

        return session_ids

    def delete_session(self, session_id: UUID) -> bool:
        """
        Delete session file from disk.

        Args:
            session_id: Session UUID to delete

        Returns:
            True if deleted, False if not found
        """
        file_path = self.storage_path / f"{session_id}.json"

        if file_path.exists():
            file_path.unlink()
            return True

        return False

    def get_storage_size_bytes(self) -> int:
        """
        Get total storage size used by sessions.

        Returns:
            Size in bytes
        """
        total_size = 0

        for file_path in self.storage_path.glob("*.json"):
            total_size += file_path.stat().st_size

        return total_size
