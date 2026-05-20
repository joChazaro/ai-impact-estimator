"""
ModelProfile data class for AI model resource characteristics.

Defines resource profiles (cost, energy, carbon, water) for AI models
to enable accurate impact calculations.
"""

from typing import Any

from pydantic import BaseModel, Field, field_validator


class PricingProfile(BaseModel):
    """Pricing information for a model."""

    promptTokenCost: float = Field(ge=0, description="Cost per prompt token in USD")
    completionTokenCost: float = Field(ge=0, description="Cost per completion token in USD")
    currency: str = Field(default="USD", description="Currency code")
    subscriptionModel: bool = Field(default=False, description="Whether this is subscription-based")
    monthlyCost: float | None = Field(default=None, description="Monthly cost if subscription")


class EnergyProfile(BaseModel):
    """Energy consumption characteristics for a model."""

    energyPerPromptToken: float = Field(ge=0, description="kWh per prompt token")
    energyPerCompletionToken: float = Field(ge=0, description="kWh per completion token")
    unit: str = Field(default="kWh", description="Energy unit")
    pue: float = Field(ge=1.0, description="Power Usage Effectiveness (must be >= 1.0)")
    includesClientSide: bool = Field(
        default=True, description="Whether energy includes client-side processing"
    )


class CarbonProfile(BaseModel):
    """Carbon emission characteristics for a model."""

    useRegionalIntensity: bool = Field(
        default=True, description="Whether to use regional carbon intensity"
    )
    datacenterRegion: str | None = Field(default=None, description="Datacenter region code")
    defaultIntensity: float = Field(ge=0, description="Default carbon intensity in gCO2e/kWh")
    unit: str = Field(default="gCO2e/kWh", description="Carbon intensity unit")


class WaterProfile(BaseModel):
    """Water consumption characteristics for a model."""

    waterPerKWh: float = Field(ge=0, description="Liters of water per kWh")
    unit: str = Field(default="liters", description="Water unit")
    datacenterType: str | None = Field(default=None, description="Type of datacenter")


class ModelProfile(BaseModel):
    """
    Resource profile for an AI model.

    Contains all necessary information to calculate financial cost,
    energy consumption, carbon emissions, and water usage for interactions
    with a specific AI model.

    Attributes:
        model_id: Canonical model identifier (e.g., "gpt-4-turbo")
        provider: Provider name (e.g., "openai", "anthropic")
        display_name: Human-readable model name
        pricing: Pricing information
        energy: Energy consumption characteristics
        carbon: Carbon emission characteristics
        water: Water consumption characteristics
        confidence: Confidence level in estimates (0.0-1.0)
        source: Source of profile data
    """

    model_id: str = Field(description="Canonical model identifier", alias="modelId")
    provider: str = Field(description="Provider name")
    display_name: str = Field(description="Human-readable model name", alias="displayName")
    pricing: PricingProfile = Field(description="Pricing information")
    energy: EnergyProfile = Field(description="Energy consumption characteristics")
    carbon: CarbonProfile = Field(description="Carbon emission characteristics")
    water: WaterProfile = Field(description="Water consumption characteristics")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence level (0.0-1.0)")
    source: str = Field(description="Source of profile data")

    @field_validator("confidence")
    @classmethod
    def validate_confidence_range(cls, v: float) -> float:
        """Ensure confidence is in valid range [0.0, 1.0]."""
        if not 0.0 <= v <= 1.0:
            raise ValueError(f"Confidence must be between 0.0 and 1.0, got {v}")
        return v

    def get_prompt_cost(self, tokens: int) -> float:
        """Calculate cost for prompt tokens."""
        return tokens * self.pricing.promptTokenCost

    def get_completion_cost(self, tokens: int) -> float:
        """Calculate cost for completion tokens."""
        return tokens * self.pricing.completionTokenCost

    def get_total_cost(self, prompt_tokens: int, completion_tokens: int) -> float:
        """Calculate total cost for an interaction."""
        return self.get_prompt_cost(prompt_tokens) + self.get_completion_cost(completion_tokens)

    def get_energy_kwh(self, prompt_tokens: int, completion_tokens: int) -> float:
        """Calculate energy consumption in kWh."""
        prompt_energy = prompt_tokens * self.energy.energyPerPromptToken
        completion_energy = completion_tokens * self.energy.energyPerCompletionToken
        return (prompt_energy + completion_energy) * self.energy.pue

    class Config:
        """Pydantic configuration."""

        populate_by_name = True  # Allow population by field name or alias

        json_schema_extra = {
            "example": {
                "model_id": "gpt-4-turbo",
                "provider": "openai",
                "display_name": "GPT-4 Turbo",
                "pricing": {
                    "promptTokenCost": 0.00001,
                    "completionTokenCost": 0.00003,
                    "currency": "USD",
                },
                "energy": {
                    "energyPerPromptToken": 0.000001,
                    "energyPerCompletionToken": 0.000002,
                    "unit": "kWh",
                    "pue": 1.2,
                },
                "carbon": {
                    "useRegionalIntensity": True,
                    "defaultIntensity": 350.0,
                },
                "water": {
                    "waterPerKWh": 1.8,
                },
                "confidence": 0.85,
                "source": "OpenAI API Documentation",
            }
        }
