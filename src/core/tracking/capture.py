"""
Interaction capture for AI usage tracking.

Provides <10ms latency capture of AI interactions.
"""

from datetime import datetime, timezone
from typing import Any, Literal
from uuid import UUID, uuid4

from ..calculation.calculator import ImpactCalculator
from ..models.interaction import AIInteraction
from ..models.loader import get_model_profile_or_unknown
from .session_manager import SessionManager


class InteractionCapture:
    """
    Captures AI interactions with minimal latency.

    Design goal: <10ms capture latency to avoid impacting developer workflow.
    """

    def __init__(self, session_manager: SessionManager) -> None:
        """
        Initialize InteractionCapture.

        Args:
            session_manager: SessionManager instance
        """
        self.session_manager = session_manager
        self._interactions: dict[UUID, AIInteraction] = {}
        self._calculator = ImpactCalculator(config=session_manager.config)

    def capture(
        self,
        session_id: UUID,
        model: str,
        vendor: str,
        interaction_type: Literal["completion", "chat", "inline", "refactor"],
        prompt_tokens: int,
        completion_tokens: int,
        file_path: str,
        phase: str | None = None,
        phase_confidence: float = 0.0,
    ) -> UUID:
        """
        Capture an AI interaction.

        Args:
            session_id: Session UUID
            model: Model identifier
            vendor: Vendor/provider name
            interaction_type: Type of interaction
            prompt_tokens: Prompt token count
            completion_tokens: Completion token count
            file_path: File path when interaction occurred
            phase: Optional development phase
            phase_confidence: Optional phase detection confidence

        Returns:
            Interaction UUID

        Raises:
            ValueError: If session not found
        """
        session = self.session_manager.get_session(session_id)

        if session is None:
            raise ValueError(f"Session {session_id} not found")

        # Create interaction
        interaction = AIInteraction(
            session_id=session_id,
            timestamp=datetime.now(timezone.utc),
            type=interaction_type,
            model=model,
            vendor=vendor,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            file_path=file_path,
            project_name=session.project_name,
            git_branch=session.project_context.git_branch
            if session.project_context
            else None,
            phase=phase,
            phase_confidence=phase_confidence,
        )

        # Store interaction
        self._interactions[interaction.interaction_id] = interaction

        # Add to session
        session.add_interaction(interaction)
        
        # Calculate impact and update aggregated metrics
        profile = get_model_profile_or_unknown(model)
        impact = self._calculator.calculate(interaction, profile)
        session.update_aggregated_metrics(
            cost=impact.cost_usd,
            energy=impact.kwh_total,
            carbon=impact.kg_co2e,
            water=impact.liters_total,
        )

        return interaction.interaction_id

    def capture_with_auto_session(
        self,
        project_name: str,
        project_path: str,
        model: str,
        vendor: str,
        interaction_type: Literal["completion", "chat", "inline", "refactor"],
        prompt_tokens: int,
        completion_tokens: int,
        file_path: str,
    ) -> UUID:
        """
        Capture interaction, auto-starting session if needed.

        Args:
            project_name: Project name
            project_path: Project path
            model: Model identifier
            vendor: Vendor name
            interaction_type: Interaction type
            prompt_tokens: Prompt tokens
            completion_tokens: Completion tokens
            file_path: File path

        Returns:
            Interaction UUID
        """
        # Auto-start session if needed
        if self.session_manager.active_session is None:
            session_id = self.session_manager.start_session(
                project_name=project_name, project_path=project_path
            )
        else:
            session_id = self.session_manager.active_session.session_id

        return self.capture(
            session_id=session_id,
            model=model,
            vendor=vendor,
            interaction_type=interaction_type,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            file_path=file_path,
        )

    def capture_from_vscode_event(
        self, session_id: UUID, event: dict[str, Any], file_path: str
    ) -> UUID:
        """
        Capture interaction from VS Code event format.

        Args:
            session_id: Session UUID
            event: VS Code event data
            file_path: File path

        Returns:
            Interaction UUID
        """
        # Extract model from event
        model = event.get("model", "unknown")

        # Extract token counts from usage field
        usage = event.get("usage", {})
        prompt_tokens = usage.get("prompt_tokens", 0)
        completion_tokens = usage.get("completion_tokens", 0)

        # Determine interaction type from event type
        event_type = event.get("type", "languageModel.request")
        interaction_type = "completion"  # Default
        if "chat" in event_type.lower():
            interaction_type = "chat"

        return self.capture(
            session_id=session_id,
            model=model,
            vendor="openai",  # Assume OpenAI for now
            interaction_type=interaction_type,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            file_path=file_path,
        )

    def get_interaction(self, interaction_id: UUID) -> AIInteraction | None:
        """
        Get interaction by ID.

        Args:
            interaction_id: Interaction UUID

        Returns:
            AIInteraction or None
        """
        return self._interactions.get(interaction_id)
