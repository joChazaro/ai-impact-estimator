"""
Configuration data class for user and session preferences.

Manages user configuration including carbon intensity, thresholds,
report formatting, and privacy settings.
"""

from typing import Any, Literal

from pydantic import BaseModel, Field


class CarbonIntensityConfig(BaseModel):
    """Carbon intensity configuration."""

    region: str = Field(default="GLOBAL", description="Grid region code")
    gCO2ePerKWh: float = Field(default=475.0, ge=0, description="Carbon intensity in gCO2e/kWh")
    source: str | None = Field(default=None, description="Data source for carbon intensity")


class ThresholdsConfig(BaseModel):
    """Warning threshold configuration."""

    costWarning: float = Field(default=10.0, ge=0, description="Cost warning threshold in USD")
    energyWarning: float = Field(default=5.0, ge=0, description="Energy warning threshold in kWh")
    carbonWarning: float = Field(
        default=2.5, ge=0, description="Carbon warning threshold in kg CO2e"
    )
    waterWarning: float | None = Field(
        default=50.0, ge=0, description="Water warning threshold in liters"
    )


class PhaseDetectionConfig(BaseModel):
    """Phase detection configuration."""

    enabled: bool = Field(default=True, description="Whether phase detection is enabled")
    confidence: Literal["low", "medium", "high"] = Field(
        default="medium", description="Minimum confidence level for phase detection"
    )


class NotificationsConfig(BaseModel):
    """Notification preferences."""

    thresholdWarnings: bool = Field(
        default=True, description="Show warnings when thresholds exceeded"
    )
    sessionSummary: bool = Field(default=True, description="Show summary on session end")


class PrivacyConfig(BaseModel):
    """Privacy settings."""

    saveInteractionContent: bool = Field(
        default=False, description="Whether to save interaction content (prompts/responses)"
    )
    anonymizeFilePaths: bool = Field(
        default=False, description="Whether to anonymize file paths in reports"
    )


class Configuration(BaseModel):
    """
    User and session configuration.

    Contains all user preferences for impact calculation, reporting,
    notifications, and privacy settings.

    Attributes:
        version: Configuration schema version
        carbonIntensity: Carbon intensity settings
        thresholds: Warning thresholds
        reportFormat: Report format preference
        autoReportOnExit: Whether to generate report on IDE exit
        phaseDetection: Phase detection settings
        notifications: Notification preferences
        privacy: Privacy settings
    """

    version: str = Field(default="0.1.0", description="Configuration schema version")
    carbonIntensity: CarbonIntensityConfig = Field(
        default_factory=CarbonIntensityConfig, description="Carbon intensity configuration"
    )
    thresholds: ThresholdsConfig = Field(
        default_factory=ThresholdsConfig, description="Warning thresholds"
    )
    reportFormat: Literal["summary", "detailed"] = Field(
        default="detailed", description="Report format preference"
    )
    autoReportOnExit: bool = Field(
        default=True, description="Auto-generate report on session end"
    )
    phaseDetection: PhaseDetectionConfig = Field(
        default_factory=PhaseDetectionConfig, description="Phase detection settings"
    )
    notifications: NotificationsConfig = Field(
        default_factory=NotificationsConfig, description="Notification preferences"
    )
    privacy: PrivacyConfig = Field(
        default_factory=PrivacyConfig, description="Privacy settings"
    )
    
    # Report generation settings
    auto_generate_report: bool = Field(
        default=True, description="Auto-generate report on session end"
    )
    reports_path: str | None = Field(
        default=None, description="Custom path for saving reports"
    )

    # Carbon calculation settings (from SessionConfiguration)
    carbon_intensity_g_per_kwh: float = Field(
        default=475.0, description="Carbon intensity in g CO2e/kWh"
    )
    carbon_intensity_source: str = Field(
        default="IEA Global Average", description="Source of carbon intensity data"
    )
    datacenter_pue: float = Field(
        default=1.2, description="Power Usage Effectiveness"
    )
    water_per_kwh: float = Field(
        default=1.5, description="Water consumption in liters per kWh"
    )

    def to_dict(self) -> dict[str, Any]:
        """Convert configuration to dictionary."""
        return self.model_dump()

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Configuration":
        """Create configuration from dictionary."""
        return cls(**data)

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "version": "0.1.0",
                "carbonIntensity": {
                    "region": "US-CA",
                    "gCO2ePerKWh": 250.0,
                    "source": "EIA 2023",
                },
                "thresholds": {
                    "costWarning": 10.0,
                    "energyWarning": 5.0,
                    "carbonWarning": 2.5,
                },
                "reportFormat": "detailed",
                "autoReportOnExit": True,
            }
        }
