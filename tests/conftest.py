"""Pytest configuration for apig tests."""
import pytest


@pytest.fixture
def sample_config():
    """Sample configuration for tests."""
    return {
        "api": {
            "blockchain": {"endpoint": "https://api.blockchain.com", "timeout": 30},
            "market": {"endpoint": "https://api.market.com", "timeout": 30},
        },
        "logging": {"level": "INFO"},
    }
