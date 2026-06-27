"""
Quick demo of the RateLimiter class (without long waits).
"""

import time
from rate_limiter import RateLimiter


def main():
    print("RateLimiter Quick Demo")
    print("=" * 60)
    
    # Demo 1: Basic usage
    print("\n1. Basic usage - 5 requests with 5/min limit (no waiting):")
    limiter = RateLimiter(requests_per_minute=5)
    
    start = time.time()
    for i in range(5):
        limiter.wait_if_needed()
        print(f"   Request {i+1} - Usage: {limiter.get_current_usage()}/{limiter.requests_per_minute}")
    
    print(f"   Completed in {time.time() - start:.3f} seconds (instant!)")
    
    # Demo 2: Check status
    print("\n2. Status checking:")
    print(f"   Current usage: {limiter.get_current_usage()}")
    print(f"   Time until next: {limiter.time_until_next_available():.1f}s")
    
    # Demo 3: Reset
    print("\n3. After reset:")
    limiter.reset()
    print(f"   Current usage: {limiter.get_current_usage()}")
    print(f"   Ready for {limiter.requests_per_minute} new requests")
    
    # Demo 4: Different rate
    print("\n4. Different rate limit (10/min):")
    limiter2 = RateLimiter(requests_per_minute=10)
    for i in range(10):
        limiter2.wait_if_needed()
    print(f"   Made 10 requests instantly")
    print(f"   Current usage: {limiter2.get_current_usage()}/10")
    
    print("\n" + "=" * 60)
    print("Demo completed successfully!")


if __name__ == "__main__":
    main()
