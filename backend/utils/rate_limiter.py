"""
Rate limiter for API requests.

This module implements a simple rate limiter that tracks API call timestamps
and enforces a maximum number of requests per minute by sleeping when necessary.
"""

import time
from collections import deque
from typing import Deque


class RateLimiter:
    """
    Rate limiter that enforces a maximum number of requests per minute.
    
    Uses a sliding window approach with timestamps to track recent API calls
    and sleeps when the rate limit would be exceeded.
    
    Example:
        >>> limiter = RateLimiter(requests_per_minute=5)
        >>> limiter.wait_if_needed()  # Waits if rate limit would be exceeded
        >>> # Make API call here
    """
    
    def __init__(self, requests_per_minute: int = 5):
        """
        Initialize the rate limiter.
        
        Args:
            requests_per_minute: Maximum number of requests allowed per minute.
                Default is 5 (suitable for paid Polygon.io/Massive API tier).
        """
        if requests_per_minute <= 0:
            raise ValueError("requests_per_minute must be positive")
        
        self.requests_per_minute = requests_per_minute
        self.request_timestamps: Deque[float] = deque()
        self.window_seconds = 60.0  # One minute window
    
    def wait_if_needed(self) -> None:
        """
        Wait if necessary to enforce rate limit, then record the request.
        
        This method should be called before making an API request. It will:
        1. Remove timestamps older than the sliding window (60 seconds)
        2. Check if we've reached the rate limit
        3. Sleep if needed to avoid exceeding the limit
        4. Record the current request timestamp
        
        The method blocks (sleeps) until it's safe to proceed with the request.
        """
        current_time = time.time()
        
        # Remove timestamps outside the sliding window (older than 60 seconds)
        while self.request_timestamps and current_time - self.request_timestamps[0] > self.window_seconds:
            self.request_timestamps.popleft()
        
        # Check if we've hit the rate limit
        if len(self.request_timestamps) >= self.requests_per_minute:
            # Calculate how long to wait until the oldest request expires from the window
            oldest_timestamp = self.request_timestamps[0]
            time_to_wait = self.window_seconds - (current_time - oldest_timestamp)
            
            if time_to_wait > 0:
                # Add a small buffer (0.1s) to avoid edge cases with timing precision
                time_to_wait += 0.1
                time.sleep(time_to_wait)
                
                # Update current time after sleeping
                current_time = time.time()
                
                # Clean up expired timestamps again after sleeping
                while self.request_timestamps and current_time - self.request_timestamps[0] > self.window_seconds:
                    self.request_timestamps.popleft()
        
        # Record this request timestamp
        self.request_timestamps.append(current_time)
    
    def reset(self) -> None:
        """
        Reset the rate limiter by clearing all tracked timestamps.
        
        This is useful for testing or when you want to start fresh.
        """
        self.request_timestamps.clear()
    
    def get_current_usage(self) -> int:
        """
        Get the number of requests made in the current sliding window.
        
        Returns:
            Number of requests in the last 60 seconds.
        """
        current_time = time.time()
        
        # Remove timestamps outside the sliding window
        while self.request_timestamps and current_time - self.request_timestamps[0] > self.window_seconds:
            self.request_timestamps.popleft()
        
        return len(self.request_timestamps)
    
    def time_until_next_available(self) -> float:
        """
        Calculate how long to wait before the next request can be made.
        
        Returns:
            Seconds to wait before next request (0.0 if request can be made immediately).
        """
        current_time = time.time()
        
        # Remove timestamps outside the sliding window
        while self.request_timestamps and current_time - self.request_timestamps[0] > self.window_seconds:
            self.request_timestamps.popleft()
        
        # If we haven't hit the limit, no wait needed
        if len(self.request_timestamps) < self.requests_per_minute:
            return 0.0
        
        # Calculate wait time based on oldest timestamp
        oldest_timestamp = self.request_timestamps[0]
        time_to_wait = self.window_seconds - (current_time - oldest_timestamp)
        
        return max(0.0, time_to_wait)
