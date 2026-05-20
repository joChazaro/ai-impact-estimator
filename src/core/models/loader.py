"""
ModelProfile loader for reading model profiles from JSON.

Provides functionality to load and cache model resource profiles
from the bundled model-profiles.json file.
"""

import json
from pathlib import Path
from typing import Any

from .profile import ModelProfile


class ModelProfileLoader:
    """
    Loader for AI model resource profiles.

    Reads model profiles from JSON file and provides caching for performance.
    """

    def __init__(self, profiles_path: Path | None = None) -> None:
        """
        Initialize ModelProfileLoader.

        Args:
            profiles_path: Path to model-profiles.json (defaults to bundled file)
        """
        if profiles_path is None:
            # Default to bundled profiles (src/data/model-profiles.json)
            # Go up from models/ to core/, then to src/, then to data/
            self.profiles_path = (
                Path(__file__).parent.parent.parent / "data" / "model-profiles.json"
            )
        else:
            self.profiles_path = profiles_path

        self._profiles_cache: dict[str, ModelProfile] = {}
        self._loaded = False

    def load_profiles(self) -> dict[str, ModelProfile]:
        """
        Load all model profiles from JSON file.

        Returns:
            Dictionary mapping model_id to ModelProfile

        Raises:
            FileNotFoundError: If profiles file doesn't exist
            json.JSONDecodeError: If profiles file is invalid JSON
            ValueError: If profile data is invalid
        """
        if self._loaded and self._profiles_cache:
            return self._profiles_cache

        if not self.profiles_path.exists():
            raise FileNotFoundError(
                f"Model profiles file not found: {self.profiles_path}\n"
                f"→ Why: The bundled model-profiles.json is missing\n"
                f"→ How to fix: Ensure the package is properly installed"
            )

        with open(self.profiles_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if "models" not in data:
            raise ValueError(
                "Invalid model profiles format: missing 'models' key\n"
                f"→ Why: The JSON structure doesn't match expected format\n"
                f"→ How to fix: Ensure model-profiles.json has 'models' array"
            )

        self._profiles_cache = {}
        for model_data in data["models"]:
            try:
                profile = ModelProfile(**model_data)
                self._profiles_cache[profile.model_id] = profile
            except Exception as e:
                # Log warning but continue loading other profiles
                print(
                    f"Warning: Failed to load profile for {model_data.get('modelId', 'unknown')}: {e}"
                )

        self._loaded = True
        return self._profiles_cache

    def get_profile(self, model_id: str) -> ModelProfile:
        """
        Get model profile by ID.

        Args:
            model_id: Model identifier to look up

        Returns:
            ModelProfile for the requested model

        Raises:
            KeyError: If model profile not found
        """
        if not self._loaded:
            self.load_profiles()

        if model_id not in self._profiles_cache:
            raise KeyError(
                f"Model profile not found: {model_id}\n"
                f"→ Why: No profile exists for this model\n"
                f"→ How to fix: Use a known model or use get_profile_or_unknown() for fallback"
            )

        return self._profiles_cache[model_id]

    def get_profile_or_unknown(self, model_id: str) -> ModelProfile:
        """
        Get model profile by ID, returning 'unknown' profile as fallback.

        Args:
            model_id: Model identifier to look up

        Returns:
            ModelProfile for the requested model or 'unknown' fallback
        """
        try:
            return self.get_profile(model_id)
        except KeyError:
            return self.get_profile("unknown")

    def list_models(self) -> list[str]:
        """
        Get list of all available model IDs.

        Returns:
            List of model identifiers
        """
        if not self._loaded:
            self.load_profiles()
        return list(self._profiles_cache.keys())

    def reload(self) -> None:
        """Force reload of profiles from disk."""
        self._loaded = False
        # Don't clear cache here - let load_profiles create new dict
        # This ensures old references don't get modified
        self.load_profiles()


# Global instance for convenient access
_default_loader: ModelProfileLoader | None = None


def get_default_loader() -> ModelProfileLoader:
    """Get the default global ModelProfileLoader instance."""
    global _default_loader
    if _default_loader is None:
        _default_loader = ModelProfileLoader()
    return _default_loader


def load_model_profiles() -> dict[str, ModelProfile]:
    """Load all model profiles using default loader."""
    return get_default_loader().load_profiles()


def get_model_profile(model_id: str) -> ModelProfile:
    """Get model profile by ID using default loader."""
    return get_default_loader().get_profile(model_id)


def get_model_profile_or_unknown(model_id: str) -> ModelProfile:
    """Get model profile by ID or 'unknown' fallback using default loader."""
    return get_default_loader().get_profile_or_unknown(model_id)
