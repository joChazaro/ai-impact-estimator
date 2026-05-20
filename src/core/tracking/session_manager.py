"""
Session manager for development session lifecycle.

Manages session creation, tracking, and finalization.
"""

from pathlib import Path
from typing import Any
from uuid import UUID

from ..models.config import Configuration
from ..models.session import DevelopmentSession


class SessionManager:
    """
    Manages development session lifecycle.

    Handles session creation, tracking active sessions, and session finalization.
    """

    def __init__(self, config: Configuration, storage: Any | None = None) -> None:
        """
        Initialize SessionManager.

        Args:
            config: Configuration instance
            storage: Optional storage backend for persistence
        """
        self.config = config
        self.storage = storage
        self.active_session: DevelopmentSession | None = None
        self._session_history: dict[UUID, DevelopmentSession] = {}

    def start_session(
        self,
        project_name: str,
        project_path: str,
        git_repository: str | None = None,
        git_branch: str | None = None,
    ) -> UUID:
        """
        Start a new development session.

        Args:
            project_name: Name of the project
            project_path: Absolute path to project root
            git_repository: Optional git remote URL
            git_branch: Optional git branch name

        Returns:
            UUID session ID

        Raises:
            RuntimeError: If a session is already active
        """
        if self.active_session is not None:
            raise RuntimeError(
                f"Cannot start new session: session {self.active_session.session_id} is already active\n"
                "→ Why: Only one session can be active at a time\n"
                "→ How to fix: End the current session before starting a new one"
            )

        # Create session configuration from current config
        from ..models.session import SessionConfiguration

        session_config = SessionConfiguration(
            carbon_intensity_g_per_kwh=self.config.carbon_intensity_g_per_kwh,
            carbon_intensity_source=self.config.carbon_intensity_source,
            datacenter_pue=self.config.datacenter_pue,
            water_per_kwh=self.config.water_per_kwh,
        )

        self.active_session = DevelopmentSession(
            project_name=project_name,
            project_path=project_path,
            git_repository=git_repository,
            git_branch=git_branch,
            configuration=session_config,
        )

        self._session_history[self.active_session.session_id] = self.active_session

        return self.active_session.session_id

    def end_session(self, session_id: UUID) -> None:
        """
        End a development session.

        Args:
            session_id: ID of session to end

        Raises:
            ValueError: If session ID not found
        """
        session = self.get_session(session_id)

        if session is None:
            raise ValueError(
                f"Session {session_id} not found\n"
                "→ Why: Session may have already ended or never existed\n"
                "→ How to fix: Verify the session ID is correct"
            )

        session.complete_session()

        # Clear active session if this was it
        if (
            self.active_session is not None
            and self.active_session.session_id == session_id
        ):
            self.active_session = None

        # Generate report if configured
        if self.config.auto_generate_report:
            self._generate_report(session)

        # Persist if storage available
        if self.storage is not None:
            self.storage.save_session(session)

    def _generate_report(self, session: DevelopmentSession) -> Path | None:
        """
        Generate report for a session.

        Args:
            session: Session to generate report for

        Returns:
            Path to generated report, or None if generation disabled
        """
        from ..reporting.generator import ReportGenerator

        # Determine reports directory
        if self.config.reports_path:
            reports_dir = Path(self.config.reports_path)
        else:
            # Default to .ai-impact/reports/
            reports_dir = Path.cwd() / ".ai-impact" / "reports"

        reports_dir.mkdir(parents=True, exist_ok=True)

        generator = ReportGenerator(reports_dir=reports_dir)
        return generator.generate_report(session)

    def get_session(self, session_id: UUID) -> DevelopmentSession | None:
        """
        Get session by ID.

        Args:
            session_id: Session UUID

        Returns:
            DevelopmentSession or None if not found
        """
        return self._session_history.get(session_id)

    def get_session_metrics(self, session_id: UUID) -> dict[str, Any]:
        """
        Get aggregated metrics for a session.

        Args:
            session_id: Session UUID

        Returns:
            Dictionary of aggregated metrics

        Raises:
            ValueError: If session not found
        """
        session = self.get_session(session_id)

        if session is None:
            raise ValueError(f"Session {session_id} not found")

        return {
            "total_interactions": session.aggregated_metrics.total_interactions,
            "total_tokens": session.aggregated_metrics.total_tokens,
            "total_cost_usd": session.aggregated_metrics.total_cost_usd,
            "total_energy_kwh": session.aggregated_metrics.total_energy_kwh,
            "total_carbon_kg_co2e": session.aggregated_metrics.total_carbon_kg_co2e,
            "total_water_liters": session.aggregated_metrics.total_water_liters,
        }

    def abandon_session(self, session_id: UUID) -> None:
        """
        Mark session as abandoned (for crash recovery scenarios).

        Args:
            session_id: Session UUID
        """
        session = self.get_session(session_id)

        if session is not None:
            session.abandon_session()

            if (
                self.active_session is not None
                and self.active_session.session_id == session_id
            ):
                self.active_session = None
