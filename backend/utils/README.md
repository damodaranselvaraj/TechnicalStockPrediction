# Backend Utils

This directory contains utility modules for the Bullish Stock Scanner backend.

## Modules

### rate_limiter.py

**Purpose**: Enforce API rate limits to prevent exceeding quota limits.

**Classes**:
- `RateLimiter`: Rate limiter that enforces a maximum number of requests per minute using a sliding window approach.

**Usage**:
```python
from utils.rate_limiter import RateLimiter

# Initialize with rate limit (default: 5 requests/minute)
limiter = RateLimiter(requests_per_minute=5)

# Before each API call, wait if necessary
limiter.wait_if_needed()

# Make your API call
response = requests.get("https://api.massive.com/...")

# Check current usage
usage = limiter.get_current_usage()
print(f"Made {usage} requests in the last 60 seconds")
```

**Key Methods**:
- `wait_if_needed()`: Wait if necessary to enforce rate limit, then record the request
- `get_current_usage()`: Get number of requests in the current sliding window
- `time_until_next_available()`: Calculate wait time before next request
- `reset()`: Clear all tracked timestamps

**Integration with PolygonClient**:

The `RateLimiter` is designed to be integrated into the `PolygonClient` class:

```python
class PolygonClient:
    def __init__(self, api_token: str, rate_limit_per_minute: int = 5):
        self.api_token = api_token
        self.rate_limiter = RateLimiter(rate_limit_per_minute)
    
    def _make_request(self, url: str, params: dict) -> dict:
        # Enforce rate limit before making request
        self.rate_limiter.wait_if_needed()
        
        # Make the API call
        response = requests.get(url, params={**params, "apiKey": self.api_token})
        return response.json()
```

**Algorithm**:

The rate limiter uses a **sliding window** approach:
1. Track timestamps of all API calls in the last 60 seconds
2. Before each new request:
   - Remove timestamps older than 60 seconds
   - Check if we've reached the rate limit
   - If at limit, sleep until oldest timestamp expires (60s + small buffer)
   - Record the new request timestamp

This ensures we never exceed the configured rate limit while being as efficient as possible.

**Configuration**:

Rate limits are configured via environment variables:
- `RATE_LIMIT_PER_MINUTE=5` (default for paid Polygon.io/Massive API tier)
- `RATE_LIMIT_PER_MINUTE=1` (for free tier)

**Testing**:

Comprehensive tests are available in `test_rate_limiter.py`:
```bash
# Run all tests (includes tests with 60s delays)
pytest test_rate_limiter.py -v

# Run fast tests only
pytest test_rate_limiter.py -v -k "not exceeds_limit and not sliding_window and not multiple_rapid"
```

**Examples**:

See `rate_limiter_example.py` for comprehensive usage examples, or `rate_limiter_demo.py` for a quick demo.

**Thread Safety**:

The current implementation is **not thread-safe**. For concurrent requests, use locks:

```python
import threading

class ThreadSafeRateLimiter(RateLimiter):
    def __init__(self, requests_per_minute: int = 5):
        super().__init__(requests_per_minute)
        self._lock = threading.Lock()
    
    def wait_if_needed(self) -> None:
        with self._lock:
            super().wait_if_needed()
```

For the MVP, we use synchronous request processing, so thread safety is not required.

### logging_config.py

**Status**: To be implemented in Task 2.3

**Purpose**: Configure logging for the application with consistent formatting and handlers.

---

## Development Guidelines

### Adding New Utilities

When adding new utility modules:

1. **Single Responsibility**: Each utility should have one clear purpose
2. **Documentation**: Include docstrings for all classes and public methods
3. **Tests**: Write unit tests in `test_<module>.py`
4. **Examples**: Provide usage examples in docstrings or example files
5. **Type Hints**: Use type hints for all function signatures
6. **Error Handling**: Validate inputs and raise descriptive errors

### Import Conventions

Utilities should be imported using relative imports from the parent package:

```python
# From backend/services/polygon_client.py
from utils.rate_limiter import RateLimiter
from utils.logging_config import logger
```

### Testing Utilities

Run all utility tests:
```bash
cd backend/utils
pytest -v
```

Run specific test file:
```bash
pytest test_rate_limiter.py -v
```

Run with coverage:
```bash
pytest --cov=. --cov-report=html
```
