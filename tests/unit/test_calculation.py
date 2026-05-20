"""
Unit tests for impact calculation.

Tests verify accuracy of financial, energy, carbon, and water calculations.
"""

import pytest

from src.core.models.config import Configuration
from src.core.models.interaction import AIInteraction
from src.core.models.profile import (
    CarbonProfile,
    EnergyProfile,
    ModelProfile,
    PricingProfile,
    WaterProfile,
)


class TestFinancialCalculation:
    """Unit tests for financial cost calculation."""

    def test_financial_cost_calculation_accuracy(self) -> None:
        """Test financial cost calculated correctly from token counts (T036)."""
        from src.core.calculation.calculator import ImpactCalculator

        # Create test profile
        profile = ModelProfile(
            modelId="test-model",
            provider="test",
            displayName="Test Model",
            pricing=PricingProfile(
                promptTokenCost=0.000003,  # $0.003 per 1K tokens
                completionTokenCost=0.000006,  # $0.006 per 1K tokens
                currency="USD",
            ),
            energy=EnergyProfile(
                energyPerPromptToken=0.0001,
                energyPerCompletionToken=0.0002,
                pue=1.2,
            ),
            carbon=CarbonProfile(
                defaultIntensity=475.0,
            ),
            water=WaterProfile(waterPerKWh=1.5),
            confidence=0.8,
            source="test",
        )

        calculator = ImpactCalculator(config=Configuration())

        # 1000 prompt tokens + 500 completion tokens
        interaction = AIInteraction(
            session_id="00000000-0000-0000-0000-000000000001",
            model="test-model",
            vendor="test",
            type="completion",
            prompt_tokens=1000,
            completion_tokens=500,
            file_path="/test/file.py",
            project_name="test-project",
        )

        impact = calculator.calculate(interaction, profile)

        # Expected cost = (1000 * 0.000003) + (500 * 0.000006) = 0.003 + 0.003 = $0.006
        assert abs(impact.cost_usd - 0.006) < 0.000001


class TestEnergyCalculation:
    """Unit tests for energy consumption calculation."""

    def test_energy_calculation_with_pue(self) -> None:
        """Test energy calculation includes PUE multiplier (T037)."""
        from src.core.calculation.calculator import ImpactCalculator

        profile = ModelProfile(
            modelId="test-model",
            provider="test",
            displayName="Test Model",
            pricing=PricingProfile(
                promptTokenCost=0.000003,
                completionTokenCost=0.000006,
                currency="USD",
            ),
            energy=EnergyProfile(
                energyPerPromptToken=0.0001,  # 0.1 kWh per 1K tokens
                energyPerCompletionToken=0.0002,  # 0.2 kWh per 1K tokens
                pue=1.5,  # 50% overhead
            ),
            carbon=CarbonProfile(
                defaultIntensity=475.0,
            ),
            water=WaterProfile(waterPerKWh=1.5),
            confidence=0.8,
            source="test",
        )

        calculator = ImpactCalculator(config=Configuration())

        interaction = AIInteraction(
            session_id="00000000-0000-0000-0000-000000000001",
            model="test-model",
            vendor="test",
            type="completion",
            prompt_tokens=1000,
            completion_tokens=500,
            file_path="/test/file.py",
            project_name="test-project",
        )

        impact = calculator.calculate(interaction, profile)

        # Expected energy = ((1000 * 0.0001) + (500 * 0.0002)) * 1.5
        # = (0.1 + 0.1) * 1.5 = 0.2 * 1.5 = 0.3 kWh
        assert abs(impact.kwh_total - 0.3) < 0.000001


class TestCarbonCalculation:
    """Unit tests for carbon emission calculation."""

    def test_carbon_calculation_with_grid_intensity(self) -> None:
        """Test carbon calculation uses regional grid intensity (T038)."""
        from src.core.calculation.calculator import ImpactCalculator

        profile = ModelProfile(
            modelId="test-model",
            provider="test",
            displayName="Test Model",
            pricing=PricingProfile(
                promptTokenCost=0.000003,
                completionTokenCost=0.000006,
                currency="USD",
            ),
            energy=EnergyProfile(
                energyPerPromptToken=0.0001,
                energyPerCompletionToken=0.0002,
                pue=1.0,  # No PUE for simpler calculation
            ),
            carbon=CarbonProfile(
                defaultIntensity=600.0,  # High carbon intensity
            ),
            water=WaterProfile(waterPerKWh=1.5),
            confidence=0.8,
            source="test",
        )

        calculator = ImpactCalculator(config=Configuration())

        interaction = AIInteraction(
            session_id="00000000-0000-0000-0000-000000000001",
            model="test-model",
            vendor="test",
            type="completion",
            prompt_tokens=1000,
            completion_tokens=500,
            file_path="/test/file.py",
            project_name="test-project",
        )

        impact = calculator.calculate(interaction, profile)

        # Expected energy = (1000 * 0.0001) + (500 * 0.0002) = 0.2 kWh
        # Expected carbon = 0.2 kWh * 600 g/kWh = 120 gCO2e = 0.12 kgCO2e
        assert abs(impact.kg_co2e - 0.12) < 0.000001


class TestWaterCalculation:
    """Unit tests for water consumption calculation."""

    def test_water_calculation_from_energy(self) -> None:
        """Test water calculated from energy consumption (T039)."""
        from src.core.calculation.calculator import ImpactCalculator

        profile = ModelProfile(
            modelId="test-model",
            provider="test",
            displayName="Test Model",
            pricing=PricingProfile(
                promptTokenCost=0.000003,
                completionTokenCost=0.000006,
                currency="USD",
            ),
            energy=EnergyProfile(
                energyPerPromptToken=0.0001,
                energyPerCompletionToken=0.0002,
                pue=1.0,
            ),
            carbon=CarbonProfile(
                defaultIntensity=475.0,
            ),
            water=WaterProfile(
                waterPerKWh=2.5,  # 2.5 liters per kWh
            ),
            confidence=0.8,
            source="test",
        )

        calculator = ImpactCalculator(config=Configuration())

        interaction = AIInteraction(
            session_id="00000000-0000-0000-0000-000000000001",
            model="test-model",
            vendor="test",
            type="completion",
            prompt_tokens=1000,
            completion_tokens=500,
            file_path="/test/file.py",
            project_name="test-project",
        )

        impact = calculator.calculate(interaction, profile)

        # Expected energy = 0.2 kWh
        # Expected water = 0.2 kWh * 2.5 L/kWh = 0.5 liters
        assert abs(impact.liters_total - 0.5) < 0.000001


class TestMetricAggregation:
    """Unit tests for metric aggregation accuracy."""

    def test_metric_aggregation_accuracy(self) -> None:
        """Test aggregated metrics sum correctly to session total (T042)."""
        from src.core.calculation.calculator import ImpactCalculator
        from src.core.models.session import DevelopmentSession

        profile = ModelProfile(
            modelId="test-model",
            provider="test",
            displayName="Test Model",
            pricing=PricingProfile(
                promptTokenCost=0.000003,
                completionTokenCost=0.000006,
                currency="USD",
            ),
            energy=EnergyProfile(
                energyPerPromptToken=0.0001,
                energyPerCompletionToken=0.0002,
                pue=1.0,
            ),
            carbon=CarbonProfile(
                defaultIntensity=500.0,
            ),
            water=WaterProfile(waterPerKWh=2.0),
            confidence=0.8,
            source="test",
        )

        calculator = ImpactCalculator(config=Configuration())
        session = DevelopmentSession(
            project_name="test-project", project_path="/test/path"
        )

        # Add 3 interactions
        for i in range(3):
            interaction = AIInteraction(
                session_id=session.session_id,
                model="test-model",
                vendor="test",
                type="completion",
                prompt_tokens=100,
                completion_tokens=50,
                file_path=f"/test/file{i}.py",
                project_name="test-project",
            )

            impact = calculator.calculate(interaction, profile)
            session.add_interaction(interaction)
            
            # Update aggregated metrics with impact
            session.update_aggregated_metrics(
                cost=impact.cost_usd,
                energy=impact.kwh_total,
                carbon=impact.kg_co2e,
                water=impact.liters_total,
            )

        # Verify aggregated metrics match sum
        # Each interaction: 100 prompt + 50 completion = 150 tokens
        # Total: 3 * 150 = 450 tokens
        assert session.aggregated_metrics.total_tokens == 450

        # Each interaction cost: (100 * 0.000003) + (50 * 0.000006) = 0.0006
        # Total: 3 * 0.0006 = 0.0018
        expected_total_cost = 0.0018
        assert (
            abs(session.aggregated_metrics.total_cost_usd - expected_total_cost)
            < 0.000001
        )
