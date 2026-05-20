"""
ImpactCalculation data class for calculated environmental and financial impact.

Stores the result of processing an AI interaction through a model profile.
"""

from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator


class FinancialImpact(BaseModel):
    """Financial impact breakdown."""

    cost_usd: float = Field(ge=0, description="Total cost in USD")
    cost_input_usd: float = Field(ge=0, description="Cost of prompt tokens in USD")
    cost_output_usd: float = Field(ge=0, description="Cost of completion tokens in USD")


class EnergyImpact(BaseModel):
    """Energy consumption breakdown."""

    kwh_total: float = Field(ge=0, description="Total energy in kWh (IT + overhead)")
    kwh_it_equipment: float = Field(ge=0, description="Energy for computation only in kWh")
    kwh_overhead: float = Field(ge=0, description="Cooling/lighting/etc in kWh")
    pue_used: float = Field(ge=1.0, description="PUE value applied")


class CarbonImpact(BaseModel):
    """Carbon emission details."""

    kg_co2e: float = Field(ge=0, description="Total carbon emissions in kg CO2e")
    carbon_intensity_g_per_kwh: float = Field(ge=0, description="Grid carbon intensity used")
    carbon_intensity_source: str = Field(description="Data source for carbon intensity")
    region: str = Field(description="Geographic region for carbon intensity")


class WaterImpact(BaseModel):
    """Water consumption details."""

    liters_total: float = Field(ge=0, description="Total water consumption in liters")
    liters_cooling: float = Field(ge=0, description="Direct datacenter cooling")
    liters_power_generation: float = Field(ge=0, description="Indirect from power generation")
    water_per_kwh_used: float = Field(ge=0, description="Water rate applied")


class ConfidenceMetrics(BaseModel):
    """Confidence levels for impact estimates."""

    overall_confidence: Literal["high", "medium", "low"] = Field(
        description="Overall confidence level"
    )
    cost_confidence: Literal["high", "medium", "low"] = Field(default="high")
    energy_confidence: Literal["high", "medium", "low"] = Field(default="medium")
    carbon_confidence: Literal["high", "medium", "low"] = Field(default="medium")
    water_confidence: Literal["high", "medium", "low"] = Field(default="low")


class ImpactCalculation(BaseModel):
    """
    Result of processing an AI interaction through a model profile.

    Stores calculated environmental and financial impact with confidence levels.

    Attributes:
        calculation_id: Unique identifier for this calculation
        interaction_id: ID of the interaction this calculates impact for
        timestamp: When the calculation was performed (UTC)
        cost_usd: Total financial cost
        cost_input_usd: Cost of prompt tokens
        cost_output_usd: Cost of completion tokens
        kwh_total: Total energy consumption
        kwh_it_equipment: Energy for IT equipment only
        pue_used: PUE value applied
        kg_co2e: Carbon emissions
        carbon_intensity_g_per_kwh: Carbon intensity used
        liters_total: Water consumption
        water_per_kwh_used: Water rate applied
    """

    calculation_id: UUID = Field(default_factory=uuid4, description="Unique identifier")
    interaction_id: UUID = Field(description="Parent interaction ID")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), description="Calculation timestamp"
    )

    # Financial impact
    cost_usd: float = Field(ge=0, description="Total cost in USD")
    cost_input_usd: float = Field(ge=0, description="Cost of prompt tokens")
    cost_output_usd: float = Field(ge=0, description="Cost of completion tokens")

    # Energy impact
    kwh_total: float = Field(ge=0, description="Total energy in kWh")
    kwh_it_equipment: float = Field(ge=0, description="IT equipment energy in kWh")
    pue_used: float = Field(ge=1.0, description="PUE applied")

    # Carbon impact
    kg_co2e: float = Field(ge=0, description="Carbon emissions in kg CO2e")
    carbon_intensity_g_per_kwh: float = Field(ge=0, description="Carbon intensity")

    # Water impact
    liters_total: float = Field(ge=0, description="Water consumption in liters")
    water_per_kwh_used: float = Field(ge=0, description="Water rate")

    @field_validator("pue_used")
    @classmethod
    def validate_pue(cls, v: float) -> float:
        """Ensure PUE is >= 1.0."""
        if v < 1.0:
            raise ValueError(f"PUE must be >= 1.0, got {v}")
        return v

    @field_validator("cost_usd", "cost_input_usd", "cost_output_usd")
    @classmethod
    def validate_non_negative_cost(cls, v: float) -> float:
        """Ensure costs are non-negative."""
        if v < 0:
            raise ValueError(f"Cost must be non-negative, got {v}")
        return v

    @field_validator("kwh_total", "kwh_it_equipment", "kg_co2e", "liters_total")
    @classmethod
    def validate_non_negative_impact(cls, v: float) -> float:
        """Ensure impact values are non-negative."""
        if v < 0:
            raise ValueError(f"Impact value must be non-negative, got {v}")
        return v

    def get_financial_impact(self) -> FinancialImpact:
        """Get financial impact breakdown."""
        return FinancialImpact(
            cost_usd=self.cost_usd,
            cost_input_usd=self.cost_input_usd,
            cost_output_usd=self.cost_output_usd,
        )

    def get_energy_impact(self) -> EnergyImpact:
        """Get energy impact breakdown."""
        kwh_overhead = self.kwh_total - self.kwh_it_equipment
        return EnergyImpact(
            kwh_total=self.kwh_total,
            kwh_it_equipment=self.kwh_it_equipment,
            kwh_overhead=kwh_overhead,
            pue_used=self.pue_used,
        )

    def to_dict(self) -> dict:
        """Convert calculation to dictionary."""
        return self.model_dump()

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "interaction_id": "12345678-1234-5678-1234-567812345678",
                "timestamp": "2026-05-20T10:30:00Z",
                "cost_usd": 0.005,
                "cost_input_usd": 0.001,
                "cost_output_usd": 0.004,
                "kwh_total": 0.002,
                "kwh_it_equipment": 0.00167,
                "pue_used": 1.2,
                "kg_co2e": 0.0007,
                "carbon_intensity_g_per_kwh": 350.0,
                "liters_total": 0.0036,
                "water_per_kwh_used": 1.8,
            }
        }
