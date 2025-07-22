import pytest
from src.core.config import Settings


def test_settings_defaults():
    """Test default settings values"""
    settings = Settings(secret_key="test-secret")
    
    assert settings.app_name == "character-live-mvp"
    assert settings.app_env == "development"
    assert settings.api_host == "0.0.0.0"
    assert settings.api_port == 8000


def test_settings_validation():
    """Test settings validation"""
    # Test invalid app_env
    with pytest.raises(ValueError, match="app_env must be one of"):
        Settings(secret_key="test", app_env="invalid")
    
    # Test invalid log_level
    with pytest.raises(ValueError, match="log_level must be one of"):
        Settings(secret_key="test", log_level="INVALID")


def test_environment_helpers():
    """Test environment helper methods"""
    # Development
    settings = Settings(secret_key="test", app_env="development")
    assert settings.is_development is True
    assert settings.is_production is False
    assert settings.is_test is False
    
    # Production
    settings = Settings(secret_key="test", app_env="production")
    assert settings.is_development is False
    assert settings.is_production is True
    assert settings.is_test is False
    
    # Test
    settings = Settings(secret_key="test", app_env="test")
    assert settings.is_development is False
    assert settings.is_production is False
    assert settings.is_test is True