"""
DevelopmentSession data class for session tracking.

Represents a continuous period of development work with aggregated metrics.
"""

from datetime import datetime, timezone
from typing import Any, Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator

from .interaction import AIInteraction


class ProjectContext(BaseModel):
    """Project context information."""

    project_name: str = Field(description="Project name")
    project_path: str = Field(description="Absolute path to project root")
    git_repository: str | None = Field(default=None, description="Git remote URL")
    git_branch: str | None = Field(default=None, description="Active git branch")


class SessionConfiguration(BaseModel):
    """Session-specific configuration snapshot."""

    carbon_intensity_g_per_kwh: float = Field(default=475.0, description="Carbon intensity")
    carbon_intensity_source: str = Field(
        default="IEA Global Average", description="Carbon data source"
    )
    datacenter_pue: float = Field(default=1.2, description="Power Usage Effectiveness")
    water_per_kwh: float = Field(default=1.5, description="Water usage rate")


class AggregatedMetrics(BaseModel):
    """Aggregated impact metrics for the session."""

    total_interactions: int = Field(default=0, description="Total interaction count")
    total_tokens: int = Field(default=0, description="Total token count")
    total_cost_usd: float = Field(default=0.0, description="Total cost in USD")
    total_energy_kwh: float = Field(default=0.0, description="Total energy in kWh")
    total_carbon_kg_co2e: float = Field(default=0.0, description="Total carbon in kg CO2e")
    total_water_liters: float = Field(default=0.0, description="Total water in liters")


class DevelopmentSession(BaseModel):
    """
    A continuous period of development work.

    Aggregates AI usage data within a logical work period for reporting and analysis.

    Attributes:
        session_id: Unique identifier for this session
        start_time: When the session began (UTC)
        end_time: When the session ended (UTC, None if active)
        status: Session state (active, completed, abandoned)
        project_context: Project information
        configuration: Session-specific settings snapshot
        interactions: List of AI interactions in this session
        aggregated_metrics: Cumulative totals for the session
    """

    session_id: UUID = Field(default_factory=uuid4, description="Unique session identifier")
    start_time: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), description="Session start time"
    )
    end_time: datetime | None = Field(default=None, description="Session end time")
    status: Literal["active", "completed", "abandoned"] = Field(
        default="active", description="Session status"
    )
    project_name: str = Field(description="Project name")
    project_path: str = Field(description="Project path")
    project_context: ProjectContext | None = Field(
        default=None, description="Project context information"
    )
    configuration: SessionConfiguration = Field(
        default_factory=SessionConfiguration, description="Session configuration"
    )
    interactions: list[AIInteraction] = Field(
        default_factory=list, description="AI interactions in session"
    )
    aggregated_metrics: AggregatedMetrics = Field(
        default_factory=AggregatedMetrics, description="Aggregated metrics"
    )
    phases: list[Any] = Field(
        default_factory=list, description="Development phases in session"
    )

    def __init__(self, **data: Any) -> None:
        """Initialize session with project context."""
        if "project_context" not in data and "project_name" in data:
            data["project_context"] = ProjectContext(
                project_name=data["project_name"],
                project_path=data.get("project_path", "/unknown"),
                git_repository=data.get("git_repository"),
                git_branch=data.get("git_branch"),
            )
        super().__init__(**data)

    @field_validator("end_time")
    @classmethod
    def validate_end_time_after_start(cls, v: datetime | None, info: Any) -> datetime | None:
        """Ensure end_time is after start_time when present."""
        if v is not None and "start_time" in info.data:
            start_time = info.data["start_time"]
            if v <= start_time:
                raise ValueError("end_time must be after start_time")
        return v

    def add_interaction(self, interaction: AIInteraction) -> None:
        """
        Add an interaction to the session and update aggregated metrics.

        Args:
            interaction: The AI interaction to add
        """
        self.interactions.append(interaction)
        self.aggregated_metrics.total_interactions += 1
        self.aggregated_metrics.total_tokens += interaction.total_tokens

    def complete_session(self) -> None:
        """Mark session as completed with current timestamp."""
        self.end_time = datetime.now(timezone.utc)
        self.status = "completed"

    def abandon_session(self) -> None:
        """Mark session as abandoned."""
        self.end_time = datetime.now(timezone.utc)
        self.status = "abandoned"

    def update_aggregated_metrics(
        self,
        cost: float = 0.0,
        energy: float = 0.0,
        carbon: float = 0.0,
        water: float = 0.0,
    ) -> None:
        """
        Update aggregated metrics with new impact values.

        Args:
            cost: Cost to add in USD
            energy: Energy to add in kWh
            carbon: Carbon to add in kg CO2e
            water: Water to add in liters
        """
        self.aggregated_metrics.total_cost_usd += cost
        self.aggregated_metrics.total_energy_kwh += energy
        self.aggregated_metrics.total_carbon_kg_co2e += carbon
        self.aggregated_metrics.total_water_liters += water

    def to_dict(self) -> dict:
        """Convert session to dictionary."""
        return self.model_dump()

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "session_id": "12345678-1234-5678-1234-567812345678",
                "start_time": "2026-05-20T09:00:00Z",
                "end_time": None,
                "status": "active",
                "project_name": "my-project",
                "project_path": "/path/to/project",
                "aggregated_metrics": {
                    "total_interactions": 0,
                    "total_tokens": 0,
                    "total_cost_usd": 0.0,
                    "total_energy_kwh": 0.0,
                    "total_carbon_kg_co2e": 0.0,
                    "total_water_liters": 0.0,
                },
            }
        }
