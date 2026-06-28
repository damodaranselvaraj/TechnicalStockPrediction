# Market Cap Filtering - Feature Enhancement

## Overview

Market cap filtering has been **enabled** in the Bullish Stock Scanner. The system now fetches market capitalization data from the Polygon.io API and applies it as a filter criterion.

## Changes Made

### 1. **New Method in PolygonClient** (`backend/services/polygon_client.py`)

Added `get_ticker_details(ticker)` method that:
- Fetches ticker details from `/v3/reference/tickers/{ticker}` endpoint
- Returns market cap, shares outstanding, company description, industry, sector
- Handles 404 errors gracefully (returns None if ticker not found)
- Includes proper logging and error handling

```python
def get_ticker_details(self, ticker: str) -> Optional[Dict[str, Any]]:
    """Retrieve detailed information for a specific ticker including market cap."""
    # Fetches from: /v3/reference/tickers/{ticker}
    # Returns: Dictionary with market_cap, shares outstanding, etc.
```

### 2. **Updated Scan Workflow** (`backend/api/routes.py`)

Modified `execute_scan()` function to:
- Fetch ticker details for each stock (with caching)
- Extract market cap from ticker details
- Apply market cap filter: exclude stocks below `min_market_cap` threshold
- Log market cap exclusions in the breakdown
- Only fetch market cap if `min_market_cap > 0` (optimization)

**Performance Optimization:**
- Market cap data is **cached** for 24 hours (same as price data)
- Only fetched when the filter is active (`min_market_cap > 0`)
- Reduces redundant API calls on subsequent scans

### 3. **New Exclusion Reason**

Added `market_cap_too_low` to exclusion tracking:
- Logged in Step 3 summary
- Included in exclusion breakdown reporting

## How It Works

### Workflow (Step 3 - Stock Analysis):

1. **Fetch price history** (cached)
2. **Apply price filter** → Exclude if `price < min_price`
3. **Apply volume filter** → Exclude if `avg_volume < min_volume`
4. **Fetch market cap** (cached, only if `min_market_cap > 0`)
   - Cache key: `details:{ticker}`
   - TTL: 24 hours
5. **Apply market cap filter** → Exclude if `market_cap < min_market_cap` or `market_cap is None`
6. **Calculate SMAs** → Exclude if insufficient history
7. **Calculate score** → Add to results

### API Calls Per Stock:

**Without market cap filtering** (`min_market_cap = 0`):
- 1 API call for price history (if not cached)

**With market cap filtering** (`min_market_cap > 0`):
- 1 API call for price history (if not cached)
- 1 API call for ticker details (if not cached)

**With caching (subsequent scans within 24 hours):**
- 0 API calls (all data served from cache)

## Performance Impact

### API Rate Limits:
- **Free tier**: 5 requests/minute → ~2.5 stocks/minute (with market cap)
- **Paid tier**: Higher limits → faster scans

### Scan Time Estimates (with market cap enabled):

| max_stocks | API Calls | Time (Paid) | Time (Free) |
|------------|-----------|-------------|-------------|
| 50         | ~100      | ~1 min      | ~20 min     |
| 100        | ~200      | ~2 min      | ~40 min     |
| 500        | ~1000     | ~10 min     | ~200 min    |

**Note**: Times assume cold cache. Warm cache scans are nearly instant.

## Testing

### Test the Feature:

1. **Start backend** (from `backend/` directory):
   ```bash
   cd backend
   uvicorn main:app --reload --port 8000
   ```

2. **Run a scan** with market cap filter:
   ```bash
   curl "http://localhost:8000/api/scan?min_price=5&min_volume=100000&min_market_cap=100000000&top_n=10&max_stocks=20"
   ```

3. **Check logs** for market cap exclusions:
   ```
   Exclusion breakdown: ... market_cap_too_low=X, ...
   ```

4. **Verify caching**:
   - First scan: Fetches market cap from API
   - Second scan (within 24h): Uses cached market cap data
   - Check `backend/cache/` directory for `details:{ticker}` cache files

### Expected Behavior:

- **If market cap is available**: Filter applies correctly
- **If market cap is null/missing**: Stock is excluded (treated as below threshold)
- **If ticker details API fails**: Stock is excluded with `api_error` reason

## Frontend (No Changes Required)

The frontend already has the `min_market_cap` input field and passes it to the backend. No frontend changes are needed - the feature works immediately!

## Logging

New log entries include market cap in stock analysis:

**Before:**
```
AAPL: price=$150.00, vol=50000000, sma_20=$148.50, sma_50=$145.00, score=75.00
```

**After:**
```
AAPL: price=$150.00, vol=50000000, mkt_cap=$2500000000000, sma_20=$148.50, sma_50=$145.00, score=75.00
```

**Exclusion log:**
```
Excluded ACCO: Market cap $150000000 < $1000000000
```

## Backward Compatibility

✅ **Fully backward compatible**
- If `min_market_cap = 0`: Market cap fetching is skipped (no extra API calls)
- Existing scans continue to work as before
- Default value in frontend is `100000000` ($100M) - users can set to `0` to disable

## Next Steps (Optional Enhancements)

1. **Add market cap to results**: Include market cap in `StockAnalysis` model and display in UI
2. **Smart filtering**: Skip market cap fetch if stock already excluded by price/volume
3. **Batch API calls**: Fetch multiple ticker details in one request (if API supports it)
4. **Market cap ranges**: Allow min/max market cap filters (e.g., small-cap, mid-cap, large-cap)

## Troubleshooting

### Issue: "Market cap always excludes stocks"
- **Check**: Is `min_market_cap` too high? Try `100000000` ($100M) or `0` (disabled)
- **Check**: Are ticker details being fetched? Look for `"Fetching fresh ticker details"` in logs

### Issue: "Scans are very slow"
- **Cause**: Market cap fetching doubles API calls
- **Solution 1**: Reduce `max_stocks` (e.g., 50 instead of 500)
- **Solution 2**: Set `min_market_cap = 0` to disable market cap filtering
- **Solution 3**: Wait for cache to populate, then scans are fast

### Issue: "Market cap is None for some stocks"
- **Cause**: Polygon.io doesn't have market cap data for all tickers (especially newer/smaller stocks)
- **Behavior**: These stocks are automatically excluded
- **This is expected**: The system requires complete data for analysis

## Summary

✅ Market cap filtering is now **ENABLED**
✅ Fully cached for performance
✅ Backward compatible (set `min_market_cap = 0` to disable)
✅ No frontend changes required
✅ Proper error handling and logging
✅ Ready to use immediately!

**Restart your backend server** to apply the changes:
```bash
cd backend
uvicorn main:app --reload --port 8000
```
