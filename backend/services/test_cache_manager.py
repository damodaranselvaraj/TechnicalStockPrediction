"""
Unit tests for CacheManager.

Tests cover cache operations, TTL validation, file handling, and error cases.
"""

import pytest
import json
import time
import os
import tempfile
import shutil
from pathlib import Path

from backend.services.cache_manager import CacheManager
from backend.models import CacheEntry


@pytest.fixture
def temp_cache_dir():
    """Create a temporary cache directory for testing."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    # Cleanup after test
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def cache_manager(temp_cache_dir):
    """Create a CacheManager instance with temporary directory."""
    return CacheManager(cache_dir=temp_cache_dir, ttl_hours=24)


class TestCacheManagerInitialization:
    """Test CacheManager initialization."""

    def test_creates_cache_directory(self, temp_cache_dir):
        """Test that cache directory is created if it doesn't exist."""
        cache_dir = os.path.join(temp_cache_dir, "new_cache")
        assert not os.path.exists(cache_dir)

        manager = CacheManager(cache_dir=cache_dir, ttl_hours=24)

        assert os.path.exists(cache_dir)
        assert os.path.isdir(cache_dir)

    def test_default_parameters(self):
        """Test default cache_dir and ttl_hours parameters."""
        manager = CacheManager()

        assert manager.cache_dir == "./cache"
        assert manager.ttl_hours == 24

    def test_custom_parameters(self, temp_cache_dir):
        """Test custom cache_dir and ttl_hours parameters."""
        manager = CacheManager(cache_dir=temp_cache_dir, ttl_hours=48)

        assert manager.cache_dir == temp_cache_dir
        assert manager.ttl_hours == 48


class TestCacheOperations:
    """Test basic cache set and get operations."""

    def test_set_and_get_data(self, cache_manager):
        """Test storing and retrieving data from cache."""
        key = "test:key"
        data = {"ticker": "AAPL", "price": 175.43}

        cache_manager.set(key, data)
        retrieved_data = cache_manager.get(key)

        assert retrieved_data == data

    def test_get_nonexistent_key(self, cache_manager):
        """Test getting a key that doesn't exist returns None."""
        result = cache_manager.get("nonexistent:key")

        assert result is None

    def test_overwrite_existing_key(self, cache_manager):
        """Test that setting a key twice overwrites the previous value."""
        key = "test:key"
        data1 = {"value": 1}
        data2 = {"value": 2}

        cache_manager.set(key, data1)
        cache_manager.set(key, data2)

        retrieved_data = cache_manager.get(key)
        assert retrieved_data == data2

    def test_multiple_keys(self, cache_manager):
        """Test storing and retrieving multiple different keys."""
        keys_data = {
            "tickers:stocks": {"tickers": ["AAPL", "MSFT"]},
            "prices:AAPL:60": {"prices": [100, 101, 102]},
            "prices:MSFT:60": {"prices": [200, 201, 202]},
        }

        # Store all keys
        for key, data in keys_data.items():
            cache_manager.set(key, data)

        # Retrieve and verify all keys
        for key, expected_data in keys_data.items():
            retrieved_data = cache_manager.get(key)
            assert retrieved_data == expected_data


class TestCacheTTL:
    """Test cache TTL validation."""

    def test_fresh_cache_is_valid(self, cache_manager):
        """Test that recently cached data is valid."""
        key = "test:key"
        data = {"value": 123}

        cache_manager.set(key, data)
        retrieved_data = cache_manager.get(key)

        assert retrieved_data == data

    def test_expired_cache_returns_none(self, temp_cache_dir):
        """Test that expired cache entries return None."""
        # Create cache manager with very short TTL (0.001 hours = 3.6 seconds)
        manager = CacheManager(cache_dir=temp_cache_dir, ttl_hours=0.001)

        key = "test:key"
        data = {"value": 123}

        manager.set(key, data)

        # Wait for cache to expire
        time.sleep(4)

        retrieved_data = manager.get(key)
        assert retrieved_data is None

    def test_is_valid_method(self, cache_manager):
        """Test the _is_valid method directly."""
        # Fresh cache entry
        fresh_entry = CacheEntry(timestamp=time.time(), data={})
        assert cache_manager._is_valid(fresh_entry) is True

        # Old cache entry (25 hours ago, TTL is 24 hours)
        old_timestamp = time.time() - (25 * 3600)
        old_entry = CacheEntry(timestamp=old_timestamp, data={})
        assert cache_manager._is_valid(old_entry) is False


class TestCacheFilePath:
    """Test cache file path generation."""

    def test_get_cache_path_uses_sha256(self, cache_manager):
        """Test that cache path uses SHA256 hash of key."""
        import hashlib

        key = "test:key"
        expected_hash = hashlib.sha256(key.encode("utf-8")).hexdigest()
        expected_path = os.path.join(cache_manager.cache_dir, f"{expected_hash}.json")

        actual_path = cache_manager._get_cache_path(key)

        assert actual_path == expected_path

    def test_different_keys_produce_different_paths(self, cache_manager):
        """Test that different keys produce different file paths."""
        key1 = "test:key1"
        key2 = "test:key2"

        path1 = cache_manager._get_cache_path(key1)
        path2 = cache_manager._get_cache_path(key2)

        assert path1 != path2

    def test_special_characters_in_key(self, cache_manager):
        """Test that keys with special characters are handled correctly."""
        key = "test:key/with\\special*chars?<>|"

        # Should not raise exception
        path = cache_manager._get_cache_path(key)

        # Path should be valid
        assert os.path.dirname(path) == cache_manager.cache_dir
        assert path.endswith(".json")


class TestErrorHandling:
    """Test error handling for cache operations."""

    def test_corrupted_json_returns_none(self, cache_manager, temp_cache_dir):
        """Test that corrupted JSON files return None instead of crashing."""
        key = "test:key"
        cache_path = cache_manager._get_cache_path(key)

        # Write corrupted JSON
        with open(cache_path, "w") as f:
            f.write("{ corrupted json }")

        result = cache_manager.get(key)
        assert result is None

    def test_missing_timestamp_returns_none(self, cache_manager, temp_cache_dir):
        """Test that cache entries missing timestamp return None."""
        key = "test:key"
        cache_path = cache_manager._get_cache_path(key)

        # Write cache entry without timestamp
        with open(cache_path, "w") as f:
            json.dump({"data": {"value": 123}}, f)

        result = cache_manager.get(key)
        assert result is None

    def test_empty_file_returns_none(self, cache_manager, temp_cache_dir):
        """Test that empty cache files return None."""
        key = "test:key"
        cache_path = cache_manager._get_cache_path(key)

        # Create empty file
        Path(cache_path).touch()

        result = cache_manager.get(key)
        assert result is None


class TestCacheIntegration:
    """Integration tests for realistic cache usage scenarios."""

    def test_cache_tickers_workflow(self, cache_manager):
        """Test caching ticker list as in real workflow."""
        cache_key = "tickers:stocks"
        tickers_data = {
            "tickers": [
                {"symbol": "AAPL", "name": "Apple Inc"},
                {"symbol": "MSFT", "name": "Microsoft Corp"},
            ],
            "count": 2,
        }

        # First call: cache miss, set cache
        result = cache_manager.get(cache_key)
        assert result is None

        cache_manager.set(cache_key, tickers_data)

        # Second call: cache hit
        result = cache_manager.get(cache_key)
        assert result == tickers_data

    def test_cache_price_history_workflow(self, cache_manager):
        """Test caching price history as in real workflow."""
        ticker = "AAPL"
        days = 60
        cache_key = f"prices:{ticker}:{days}"

        price_data = {
            "ticker": ticker,
            "prices": [
                {"date": "2024-01-15", "close": 175.43, "volume": 50000000},
                {"date": "2024-01-16", "close": 176.20, "volume": 52000000},
            ],
        }

        # Simulate API call with caching
        cached = cache_manager.get(cache_key)
        if cached is None:
            # Simulate API call
            api_response = price_data
            cache_manager.set(cache_key, api_response)
            result = api_response
        else:
            result = cached

        assert result == price_data

        # Second call should hit cache
        cached = cache_manager.get(cache_key)
        assert cached == price_data
