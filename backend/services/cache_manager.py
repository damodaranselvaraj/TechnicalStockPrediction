"""
Cache Manager for the Bullish Stock Scanner.

This module provides file-based caching functionality to minimize API calls
and improve performance. Cache entries are stored as JSON files with timestamps
for TTL validation.
"""

import json
import os
import hashlib
import time
from typing import Optional, Union, Dict, List, Any
from pathlib import Path
import logging

from backend.models import CacheEntry

logger = logging.getLogger(__name__)


class CacheManager:
    """
    Manages file-based caching with timestamp-based expiration.

    Cache files are stored using SHA256 hash of the cache key as the filename
    to avoid filesystem issues with special characters. Each cache entry includes
    a timestamp for TTL validation.

    Attributes:
        cache_dir: Directory path for cache file storage
        ttl_hours: Time-to-live in hours for cache entries
    """

    def __init__(self, cache_dir: str = "./cache", ttl_hours: int = 24):
        """
        Initialize Cache Manager.

        Args:
            cache_dir: Directory path for cache storage (default: "./cache")
            ttl_hours: Cache expiration time in hours (default: 24)
        """
        self.cache_dir = cache_dir
        self.ttl_hours = ttl_hours

        # Create cache directory if it doesn't exist
        Path(self.cache_dir).mkdir(parents=True, exist_ok=True)

        logger.info(f"CacheManager initialized: dir={cache_dir}, ttl={ttl_hours}h")

    def get(self, key: str) -> Optional[Union[Dict[str, Any], List[Any]]]:
        """
        Retrieve cached data if valid, None if expired or missing.

        Args:
            key: Cache key string (e.g., "tickers:stocks" or "prices:AAPL:60")

        Returns:
            Cached data (dict or list) if valid, None if expired or missing
        """
        cache_path = self._get_cache_path(key)

        # Check if cache file exists
        if not os.path.exists(cache_path):
            logger.debug(f"Cache miss: {key} (file not found)")
            return None

        try:
            # Read cache file
            with open(cache_path, "r", encoding="utf-8") as f:
                cache_data = json.load(f)

            # Parse cache entry
            cache_entry = CacheEntry(**cache_data)

            # Validate cache freshness
            if self._is_valid(cache_entry):
                logger.debug(f"Cache hit: {key}")
                return cache_entry.data
            else:
                age_hours = (time.time() - cache_entry.timestamp) / 3600
                logger.debug(f"Cache expired: {key} (age: {age_hours:.1f}h)")
                return None

        except (json.JSONDecodeError, IOError, KeyError, ValueError, TypeError) as e:
            logger.warning(f"Cache read error for {key}: {str(e)}")
            return None

    def set(self, key: str, data: Union[Dict[str, Any], List[Any]]) -> None:
        """
        Store data to cache with current timestamp.

        Args:
            key: Cache key string
            data: Data (dict or list) to cache
        """
        cache_path = self._get_cache_path(key)

        # Create cache entry with current timestamp
        cache_entry = CacheEntry(timestamp=time.time(), data=data)

        try:
            # Write cache file
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(cache_entry.model_dump(), f, indent=2)

            logger.debug(f"Cache set: {key}")

        except IOError as e:
            logger.error(f"Cache write error for {key}: {str(e)}")

    def _is_valid(self, cache_entry: CacheEntry) -> bool:
        """
        Check if cache entry is within TTL.

        Args:
            cache_entry: CacheEntry object with timestamp

        Returns:
            True if cache is valid, False if expired
        """
        age_seconds = time.time() - cache_entry.timestamp
        age_hours = age_seconds / 3600

        return age_hours < self.ttl_hours

    def _get_cache_path(self, key: str) -> str:
        """
        Generate file path for cache key using SHA256 hash.

        Args:
            key: Cache key string

        Returns:
            Absolute file path for cache file
        """
        # Generate SHA256 hash of key
        key_hash = hashlib.sha256(key.encode("utf-8")).hexdigest()

        # Create filename with .json extension
        filename = f"{key_hash}.json"

        # Return full path
        return os.path.join(self.cache_dir, filename)
