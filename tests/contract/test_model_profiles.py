"""
Contract tests for ModelProfile JSON schema validation.

Tests verify that model-profiles.json adheres to the defined schema contract.
Validates data integrity, required fields, and constraint compliance.
"""

import json
from pathlib import Path
from typing import Any

import pytest


class TestModelProfileContract:
    """Contract tests for model profile JSON schema."""

    @pytest.fixture
    def model_profiles_path(self) -> Path:
        """Path to model-profiles.json file."""
        return Path(__file__).parent.parent.parent / "src" / "data" / "model-profiles.json"

    @pytest.fixture
    def model_profiles_data(self, model_profiles_path: Path) -> dict[str, Any]:
        """Load model profiles from JSON file."""
        with open(model_profiles_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def test_model_profiles_file_exists(self, model_profiles_path: Path) -> None:
        """Test that model-profiles.json file exists."""
        assert model_profiles_path.exists(), "model-profiles.json must exist"
        assert model_profiles_path.is_file(), "model-profiles.json must be a file"

    def test_model_profiles_valid_json(self, model_profiles_path: Path) -> None:
        """Test that model-profiles.json is valid JSON."""
        try:
            with open(model_profiles_path, "r", encoding="utf-8") as f:
                json.load(f)
        except json.JSONDecodeError as e:
            pytest.fail(f"model-profiles.json contains invalid JSON: {e}")

    def test_model_profiles_has_required_top_level_fields(
        self, model_profiles_data: dict[str, Any]
    ) -> None:
        """Test that top-level required fields are present."""
        required_fields = ["version", "lastUpdated", "models", "metadata"]
        for field in required_fields:
            assert (
                field in model_profiles_data
            ), f"model-profiles.json must contain '{field}' field"

    def test_model_profiles_models_is_list(self, model_profiles_data: dict[str, Any]) -> None:
        """Test that 'models' field is a list."""
        assert isinstance(
            model_profiles_data["models"], list
        ), "'models' field must be a list"
        assert len(model_profiles_data["models"]) > 0, "'models' list must not be empty"

    def test_each_model_has_required_fields(self, model_profiles_data: dict[str, Any]) -> None:
        """Test that each model profile has all required fields."""
        required_fields = [
            "modelId",
            "provider",
            "displayName",
            "pricing",
            "energy",
            "carbon",
            "water",
            "confidence",
            "source",
        ]

        for idx, model in enumerate(model_profiles_data["models"]):
            for field in required_fields:
                assert (
                    field in model
                ), f"Model at index {idx} ('{model.get('modelId', 'unknown')}') missing field '{field}'"

    def test_pricing_structure_valid(self, model_profiles_data: dict[str, Any]) -> None:
        """Test that pricing structure is valid for each model."""
        for model in model_profiles_data["models"]:
            pricing = model["pricing"]
            assert "currency" in pricing, f"Model '{model['modelId']}' pricing missing 'currency'"

            # Check non-negative costs
            if "promptTokenCost" in pricing:
                assert (
                    pricing["promptTokenCost"] >= 0
                ), f"Model '{model['modelId']}' has negative promptTokenCost"
            if "completionTokenCost" in pricing:
                assert (
                    pricing["completionTokenCost"] >= 0
                ), f"Model '{model['modelId']}' has negative completionTokenCost"

    def test_energy_structure_valid(self, model_profiles_data: dict[str, Any]) -> None:
        """Test that energy structure is valid for each model."""
        for model in model_profiles_data["models"]:
            energy = model["energy"]
            required_energy_fields = ["unit", "pue"]
            for field in required_energy_fields:
                assert (
                    field in energy
                ), f"Model '{model['modelId']}' energy missing '{field}'"

            # PUE must be >= 1.0
            assert (
                energy["pue"] >= 1.0
            ), f"Model '{model['modelId']}' has invalid PUE < 1.0: {energy['pue']}"

            # Energy values must be non-negative
            for key, value in energy.items():
                if key.startswith("energyPer") and isinstance(value, (int, float)):
                    assert (
                        value >= 0
                    ), f"Model '{model['modelId']}' has negative energy value for '{key}'"

    def test_carbon_structure_valid(self, model_profiles_data: dict[str, Any]) -> None:
        """Test that carbon structure is valid for each model."""
        for model in model_profiles_data["models"]:
            carbon = model["carbon"]
            required_carbon_fields = ["useRegionalIntensity", "defaultIntensity", "unit"]
            for field in required_carbon_fields:
                assert (
                    field in carbon
                ), f"Model '{model['modelId']}' carbon missing '{field}'"

            # Carbon intensity must be non-negative
            assert (
                carbon["defaultIntensity"] >= 0
            ), f"Model '{model['modelId']}' has negative carbon intensity"

    def test_water_structure_valid(self, model_profiles_data: dict[str, Any]) -> None:
        """Test that water structure is valid for each model."""
        for model in model_profiles_data["models"]:
            water = model["water"]
            required_water_fields = ["waterPerKWh", "unit"]
            for field in required_water_fields:
                assert (
                    field in water
                ), f"Model '{model['modelId']}' water missing '{field}'"

            # Water consumption must be non-negative
            assert (
                water["waterPerKWh"] >= 0
            ), f"Model '{model['modelId']}' has negative water consumption"

    def test_confidence_in_valid_range(self, model_profiles_data: dict[str, Any]) -> None:
        """Test that confidence values are in valid range [0.0, 1.0]."""
        for model in model_profiles_data["models"]:
            confidence = model["confidence"]
            assert (
                0.0 <= confidence <= 1.0
            ), f"Model '{model['modelId']}' confidence {confidence} not in range [0.0, 1.0]"

    def test_model_ids_unique(self, model_profiles_data: dict[str, Any]) -> None:
        """Test that all model IDs are unique."""
        model_ids = [model["modelId"] for model in model_profiles_data["models"]]
        duplicates = [mid for mid in model_ids if model_ids.count(mid) > 1]
        assert len(duplicates) == 0, f"Duplicate model IDs found: {set(duplicates)}"

    def test_unknown_model_exists(self, model_profiles_data: dict[str, Any]) -> None:
        """Test that an 'unknown' model profile exists for fallback."""
        model_ids = [model["modelId"] for model in model_profiles_data["models"]]
        assert (
            "unknown" in model_ids
        ), "model-profiles.json must contain an 'unknown' fallback profile"

    def test_metadata_has_total_count(self, model_profiles_data: dict[str, Any]) -> None:
        """Test that metadata contains totalModels and matches actual count."""
        metadata = model_profiles_data["metadata"]
        assert (
            "totalModels" in metadata
        ), "metadata must contain 'totalModels' field"

        actual_count = len(model_profiles_data["models"])
        assert (
            metadata["totalModels"] == actual_count
        ), f"metadata totalModels ({metadata['totalModels']}) doesn't match actual count ({actual_count})"
