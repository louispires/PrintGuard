"""Tests for configuration settings."""

import pytest
from pathlib import Path

from printguard.core.config import Settings


class TestSettings:
    """Tests for the Settings configuration class."""

    def test_default_settings(self) -> None:
        """Default settings should have expected values."""
        settings = Settings(
            DATA_DIR=Path("/tmp/test_data"),
            MODEL_DIR=Path("/tmp/test_models"),
        )
        
        assert settings.APP_NAME == "PrintGuard"
        assert settings.DEBUG is False
        assert settings.DETECTION_INTERVAL == 0.5
        assert settings.MAX_CONCURRENT_INFERENCES == 3

    def test_database_url_auto_generated(self) -> None:
        """DATABASE_URL should be auto-generated from DATA_DIR."""
        settings = Settings(
            DATA_DIR=Path("/tmp/test_data"),
            MODEL_DIR=Path("/tmp/test_models"),
        )
        
        assert settings.DATABASE_URL is not None
        assert "sqlite+aiosqlite" in settings.DATABASE_URL
        assert "printguard.db" in settings.DATABASE_URL

    def test_vapid_keys_path_auto_generated(self) -> None:
        """WEBPUSH_VAPID_KEYS_PATH should default to DATA_DIR."""
        settings = Settings(
            DATA_DIR=Path("/tmp/test_data"),
            MODEL_DIR=Path("/tmp/test_models"),
        )
        
        assert settings.WEBPUSH_VAPID_KEYS_PATH is not None
        assert "webpush_vapid_keys.json" in str(settings.WEBPUSH_VAPID_KEYS_PATH)

    def test_redis_default_url(self) -> None:
        """Redis URL should have correct default."""
        settings = Settings(
            DATA_DIR=Path("/tmp/test_data"),
            MODEL_DIR=Path("/tmp/test_models"),
        )
        
        assert settings.REDIS_URL == "redis://localhost:6379"

    def test_custom_redis_url(self) -> None:
        """Custom Redis URL should override default."""
        custom_url = "redis://custom-host:6380"
        settings = Settings(
            DATA_DIR=Path("/tmp/test_data"),
            MODEL_DIR=Path("/tmp/test_models"),
            REDIS_URL=custom_url,
        )
        
        assert settings.REDIS_URL == custom_url
