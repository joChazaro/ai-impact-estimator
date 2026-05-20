"""
Impact calculator for AI interactions.

Calculates financial, energy, carbon, and water impacts from AI usage.
"""

from ..models.config import Configuration
from ..models.impact import (
    CarbonImpact,
    ConfidenceMetrics,
    EnergyImpact,
    FinancialImpact,
    ImpactCalculation,
    WaterImpact,
)
from ..models.interaction import AIInteraction
from ..models.profile import ModelProfile


class ImpactCalculator:
    """
    Calculates environmental and financial impact of AI interactions.

    Uses model profiles to compute accurate impact metrics for each interaction.
    """

    def __init__(self, config: Configuration) -> None:
        """
        Initialize ImpactCalculator.

        Args:
            config: Configuration instance
        """
        self.config = config

    def calculate(
        self, interaction: AIInteraction, profile: ModelProfile
    ) -> ImpactCalculation:
        """
        Calculate complete impact for an AI interaction.

        Args:
            interaction: AIInteraction to calculate impact for
            profile: ModelProfile with resource characteristics

        Returns:
            ImpactCalculation with all impact dimensions
        """
        # Calculate financial impact
        financial = self._calculate_financial(interaction, profile)

        # Calculate energy impact
        energy = self._calculate_energy(interaction, profile)

        # Calculate carbon impact
        carbon = self._calculate_carbon(interaction, profile, energy)

        # Calculate water impact
        water = self._calculate_water(interaction, profile, energy)

        return ImpactCalculation(
            interaction_id=interaction.interaction_id,
            timestamp=interaction.timestamp,
            cost_usd=financial.cost_usd,
            cost_input_usd=financial.cost_input_usd,
            cost_output_usd=financial.cost_output_usd,
            kwh_total=energy.kwh_total,
            kwh_it_equipment=energy.kwh_it_equipment,
            pue_used=energy.pue_used,
            kg_co2e=carbon.kg_co2e,
            carbon_intensity_g_per_kwh=carbon.carbon_intensity_g_per_kwh,
            liters_total=water.liters_total,
            water_per_kwh_used=water.water_per_kwh_used,
        )

    def _calculate_financial(
        self, interaction: AIInteraction, profile: ModelProfile
    ) -> FinancialImpact:
        """Calculate financial cost."""
        prompt_cost = interaction.prompt_tokens * profile.pricing.promptTokenCost
        completion_cost = (
            interaction.completion_tokens * profile.pricing.completionTokenCost
        )
        total_cost = prompt_cost + completion_cost

        return FinancialImpact(
            cost_input_usd=prompt_cost,
            cost_output_usd=completion_cost,
            cost_usd=total_cost,
        )

    def _calculate_energy(
        self, interaction: AIInteraction, profile: ModelProfile
    ) -> EnergyImpact:
        """Calculate energy consumption with PUE."""
        prompt_energy = interaction.prompt_tokens * profile.energy.energyPerPromptToken
        completion_energy = (
            interaction.completion_tokens * profile.energy.energyPerCompletionToken
        )
        compute_energy = prompt_energy + completion_energy

        # Apply datacenter PUE
        infrastructure_energy = compute_energy * (profile.energy.pue - 1.0)
        total_energy = compute_energy + infrastructure_energy

        return EnergyImpact(
            kwh_it_equipment=compute_energy,
            kwh_overhead=infrastructure_energy,
            kwh_total=total_energy,
            pue_used=profile.energy.pue,
        )

    def _calculate_carbon(
        self, interaction: AIInteraction, profile: ModelProfile, energy: EnergyImpact
    ) -> CarbonImpact:
        """Calculate carbon emissions from energy consumption."""
        # Carbon = Energy * Grid Intensity
        total_carbon_g = energy.kwh_total * profile.carbon.defaultIntensity
        total_carbon_kg = total_carbon_g / 1000.0  # Convert g to kg

        return CarbonImpact(
            kg_co2e=total_carbon_kg,
            carbon_intensity_g_per_kwh=profile.carbon.defaultIntensity,
            carbon_intensity_source="Default Profile",
            region=profile.carbon.datacenterRegion
            if profile.carbon.datacenterRegion
            else "Global",
        )

    def _calculate_water(
        self, interaction: AIInteraction, profile: ModelProfile, energy: EnergyImpact
    ) -> WaterImpact:
        """Calculate water consumption from energy consumption."""
        # Water = Energy * Water per kWh
        total_water_liters = energy.kwh_total * profile.water.waterPerKWh
        
        # Estimate 90% cooling, 10% power generation
        cooling_water = total_water_liters * 0.9
        power_gen_water = total_water_liters * 0.1

        return WaterImpact(
            liters_total=total_water_liters,
            liters_cooling=cooling_water,
            liters_power_generation=power_gen_water,
            water_per_kwh_used=profile.water.waterPerKWh,
        )
