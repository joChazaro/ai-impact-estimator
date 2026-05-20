"""
Unit tests for ModelProfile loader.

Tests validate profile loading, caching, and error handling.
"""

import json
from pathlib import Path

import pytest


class TestModelProfileLoader:
    """Unit tests for ModelProfileLoader."""

    def test_loader_loads_bundled_profiles(self) -> None:
        """Test loader can load bundled model-profiles.json."""
        from src.core.models.loader import ModelProfileLoader

        loader = ModelProfileLoader()
        profiles = loader.load_profiles()

        assert len(profiles) > 0, "Should load at least one profile"
        assert "unknown" in profiles, "Should include 'unknown' fallback profile"

    def test_loader_caches_profiles(self) -> None:
        """Test loader caches profiles after first load."""
        from src.core.models.loader import ModelProfileLoader

        loader = ModelProfileLoader()
        profiles1 = loader.load_profiles()
        profiles2 = loader.load_profiles()

        assert profiles1 is profiles2, "Should return same cached instance"

    def test_get_profile_by_id(self) -> None:
        """Test getting specific profile by model ID."""
        from src.core.models.loader import ModelProfileLoader

        loader = ModelProfileLoader()
        loader.load_profiles()

        profile = loader.get_profile("gpt-4-turbo")
        assert profile.model_id == "gpt-4-turbo"
        assert profile.provider == "openai"

    def test_get_profile_unknown_fallback(self) -> None:
        """Test getting unknown profile as fallback."""
        from src.core.models.loader import ModelProfileLoader

        loader = ModelProfileLoader()
        loader.load_profiles()

        # Get non-existent profile with fallback
        profile = loader.get_profile_or_unknown("nonexistent-model")
        assert profile.model_id == "unknown"

    def test_get_profile_nonexistent_raises_error(self) -> None:
        """Test getting nonexistent profile raises KeyError."""
        from src.core.models.loader import ModelProfileLoader

        loader = ModelProfileLoader()
        loader.load_profiles()

        with pytest.raises(KeyError):
            loader.get_profile("totally-fake-model-that-does-not-exist-anywhere")

    def test_list_models(self) -> None:
        """Test listing all available model IDs."""
        from src.core.models.loader import ModelProfileLoader

        loader = ModelProfileLoader()
        models = loader.list_models()

        assert isinstance(models, list)
        assert len(models) > 0
        assert "gpt-4-turbo" in models or "gpt-3.5-turbo" in models

    def test_reload_profiles(self) -> None:
        """Test reloading profiles from disk."""
        from src.core.models.loader import ModelProfileLoader

        loader = ModelProfileLoader()
        profiles1 = loader.load_profiles()
        loader.reload()
        profiles2 = loader.load_profiles()

        # Should be different instances after reload
        assert profiles1 is not profiles2
        # But should have same content
        assert len(profiles1) == len(profiles2)

    def test_default_loader_functions(self) -> None:
        """Test convenience functions with default loader."""
        from src.core.models.loader import (
            get_model_profile,
            get_model_profile_or_unknown,
            load_model_profiles,
        )

        # Load all profiles
        profiles = load_model_profiles()
        assert len(profiles) > 0

        # Get specific profile
        profile = get_model_profile("gpt-4-turbo")
        assert profile.model_id == "gpt-4-turbo"

        # Get with fallback
        profile_fallback = get_model_profile_or_unknown("fake-model")
        assert profile_fallback.model_id == "unknown"
