"""
Example usage of the RateLimiter class.

This script demonstrates how to use the RateLimiter to enforce API rate limits.
"""

import time
from rate_limiter import RateLimiter


def simulate_api_call(ticker: str, call_number: int) -> None:
    """Simulate making an API call."""
    print(f"  [{call_number}] Making API call for {ticker}...")
    # In real code, this would be: requests.get(f"https://api.massive.com/...")
    time.sleep(0.1)  # Simulate network latency
    print(f"  [{call_number}] Response received for {ticker}")


def main():
    """Demonstrate RateLimiter usage."""
    
    print("=" * 60)
    print("RateLimiter Example")
    print("=" * 60)
    print()
    
    # Example 1: Basic usage with 5 requests/minute
    print("Example 1: Basic rate limiting (5 requests/minute)")
    print("-" * 60)
    
    limiter = RateLimiter(requests_per_minute=5)
    tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"]
    
    print(f"Configured: {limiter.requests_per_minute} requests/minute")
    print(f"Making {len(tickers)} API calls (should complete quickly)...\n")
    
    start_time = time.time()
    
    for i, ticker in enumerate(tickers, 1):
        # Wait if needed to respect rate limit
        limiter.wait_if_needed()
        
        # Make the API call
        simulate_api_call(ticker, i)
        
        # Show current usage
        usage = limiter.get_current_usage()
        print(f"  Current usage: {usage}/{limiter.requests_per_minute}")
        print()
    
    elapsed = time.time() - start_time
    print(f"Total time: {elapsed:.2f} seconds")
    print(f"All {len(tickers)} requests completed successfully!\n")
    
    # Example 2: Exceeding rate limit
    print("\n" + "=" * 60)
    print("Example 2: Exceeding rate limit (3 requests/minute)")
    print("-" * 60)
    
    limiter2 = RateLimiter(requests_per_minute=3)
    tickers2 = ["NVDA", "META", "NFLX", "ORCL"]  # 4 tickers, limit is 3
    
    print(f"Configured: {limiter2.requests_per_minute} requests/minute")
    print(f"Making {len(tickers2)} API calls (4th call will wait)...\n")
    
    start_time = time.time()
    
    for i, ticker in enumerate(tickers2, 1):
        current_usage = limiter2.get_current_usage()
        wait_time = limiter2.time_until_next_available()
        
        if wait_time > 0:
            print(f"  [{i}] Rate limit reached ({current_usage}/{limiter2.requests_per_minute})")
            print(f"  [{i}] Waiting {wait_time:.1f} seconds before next request...\n")
        
        # Wait if needed to respect rate limit (this will sleep if necessary)
        limiter2.wait_if_needed()
        
        # Make the API call
        simulate_api_call(ticker, i)
        print()
    
    elapsed = time.time() - start_time
    print(f"Total time: {elapsed:.2f} seconds")
    print(f"All {len(tickers2)} requests completed successfully!\n")
    
    # Example 3: Checking status without making requests
    print("\n" + "=" * 60)
    print("Example 3: Checking rate limiter status")
    print("-" * 60)
    
    limiter3 = RateLimiter(requests_per_minute=10)
    
    # Make a few requests
    for _ in range(7):
        limiter3.wait_if_needed()
    
    usage = limiter3.get_current_usage()
    wait_time = limiter3.time_until_next_available()
    
    print(f"Current usage: {usage}/{limiter3.requests_per_minute}")
    print(f"Time until next available: {wait_time:.2f} seconds")
    print(f"Can make {limiter3.requests_per_minute - usage} more requests immediately")
    print()
    
    # Reset and check again
    limiter3.reset()
    usage = limiter3.get_current_usage()
    
    print(f"After reset:")
    print(f"Current usage: {usage}/{limiter3.requests_per_minute}")
    print(f"Can make {limiter3.requests_per_minute} requests immediately")
    print()
    
    print("=" * 60)
    print("Examples completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
