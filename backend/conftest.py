"""
Pytest configuration for backend tests.

Sets up the test environment with required environment variables.
"""

import os
import pytest


# Set required environment variables before any imports
os.environ.setdefault('POLYGON_TOKEN', 'test_token_12345')
os.environ.setdefault('CACHE_DIR', './test_cache')
os.environ.setdefault('CACHE_TTL_HOURS', '24')
os.environ.setdefault('LOG_LEVEL', 'DEBUG')
os.environ.setdefault('RATE_LIMIT_PER_MINUTE', '5')


@pytest.fixture(scope="session", autouse=True)
def setup_test_env():
    """Set up test environment variables."""
    # Already set above, but this fixture ensures they're available
    yield
