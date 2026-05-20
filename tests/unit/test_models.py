"""
Unit tests for core data models.

Tests validate data class behavior, validation rules, and state transitions.
"""

from datetime import datetime, timezone
from typing import Any
from uuid import UUID

import pytest
from pydantic import ValidationError


class TestModelProfile:
    """Unit tests for ModelProfile data class."""

    def test_model_profile_creation_with_valid_data(self) -> None:
        """Test ModelProfile can be created with valid data."""
        from src.core.models.profile import ModelProfile

        profile_data = {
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

        profile = ModelProfile(**profile_data)
        assert profile.model_id == "gpt-4-turbo"
        assert profile.provider == "openai"
        assert profile.confidence == 0.85

    def test_model_profile_validation_negative_cost_fails(self) -> None:
        """Test ModelProfile rejects negative costs."""
        from src.core.models.profile import ModelProfile

        with pytest.raises(ValidationError):
            ModelProfile(
                model_id="test",
                provider="test",
                display_name="Test",
                pricing={"promptTokenCost": -0.1, "completionTokenCost": 0.1},
                energy={"pue": 1.2},
                carbon={"defaultIntensity": 350.0},
                water={"waterPerKWh": 1.8},
                confidence=0.5,
                source="Test",
            )

    def test_model_profile_validation_invalid_pue_fails(self) -> None:
        """Test ModelProfile rejects PUE < 1.0."""
        from src.core.models.profile import ModelProfile

        with pytest.raises(ValidationError):
            ModelProfile(
                model_id="test",
                provider="test",
                display_name="Test",
                pricing={"promptTokenCost": 0.1, "completionTokenCost": 0.1},
                energy={"pue": 0.8},  # Invalid: PUE must be >= 1.0
                carbon={"defaultIntensity": 350.0},
                water={"waterPerKWh": 1.8},
                confidence=0.5,
                source="Test",
            )

    def test_model_profile_validation_confidence_range(self) -> None:
        """Test ModelProfile confidence must be in [0.0, 1.0]."""
        from src.core.models.profile import ModelProfile

        with pytest.raises(ValidationError):
            ModelProfile(
                model_id="test",
                provider="test",
                display_name="Test",
                pricing={"promptTokenCost": 0.1, "completionTokenCost": 0.1},
                energy={"pue": 1.2},
                carbon={"defaultIntensity": 350.0},
                water={"waterPerKWh": 1.8},
                confidence=1.5,  # Invalid: > 1.0
                source="Test",
            )


class TestConfiguration:
    """Unit tests for Configuration data class."""

    def test_configuration_creation_with_defaults(self) -> None:
        """Test Configuration can be created with default values."""
        from src.core.models.config import Configuration

        config = Configuration()
        assert config.reportFormat in ["summary", "detailed"]
        assert config.autoReportOnExit is not None
        assert isinstance(config.thresholds.model_dump(), dict)

    def test_configuration_custom_thresholds(self) -> None:
        """Test Configuration accepts custom threshold values."""
        from src.core.models.config import Configuration

        thresholds_config = {
            "costWarning": 20.0,
            "energyWarning": 10.0,
            "carbonWarning": 5.0,
        }
        from src.core.models.config import ThresholdsConfig

        config = Configuration(thresholds=ThresholdsConfig(**thresholds_config))
        assert config.thresholds.costWarning == 20.0


class TestAIInteraction:
    """Unit tests for AIInteraction data class."""

    def test_ai_interaction_creation_with_valid_data(self) -> None:
        """Test AIInteraction can be created with valid data."""
        from src.core.models.interaction import AIInteraction

        interaction = AIInteraction(
            session_id=UUID("12345678-1234-5678-1234-567812345678"),
            timestamp=datetime.now(timezone.utc),
            type="completion",
            model="gpt-4-turbo",
            vendor="openai",
            prompt_tokens=100,
            completion_tokens=50,
            file_path="/path/to/file.py",
            project_name="test-project",
        )
        assert interaction.total_tokens == 150
        assert interaction.model == "gpt-4-turbo"

    def test_ai_interaction_total_tokens_calculated(self) -> None:
        """Test AIInteraction calculates total_tokens correctly."""
        from src.core.models.interaction import AIInteraction

        interaction = AIInteraction(
            session_id=UUID("12345678-1234-5678-1234-567812345678"),
            timestamp=datetime.now(timezone.utc),
            type="chat",
            model="gpt-3.5-turbo",
            vendor="openai",
            prompt_tokens=200,
            completion_tokens=100,
            file_path="/path/to/file.py",
            project_name="test-project",
        )
        assert interaction.total_tokens == 300

    def test_ai_interaction_validation_negative_tokens_fails(self) -> None:
        """Test AIInteraction rejects negative token counts."""
        from src.core.models.interaction import AIInteraction

        with pytest.raises(ValidationError):
            AIInteraction(
                session_id=UUID("12345678-1234-5678-1234-567812345678"),
                timestamp=datetime.now(timezone.utc),
                type="completion",
                model="gpt-4",
                vendor="openai",
                prompt_tokens=-10,  # Invalid
                completion_tokens=50,
                file_path="/path/to/file.py",
                project_name="test-project",
            )

    def test_ai_interaction_phase_confidence_validation(self) -> None:
        """Test AIInteraction phase_confidence must be in [0.0, 1.0]."""
        from src.core.models.interaction import AIInteraction

        with pytest.raises(ValidationError):
            AIInteraction(
                session_id=UUID("12345678-1234-5678-1234-567812345678"),
                timestamp=datetime.now(timezone.utc),
                type="completion",
                model="gpt-4",
                vendor="openai",
                prompt_tokens=100,
                completion_tokens=50,
                file_path="/path/to/file.py",
                project_name="test-project",
                phase_confidence=1.5,  # Invalid: > 1.0
            )


class TestDevelopmentSession:
    """Unit tests for DevelopmentSession data class."""

    def test_development_session_creation(self) -> None:
        """Test DevelopmentSession can be created with valid data."""
        from src.core.models.session import DevelopmentSession

        session = DevelopmentSession(
            project_name="test-project",
            project_path="/path/to/project",
        )
        assert session.status == "active"
        assert session.end_time is None
        assert len(session.interactions) == 0

    def test_development_session_status_validation(self) -> None:
        """Test DevelopmentSession status must be valid enum value."""
        from src.core.models.session import DevelopmentSession

        session = DevelopmentSession(
            project_name="test-project",
            project_path="/path/to/project",
        )
        assert session.status in ["active", "completed", "abandoned"]

    def test_development_session_aggregated_metrics_initialization(self) -> None:
        """Test DevelopmentSession initializes aggregated metrics to zero."""
        from src.core.models.session import DevelopmentSession

        session = DevelopmentSession(
            project_name="test-project",
            project_path="/path/to/project",
        )
        assert session.aggregated_metrics.total_interactions == 0
        assert session.aggregated_metrics.total_tokens == 0
        assert session.aggregated_metrics.total_cost_usd == 0.0


class TestImpactCalculation:
    """Unit tests for ImpactCalculation data class."""

    def test_impact_calculation_creation_with_valid_data(self) -> None:
        """Test ImpactCalculation can be created with valid data."""
        from src.core.models.impact import ImpactCalculation

        calculation = ImpactCalculation(
            interaction_id=UUID("12345678-1234-5678-1234-567812345678"),
            timestamp=datetime.now(timezone.utc),
            cost_usd=0.005,
            cost_input_usd=0.001,
            cost_output_usd=0.004,
            kwh_total=0.002,
            kwh_it_equipment=0.00167,
            pue_used=1.2,
            kg_co2e=0.0007,
            carbon_intensity_g_per_kwh=350.0,
            liters_total=0.0036,
            water_per_kwh_used=1.8,
        )
        assert calculation.cost_usd == 0.005
        assert calculation.kg_co2e == 0.0007

    def test_impact_calculation_cost_validation(self) -> None:
        """Test ImpactCalculation validates cost_usd = cost_input + cost_output."""
        from src.core.models.impact import ImpactCalculation

        # This should work - costs add up correctly
        calc = ImpactCalculation(
            interaction_id=UUID("12345678-1234-5678-1234-567812345678"),
            timestamp=datetime.now(timezone.utc),
            cost_usd=0.005,
            cost_input_usd=0.001,
            cost_output_usd=0.004,
            kwh_total=0.002,
            kwh_it_equipment=0.00167,
            pue_used=1.2,
            kg_co2e=0.0007,
            carbon_intensity_g_per_kwh=350.0,
            liters_total=0.0036,
            water_per_kwh_used=1.8,
        )
        assert abs(calc.cost_usd - (calc.cost_input_usd + calc.cost_output_usd)) < 0.0001

    def test_impact_calculation_validation_negative_values_fail(self) -> None:
        """Test ImpactCalculation rejects negative values."""
        from src.core.models.impact import ImpactCalculation

        with pytest.raises(ValidationError):
            ImpactCalculation(
                interaction_id=UUID("12345678-1234-5678-1234-567812345678"),
                timestamp=datetime.now(timezone.utc),
                cost_usd=-0.005,  # Invalid: negative
                cost_input_usd=0.001,
                cost_output_usd=0.004,
                kwh_total=0.002,
                kwh_it_equipment=0.00167,
                pue_used=1.2,
                kg_co2e=0.0007,
                carbon_intensity_g_per_kwh=350.0,
                liters_total=0.0036,
                water_per_kwh_used=1.8,
            )
