"""
Contract tests for Configuration JSON schema validation.

Tests verify that config.json adheres to the defined schema contract.
Validates data integrity, required fields, and default values.
"""

import json
from pathlib import Path
from typing import Any

import pytest


class TestConfigurationContract:
    """Contract tests for configuration JSON schema."""

    @pytest.fixture
    def config_path(self) -> Path:
        """Path to default config.json file."""
        return Path(__file__).parent.parent.parent / ".ai-impact" / "config.json"

    @pytest.fixture
    def config_data(self, config_path: Path) -> dict[str, Any]:
        """Load configuration from JSON file."""
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def test_config_file_exists(self, config_path: Path) -> None:
        """Test that config.json file exists."""
        assert config_path.exists(), "config.json must exist in .ai-impact/ directory"
        assert config_path.is_file(), "config.json must be a file"

    def test_config_valid_json(self, config_path: Path) -> None:
        """Test that config.json is valid JSON."""
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                json.load(f)
        except json.JSONDecodeError as e:
            pytest.fail(f"config.json contains invalid JSON: {e}")

    def test_config_has_required_top_level_fields(self, config_data: dict[str, Any]) -> None:
        """Test that top-level required fields are present."""
        required_fields = [
            "version",
            "carbonIntensity",
            "thresholds",
            "reportFormat",
            "autoReportOnExit",
        ]
        for field in required_fields:
            assert field in config_data, f"config.json must contain '{field}' field"

    def test_carbon_intensity_structure_valid(self, config_data: dict[str, Any]) -> None:
        """Test that carbonIntensity structure is valid."""
        carbon = config_data["carbonIntensity"]
        required_fields = ["region", "gCO2ePerKWh"]
        for field in required_fields:
            assert (
                field in carbon
            ), f"carbonIntensity missing required field '{field}'"

        # Validate values
        assert isinstance(carbon["region"], str), "region must be a string"
        assert (
            isinstance(carbon["gCO2ePerKWh"], (int, float)) and carbon["gCO2ePerKWh"] >= 0
        ), "gCO2ePerKWh must be non-negative number"

    def test_thresholds_structure_valid(self, config_data: dict[str, Any]) -> None:
        """Test that thresholds structure is valid."""
        thresholds = config_data["thresholds"]
        required_fields = ["costWarning", "energyWarning", "carbonWarning"]
        for field in required_fields:
            assert (
                field in thresholds
            ), f"thresholds missing required field '{field}'"

        # Validate all threshold values are non-negative
        for key, value in thresholds.items():
            assert (
                isinstance(value, (int, float)) and value >= 0
            ), f"thresholds.{key} must be non-negative number"

    def test_report_format_valid(self, config_data: dict[str, Any]) -> None:
        """Test that reportFormat has valid value."""
        valid_formats = ["summary", "detailed"]
        assert (
            config_data["reportFormat"] in valid_formats
        ), f"reportFormat must be one of {valid_formats}"

    def test_auto_report_on_exit_is_boolean(self, config_data: dict[str, Any]) -> None:
        """Test that autoReportOnExit is a boolean."""
        assert isinstance(
            config_data["autoReportOnExit"], bool
        ), "autoReportOnExit must be a boolean"

    def test_phase_detection_optional_structure(self, config_data: dict[str, Any]) -> None:
        """Test that phaseDetection structure is valid if present."""
        if "phaseDetection" in config_data:
            phase_detection = config_data["phaseDetection"]
            assert isinstance(
                phase_detection.get("enabled"), bool
            ), "phaseDetection.enabled must be boolean"

    def test_notifications_optional_structure(self, config_data: dict[str, Any]) -> None:
        """Test that notifications structure is valid if present."""
        if "notifications" in config_data:
            notifications = config_data["notifications"]
            for key, value in notifications.items():
                assert isinstance(
                    value, bool
                ), f"notifications.{key} must be boolean"

    def test_privacy_optional_structure(self, config_data: dict[str, Any]) -> None:
        """Test that privacy structure is valid if present."""
        if "privacy" in config_data:
            privacy = config_data["privacy"]
            for key, value in privacy.items():
                assert isinstance(
                    value, bool
                ), f"privacy.{key} must be boolean"
