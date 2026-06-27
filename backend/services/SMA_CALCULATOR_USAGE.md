# SMA Calculator Usage Guide

## Overview

The `SMACalculator` service calculates Simple Moving Averages (SMAs) for stock price data. It's a core component of the technical analysis pipeline in the Bullish Stock Scanner.

## Features

- **20-day SMA**: Short-term trend indicator
- **50-day SMA**: Long-term trend indicator  
- **Automatic validation**: Returns `None` for insufficient data
- **Precision**: Results rounded to 2 decimal places
- **Logging**: Detailed logging for debugging and monitoring

## Requirements Validation

**Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5**

- ✅ **4.1**: Calculates 20-day Simple Moving Average
- ✅ **4.2**: Calculates 50-day Simple Moving Average  
- ✅ **4.3**: Uses closing prices from price history
- ✅ **4.4**: Excludes stocks with insufficient data (< 50 days)
- ✅ **4.5**: Returns SMA values with two decimal precision

## Basic Usage

### Calculate Individual SMA

```python
from backend.services.sma_calculator import SMACalculator

calculator = SMACalculator()

# Calculate 20-day SMA
prices = [150.0, 151.0, 152.0, ... ]  # List of closing prices
sma_20 = calculator.calculate_sma(prices, period=20)

if sma_20 is not None:
    print(f"20-day SMA: ${sma_20}")
else:
    print("Insufficient data for SMA calculation")
```

### Calculate Both SMAs for a Stock

```python
from backend.services.sma_calculator import SMACalculator
from backend.models import StockPrice

calculator = SMACalculator()

# Price history from Polygon.io API
price_history = [
    StockPrice(ticker="AAPL", date="2024-01-01", close=175.43, volume=50000000),
    StockPrice(ticker="AAPL", date="2024-01-02", close=176.12, volume=51000000),
    # ... 58 more days
]

result = calculator.calculate_stock_smas(price_history)

if result:
    print(f"20-day SMA: ${result['sma_20']}")
    print(f"50-day SMA: ${result['sma_50']}")
else:
    print("Insufficient price history (need at least 50 days)")
```

## Integration with Scan Workflow

The SMA Calculator fits into the scan workflow as follows:

```python
# Step 3 of execute_scan workflow (from design.md)

for ticker in qualifying_tickers:
    # Get price history (with caching)
    price_cache_key = f"prices:{ticker}:60"
    cached_prices = cache.get(price_cache_key)
    
    if cached_prices:
        price_history = cached_prices
    else:
        try:
            price_history = polygon.get_price_history(ticker, days=60)
            cache.set(price_cache_key, price_history)
        except Exception as e:
            logging.error(f"Failed to get prices for {ticker}: {str(e)}")
            continue
    
    # Calculate SMAs (this service!)
    sma_calc = SMACalculator()
    smas = sma_calc.calculate_stock_smas(price_history)
    
    if smas is None:
        logging.info(f"Excluded {ticker}: insufficient price history")
        continue
    
    # Continue with scoring...
    current_price = price_history[-1].close
    score = scorer.calculate_score(
        current_price=current_price,
        sma_20=smas["sma_20"],
        sma_50=smas["sma_50"]
    )
```

## Edge Cases

### Insufficient Data

The calculator gracefully handles insufficient data:

```python
# Less than 50 days of price history
short_history = [StockPrice(...) for _ in range(49)]
result = calculator.calculate_stock_smas(short_history)
# Returns: None
```

### Empty Input

```python
result = calculator.calculate_stock_smas([])
# Returns: None
```

### Invalid Period

```python
sma = calculator.calculate_sma([10.0, 11.0, 12.0], period=0)
# Returns: None

sma = calculator.calculate_sma([10.0, 11.0, 12.0], period=-1)
# Returns: None
```

## Logging

The calculator logs important events:

- **Debug**: Insufficient data for individual SMA calculations
- **Info**: Insufficient price history for stock SMAs (< 50 days)
- **Warning**: Failed calculations despite sufficient data (should never happen)

Example logs:

```
INFO - Insufficient price history: 49 days available, 50 days required for SMA calculations
DEBUG - Insufficient data: 45 prices available, 50 required for SMA calculation
```

## Testing

The service includes comprehensive unit tests:

```bash
# Run all tests
pytest backend/services/test_sma_calculator.py -v

# Run specific test
pytest backend/services/test_sma_calculator.py::TestSMACalculator::test_calculate_sma_basic -v
```

Test coverage includes:
- Basic SMA calculations
- Rounding behavior (2 decimal places)
- Edge cases (empty, insufficient data, invalid periods)
- Integration with StockPrice model
- Large datasets (150+ days)
- Realistic price data

## Performance

- **Time Complexity**: O(n) where n is the period length (20 or 50)
- **Space Complexity**: O(1) - only stores the result
- **Typical Execution**: < 1ms per stock

## Algorithm Details

### Simple Moving Average Formula

```
SMA(n) = (P₁ + P₂ + ... + Pₙ) / n
```

Where:
- P = closing price
- n = period (20 or 50 days)
- Uses the most recent n prices

### Example Calculation

Given prices: [100, 101, 102, 103, 104]
Period: 3

```
SMA(3) = (102 + 103 + 104) / 3 = 103.0
```

The calculation uses the **last 3 prices** (most recent).

## Future Enhancements (Phase 2)

Potential additions for future versions:

- **Exponential Moving Average (EMA)**: Weighted average favoring recent prices
- **Volume-Weighted Average Price (VWAP)**: Price weighted by volume
- **Configurable periods**: Support for custom SMA periods (e.g., 200-day)
- **Performance optimization**: Vectorized calculations using NumPy
- **Caching**: Cache intermediate SMA results for reuse

## Related Components

- **models.py**: Defines `StockPrice` data structure
- **scoring_engine.py**: Uses SMAs to calculate bullish scores
- **polygon_client.py**: Provides price history data
- **cache_manager.py**: Caches price data to improve performance

## Reference

Design Document: `.kiro/specs/bullish-stock-scanner-mvp/design.md`  
Section: "4. SMA Calculator"

Requirements Document: `.kiro/specs/bullish-stock-scanner-mvp/requirements.md`  
Section: "Requirement 4: Simple Moving Average Calculation"
