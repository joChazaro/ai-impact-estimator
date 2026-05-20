"""
Development phase data models.

Represents stages in the spec-driven development cycle.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class PhaseType(str, Enum):
    """Development phase types."""

    SPECIFICATION = "specification"
    TEST_WRITING = "test-writing"
    IMPLEMENTATION = "implementation"
    DEBUGGING = "debugging"
    REFACTORING = "refactoring"
    OTHER = "other"


class DetectionSignal(BaseModel):
    """Signal that triggered phase detection."""

    signal_type: str = Field(description="Type of signal (commit_message, test_state, file_pattern, temporal)")
    signal_value: str = Field(description="Actual signal content")
    confidence: float = Field(ge=0.0, le=1.0, description="Signal confidence (0.0-1.0)")

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "signal_type": "file_pattern",
                "signal_value": "tests/test_feature.py",
                "confidence": 0.9,
            }
        }


class AggregatedPhaseMetrics(BaseModel):
    """Aggregated metrics for a phase."""

    total_interactions: int = Field(default=0, description="Total interactions in phase")
    total_tokens: int = Field(default=0, description="Total tokens in phase")
    total_cost_usd: float = Field(default=0.0, description="Total cost in USD")
    total_energy_kwh: float = Field(default=0.0, description="Total energy in kWh")
    total_carbon_kg_co2e: float = Field(default=0.0, description="Total carbon in kg CO2e")
    total_water_liters: float = Field(default=0.0, description="Total water in liters")


class DevelopmentPhase(BaseModel):
    """
    A stage in the spec-driven development cycle.

    Tracks when different phases (specification, testing, implementation, etc.)
    occur within a development session for phase-aware impact reporting.

    Attributes:
        phase_id: Unique identifier for this phase
        session_id: ID of the parent session
        phase_type: Type of development phase
        start_time: When this phase began
        end_time: When this phase ended (None if current)
        detection_signals: Signals that triggered phase detection
        interactions_in_phase: IDs of interactions during this phase
        aggregated_metrics: Cumulative totals for this phase
    """

    phase_id: UUID = Field(default_factory=uuid4, description="Unique phase identifier")
    session_id: UUID = Field(description="Parent session ID")
    phase_type: PhaseType = Field(description="Type of development phase")
    start_time: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Phase start time",
    )
    end_time: datetime | None = Field(default=None, description="Phase end time")
    detection_signals: list[DetectionSignal] = Field(
        default_factory=list, description="Signals that triggered detection"
    )
    interactions_in_phase: list[UUID] = Field(
        default_factory=list, description="Interaction IDs in this phase"
    )
    aggregated_metrics: AggregatedPhaseMetrics = Field(
        default_factory=AggregatedPhaseMetrics,
        description="Aggregated metrics",
    )

    def complete_phase(self) -> None:
        """Mark phase as complete."""
        if self.end_time is None:
            self.end_time = datetime.now(timezone.utc)

    def add_interaction(self, interaction_id: UUID, metrics: dict[str, Any]) -> None:
        """
        Add interaction to phase and update metrics.

        Args:
            interaction_id: ID of the interaction
            metrics: Dictionary with metrics to add
        """
        self.interactions_in_phase.append(interaction_id)

        # Update aggregated metrics
        self.aggregated_metrics.total_interactions += 1
        self.aggregated_metrics.total_tokens += metrics.get("tokens", 0)
        self.aggregated_metrics.total_cost_usd += metrics.get("cost_usd", 0.0)
        self.aggregated_metrics.total_energy_kwh += metrics.get("energy_kwh", 0.0)
        self.aggregated_metrics.total_carbon_kg_co2e += metrics.get("carbon_kg_co2e", 0.0)
        self.aggregated_metrics.total_water_liters += metrics.get("water_liters", 0.0)

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "phase_id": "550e8400-e29b-41d4-a716-446655440000",
                "session_id": "660e8400-e29b-41d4-a716-446655440000",
                "phase_type": "test-writing",
                "start_time": "2026-05-20T10:30:00Z",
                "end_time": "2026-05-20T11:45:00Z",
                "detection_signals": [
                    {
                        "signal_type": "file_pattern",
                        "signal_value": "tests/test_feature.py",
                        "confidence": 0.9,
                    }
                ],
                "interactions_in_phase": ["770e8400-e29b-41d4-a716-446655440000"],
                "aggregated_metrics": {
                    "total_interactions": 5,
                    "total_tokens": 1250,
                    "total_cost_usd": 0.025,
                    "total_energy_kwh": 0.0015,
                    "total_carbon_kg_co2e": 0.0007,
                    "total_water_liters": 0.0023,
                },
            }
        }
