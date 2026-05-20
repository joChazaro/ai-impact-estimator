"""
Session report data model.

Represents a generated session report with all computed metrics and sections.
"""

from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class SessionReport(BaseModel):
    """
    Session report data class.

    Contains all information needed to generate a markdown report.
    """

    # Session identification
    session_id: UUID = Field(description="Session UUID")
    project_name: str = Field(description="Project name")
    project_path: str = Field(description="Project path")
    git_branch: str | None = Field(default=None, description="Git branch name")

    # Session timing
    start_time: datetime = Field(description="Session start time (UTC)")
    end_time: datetime | None = Field(default=None, description="Session end time (UTC)")
    duration_seconds: int = Field(default=0, description="Session duration in seconds")
    status: str = Field(description="Session status (active/completed/abandoned)")

    # Impact metrics
    total_interactions: int = Field(default=0, description="Total AI interactions")
    total_tokens: int = Field(default=0, description="Total tokens used")
    total_cost_usd: float = Field(default=0.0, description="Total cost in USD")
    total_energy_kwh: float = Field(default=0.0, description="Total energy in kWh")
    total_carbon_kg_co2e: float = Field(default=0.0, description="Total carbon in kg CO2e")
    total_water_liters: float = Field(default=0.0, description="Total water in liters")

    # Configuration used
    carbon_intensity_g_per_kwh: float = Field(description="Carbon intensity used")
    carbon_intensity_source: str = Field(description="Carbon intensity source")
    datacenter_pue: float = Field(description="Datacenter PUE used")
    water_per_kwh: float = Field(description="Water rate used")

    # Metadata
    report_generated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="When report was generated"
    )
    tool_version: str = Field(default="1.0.0", description="Tool version")

    class Config:
        """Pydantic configuration."""
        arbitrary_types_allowed = True

    @classmethod
    def from_session(cls, session: Any) -> "SessionReport":
        """
        Create SessionReport from DevelopmentSession.

        Args:
            session: DevelopmentSession instance

        Returns:
            SessionReport instance
        """
        duration_seconds = 0
        if session.end_time:
            duration_seconds = int((session.end_time - session.start_time).total_seconds())

        return cls(
            session_id=session.session_id,
            project_name=session.project_name,
            project_path=session.project_path,
            git_branch=session.project_context.git_branch if session.project_context else None,
            start_time=session.start_time,
            end_time=session.end_time,
            duration_seconds=duration_seconds,
            status=session.status,
            total_interactions=session.aggregated_metrics.total_interactions,
            total_tokens=session.aggregated_metrics.total_tokens,
            total_cost_usd=session.aggregated_metrics.total_cost_usd,
            total_energy_kwh=session.aggregated_metrics.total_energy_kwh,
            total_carbon_kg_co2e=session.aggregated_metrics.total_carbon_kg_co2e,
            total_water_liters=session.aggregated_metrics.total_water_liters,
            carbon_intensity_g_per_kwh=session.configuration.carbon_intensity_g_per_kwh,
            carbon_intensity_source=session.configuration.carbon_intensity_source,
            datacenter_pue=session.configuration.datacenter_pue,
            water_per_kwh=session.configuration.water_per_kwh,
        )

    def to_markdown(self) -> str:
        """
        Generate markdown report.

        Returns:
            Markdown formatted report
        """
        from ..reporting.generator import ReportGenerator

        generator = ReportGenerator()
        return generator.generate_markdown(self)

    def get_filename(self) -> str:
        """
        Get report filename following convention.

        Returns:
            Filename in format session-YYYY-MM-DD-HHmmss.md
        """
        # Use report_generated_at to ensure consistent timing
        timestamp = self.report_generated_at.strftime("%Y-%m-%d-%H%M%S")
        return f"session-{timestamp}.md"
