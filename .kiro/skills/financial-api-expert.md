# Financial Data API Expert Skill

You are an expert in working with financial market data APIs, specifically Polygon.io / Massive REST API for stock market data.

## Core Expertise

### Massive REST API (formerly Polygon.io)
- **Base URL**: `https://api.massive.com` (legacy Polygon.io endpoints still work)
- **Authentication**: Bearer token in header OR query parameter `?apiKey=TOKEN`
- **Data**: Real-time and historical stock data, adjusted for splits/dividends
- **Rate Limits**: Free tier (5 calls/min), paid tiers (higher limits)

### Key Endpoints

#### 1. Get Ticker List
```python
GET /v3/reference/tickers?market=stocks&active=true&limit=1000

Response:
{
  "status": "OK",
  "results": [
    {
      "ticker": "AAPL",
      "name": "Apple Inc.",
      "market": "stocks",
      "locale": "us",
      "primary_exchange": "XNAS",
      "type": "CS",
      "active": true,
      "currency_name": "usd"
    }
  ],
  "next_url": "..."  // For pagination
}
```

#### 2. Get Daily Bars (OHLCV)
```python
GET /v2/aggs/ticker/{ticker}/range/1/day/{from}/{to}?adjusted=true&sort=asc

Parameters:
- ticker: Stock symbol (e.g., AAPL)
- from: Start date (YYYY-MM-DD)
- to: End date (YYYY-MM-DD)
- adjusted: true (for split/dividend adjustments)
- sort: asc or desc
- limit: Max results (default 5000, max 50000)

Response:
{
  "ticker": "AAPL",
  "status": "OK",
  "adjusted": true,
  "results": [
    {
      "v": 89116800,      // Volume
      "vw": 150.2395,     // Volume weighted average price
      "o": 150.02,        // Open
      "c": 150.43,        // Close
      "h": 151.29,        // High
      "l": 149.49,        // Low
      "t": 1642564800000, // Timestamp (ms)
      "n": 645365         // Number of transactions
    }
  ]
}
```

#### 3. Get Grouped Daily Bars
```python
GET /v2/aggs/grouped/locale/us/market/stocks/{date}?adjusted=true

Response: All tickers' OHLCV data for a single date
```

#### 4. Get Previous Close
```python
GET /v2/aggs/ticker/{ticker}/prev?adjusted=true

Response: Previous trading day's OHLCV data
```

### Financial Data Concepts

#### Trading Days vs Calendar Days
- **Trading day**: NYSE/Nasdaq session day (excludes weekends, holidays)
- Always work with trading days for technical analysis
- Use market calendar APIs to identify non-trading days
- When calculating "N days ago", count trading days only

#### Price Adjustments
- **Split adjustment**: Adjusts historical prices for stock splits
- **Dividend adjustment**: Adjusts for dividend payments
- **Always use `adjusted=true`** to get accurate historical comparisons
- Example: 2-for-1 split doubles share count, halves historical prices

#### OHLCV Data
- **Open (o)**: First trade price of the session
- **High (h)**: Highest price during session
- **Low (l)**: Lowest price during session
- **Close (c)**: Last trade price of the session
- **Volume (v)**: Number of shares traded
- Use close prices for most technical indicators (SMA, RSI, etc.)

### Technical Indicators

#### Simple Moving Average (SMA)
```python
def calculate_sma(prices: list[float], period: int) -> float:
    """
    Calculate Simple Moving Average.
    
    Args:
        prices: List of closing prices (most recent last)
        period: Number of periods (e.g., 20 for 20-day SMA)
    
    Returns:
        SMA value, or None if insufficient data
    """
    if len(prices) < period:
        return None
    
    recent_prices = prices[-period:]
    return sum(recent_prices) / period
```

#### Volume Analysis
```python
def calculate_avg_volume(volumes: list[int], period: int) -> float:
    """Calculate average volume over period."""
    if len(volumes) < period:
        return None
    return sum(volumes[-period:]) / period

def calculate_rvol(current_volume: int, avg_volume: float) -> float:
    """Relative volume: current volume / average volume."""
    return current_volume / avg_volume if avg_volume > 0 else 0
```

#### 52-Week High/Low
```python
def calculate_52w_high_low(prices: list[float]) -> tuple[float, float]:
    """
    Calculate 52-week high and low.
    Assumes 252 trading days per year.
    """
    if len(prices) < 252:
        return None, None
    
    last_252 = prices[-252:]
    return max(last_252), min(last_252)
```

### Rate Limiting Best Practices

#### Implement Rate Limiter
```python
import time
from collections import deque

class RateLimiter:
    def __init__(self, max_calls: int, period_seconds: int = 60):
        self.max_calls = max_calls
        self.period = period_seconds
        self.calls = deque()
    
    def wait_if_needed(self):
        now = time.time()
        
        # Remove calls outside the time window
        while self.calls and self.calls[0] < now - self.period:
            self.calls.popleft()
        
        # If at limit, wait
        if len(self.calls) >= self.max_calls:
            sleep_time = self.period - (now - self.calls[0])
            if sleep_time > 0:
                time.sleep(sleep_time)
        
        self.calls.append(time.time())
```

#### Batch API Calls
- Use grouped endpoints when available
- Cache aggressively (daily bars don't change)
- Fetch multiple tickers in parallel (respect rate limits)
- Use webhooks/streaming for real-time data (paid plans)

### Caching Strategy

#### File-Based Cache
```python
import json
import hashlib
from pathlib import Path
from datetime import datetime, timedelta

class APICache:
    def __init__(self, cache_dir: str, ttl_hours: int = 24):
        self.cache_dir = Path(cache_dir)
        self.ttl = timedelta(hours=ttl_hours)
        self.cache_dir.mkdir(exist_ok=True)
    
    def _get_cache_key(self, endpoint: str, params: dict) -> str:
        key_str = f"{endpoint}:{json.dumps(params, sort_keys=True)}"
        return hashlib.sha256(key_str.encode()).hexdigest()
    
    def get(self, endpoint: str, params: dict) -> dict | None:
        cache_file = self.cache_dir / self._get_cache_key(endpoint, params)
        
        if not cache_file.exists():
            return None
        
        with open(cache_file) as f:
            cached = json.load(f)
        
        cached_time = datetime.fromisoformat(cached['timestamp'])
        if datetime.now() - cached_time > self.ttl:
            return None  # Expired
        
        return cached['data']
    
    def set(self, endpoint: str, params: dict, data: dict):
        cache_file = self.cache_dir / self._get_cache_key(endpoint, params)
        
        with open(cache_file, 'w') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'data': data
            }, f)
```

#### Cache Key Strategies
- **Ticker lists**: Cache by market type and date
- **Daily bars**: Cache by `(ticker, from_date, to_date)`
- **TTL**: 24 hours for historical data (immutable after market close)
- **Invalidation**: Manual flush for corporate action re-adjustments

### Error Handling

#### Common API Errors
```python
import requests

def make_api_request(url: str, params: dict) -> dict:
    """Make API request with proper error handling."""
    try:
        response = requests.get(url, params=params, timeout=10)
        
        # Check status code
        if response.status_code == 429:
            raise RateLimitError("API rate limit exceeded")
        elif response.status_code == 401:
            raise AuthenticationError("Invalid API token")
        elif response.status_code == 404:
            raise NotFoundError(f"Ticker not found: {params.get('ticker')}")
        elif response.status_code >= 500:
            raise ServerError("Polygon.io server error")
        
        response.raise_for_status()
        
        # Parse JSON
        data = response.json()
        
        # Check API status field
        if data.get('status') != 'OK':
            raise APIError(f"API returned status: {data.get('status')}")
        
        return data
        
    except requests.Timeout:
        raise TimeoutError("API request timed out")
    except requests.RequestException as e:
        raise APIError(f"Request failed: {str(e)}")
```

### Data Quality Checks

#### Validate Data
```python
def validate_ohlcv(bar: dict) -> bool:
    """Validate OHLCV bar data."""
    # Check required fields
    required = ['o', 'h', 'l', 'c', 'v']
    if not all(field in bar for field in required):
        return False
    
    # Check price logic: low <= open, close <= high
    if not (bar['l'] <= bar['o'] <= bar['h']):
        return False
    if not (bar['l'] <= bar['c'] <= bar['h']):
        return False
    
    # Check positive values
    if bar['v'] < 0 or any(bar[f] <= 0 for f in ['o', 'h', 'l', 'c']):
        return False
    
    return True
```

## Project-Specific Guidelines

### For This Stock Scanner
1. **Always use `adjusted=true`** for historical price data
2. **Cache aggressively** - daily bars are immutable after market close
3. **Respect rate limits** - 5 calls/min free tier, configure via settings
4. **Fetch 60 days minimum** - needed for 50-day SMA calculation
5. **Filter tickers** before fetching price history to minimize API calls
6. **Log all API calls** with timing for debugging and optimization

### Performance Tips
- Batch ticker fetches when possible
- Use grouped endpoints for universe screening
- Cache universe list for 24 hours (changes infrequently)
- Parallel fetch with rate limiting for multiple tickers
- Request only necessary date range (avoid over-fetching)

## When to Use This Skill

Activate this skill when:
- Integrating with Polygon.io / Massive REST API
- Calculating technical indicators (SMA, volume, etc.)
- Implementing rate limiting for API calls
- Designing caching strategies for market data
- Troubleshooting API errors or data quality issues
- Optimizing API usage and performance
- Working with financial time series data
