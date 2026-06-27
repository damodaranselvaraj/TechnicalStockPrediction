"""
Unit tests for the RateLimiter class.

Tests verify:
- Proper initialization
- Rate limiting enforcement
- Sliding window behavior
- Reset functionality
- Usage tracking
"""

import time
import pytest
from rate_limiter import RateLimiter


class TestRateLimiter:
    """Test suite for RateLimiter class."""
    
    def test_initialization_valid(self):
        """Test that RateLimiter initializes correctly with valid parameters."""
        limiter = RateLimiter(requests_per_minute=5)
        assert limiter.requests_per_minute == 5
        assert len(limiter.request_timestamps) == 0
        assert limiter.window_seconds == 60.0
    
    def test_initialization_custom_rate(self):
        """Test initialization with custom rate limit."""
        limiter = RateLimiter(requests_per_minute=10)
        assert limiter.requests_per_minute == 10
    
    def test_initialization_invalid_rate(self):
        """Test that invalid rate raises ValueError."""
        with pytest.raises(ValueError, match="requests_per_minute must be positive"):
            RateLimiter(requests_per_minute=0)
        
        with pytest.raises(ValueError, match="requests_per_minute must be positive"):
            RateLimiter(requests_per_minute=-5)
    
    def test_wait_if_needed_under_limit(self):
        """Test that wait_if_needed doesn't sleep when under rate limit."""
        limiter = RateLimiter(requests_per_minute=5)
        
        start_time = time.time()
        
        # Make 5 requests (at the limit)
        for _ in range(5):
            limiter.wait_if_needed()
        
        elapsed = time.time() - start_time
        
        # Should complete almost instantly (no waiting)
        assert elapsed < 0.5, f"Expected fast execution, but took {elapsed:.2f}s"
        assert limiter.get_current_usage() == 5
    
    def test_wait_if_needed_exceeds_limit(self):
        """Test that wait_if_needed sleeps when rate limit would be exceeded."""
        limiter = RateLimiter(requests_per_minute=3)
        
        # Make 3 requests quickly (at the limit)
        for _ in range(3):
            limiter.wait_if_needed()
        
        assert limiter.get_current_usage() == 3
        
        # The 4th request should trigger a wait
        start_time = time.time()
        limiter.wait_if_needed()
        elapsed = time.time() - start_time
        
        # Should have waited ~60 seconds (plus small buffer)
        assert elapsed >= 60.0, f"Expected ~60s wait, but only waited {elapsed:.2f}s"
        assert elapsed < 61.0, f"Waited too long: {elapsed:.2f}s"
    
    def test_sliding_window_behavior(self):
        """Test that old timestamps are properly removed from the sliding window."""
        limiter = RateLimiter(requests_per_minute=2)
        
        # Make 2 requests
        limiter.wait_if_needed()
        limiter.wait_if_needed()
        
        assert limiter.get_current_usage() == 2
        
        # Wait for timestamps to expire from window
        time.sleep(61)
        
        # Old timestamps should be removed
        assert limiter.get_current_usage() == 0
        
        # Should be able to make 2 more requests immediately
        start_time = time.time()
        limiter.wait_if_needed()
        limiter.wait_if_needed()
        elapsed = time.time() - start_time
        
        assert elapsed < 0.5, "Should not wait after window expired"
        assert limiter.get_current_usage() == 2
    
    def test_reset(self):
        """Test that reset clears all tracked timestamps."""
        limiter = RateLimiter(requests_per_minute=5)
        
        # Make some requests
        for _ in range(3):
            limiter.wait_if_needed()
        
        assert limiter.get_current_usage() == 3
        
        # Reset
        limiter.reset()
        
        # Usage should be 0 after reset
        assert limiter.get_current_usage() == 0
        assert len(limiter.request_timestamps) == 0
    
    def test_get_current_usage(self):
        """Test that get_current_usage returns accurate count."""
        limiter = RateLimiter(requests_per_minute=10)
        
        # Initially 0
        assert limiter.get_current_usage() == 0
        
        # After 1 request
        limiter.wait_if_needed()
        assert limiter.get_current_usage() == 1
        
        # After 5 requests
        for _ in range(4):
            limiter.wait_if_needed()
        assert limiter.get_current_usage() == 5
    
    def test_time_until_next_available_immediate(self):
        """Test time_until_next_available when request can be made immediately."""
        limiter = RateLimiter(requests_per_minute=5)
        
        # No requests yet
        assert limiter.time_until_next_available() == 0.0
        
        # Under limit
        for _ in range(3):
            limiter.wait_if_needed()
        
        assert limiter.time_until_next_available() == 0.0
    
    def test_time_until_next_available_at_limit(self):
        """Test time_until_next_available when at rate limit."""
        limiter = RateLimiter(requests_per_minute=2)
        
        # Fill up to limit
        limiter.wait_if_needed()
        limiter.wait_if_needed()
        
        # Should return ~60 seconds
        wait_time = limiter.time_until_next_available()
        assert 59.0 <= wait_time <= 60.0, f"Expected ~60s, got {wait_time:.2f}s"
    
    def test_multiple_rapid_requests(self):
        """Test handling of multiple rapid requests in sequence."""
        limiter = RateLimiter(requests_per_minute=3)
        
        start_time = time.time()
        
        # Make 6 requests (2x the limit)
        # First 3 should be immediate, next 3 should wait
        for i in range(6):
            limiter.wait_if_needed()
        
        elapsed = time.time() - start_time
        
        # Should have waited at least 60 seconds for the 2nd batch
        assert elapsed >= 60.0, f"Expected ~60s for 6 requests with 3/min limit, got {elapsed:.2f}s"
        assert elapsed < 62.0, f"Took too long: {elapsed:.2f}s"
        
        # All 6 requests should be completed
        # (but only 3 in current window since more than 60s passed)
        assert limiter.get_current_usage() == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
