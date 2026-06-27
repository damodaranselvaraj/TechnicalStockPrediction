"""
Demonstration script for UniverseFilter service.

Shows how the UniverseFilter applies sequential filtering and logs exclusions.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.logging_config import setup_logging
from services.universe_filter import UniverseFilter


def main():
    """Run UniverseFilter demonstration."""
    # Set up logging
    setup_logging(log_level="INFO")
    
    print("=" * 70)
    print("UniverseFilter Demonstration")
    print("=" * 70)
    print()
    
    # Sample stock data representing various market conditions
    sample_stocks = [
        {
            'ticker': 'AAPL',
            'price': 175.43,
            'volume': 52000000,
            'market_cap': 2800000000000
        },
        {
            'ticker': 'GOOGL',
            'price': 142.65,
            'volume': 28000000,
            'market_cap': 1800000000000
        },
        {
            'ticker': 'MSFT',
            'price': 378.91,
            'volume': 25000000,
            'market_cap': 2900000000000
        },
        {
            'ticker': 'TSLA',
            'price': 242.84,
            'volume': 120000000,
            'market_cap': 770000000000
        },
        {
            'ticker': 'PENNY_STOCK',
            'price': 3.25,
            'volume': 500000,
            'market_cap': 75000000
        },
        {
            'ticker': 'LOW_VOLUME',
            'price': 25.50,
            'volume': 45000,
            'market_cap': 500000000
        },
        {
            'ticker': 'SMALL_CAP',
            'price': 18.75,
            'volume': 350000,
            'market_cap': 80000000
        },
        {
            'ticker': 'GOOD_STOCK',
            'price': 52.30,
            'volume': 1200000,
            'market_cap': 5000000000
        },
        {
            'ticker': 'MID_CAP',
            'price': 45.60,
            'volume': 800000,
            'market_cap': 3500000000
        },
    ]
    
    print(f"Starting with {len(sample_stocks)} stocks:")
    for stock in sample_stocks:
        print(f"  {stock['ticker']:15} Price: ${stock['price']:>7.2f}  "
              f"Volume: {stock['volume']:>12,}  "
              f"Market Cap: ${stock['market_cap']:>15,}")
    print()
    
    # Create filter instance
    universe_filter = UniverseFilter()
    
    # Test 1: Default filters
    print("\n" + "=" * 70)
    print("Test 1: Default Filter Criteria")
    print("=" * 70)
    print(f"Min Price: $5.00 | Min Volume: 100,000 | Min Market Cap: $100,000,000")
    print()
    
    result1 = universe_filter.filter(
        sample_stocks,
        min_price=5.0,
        min_volume=100000,
        min_market_cap=100000000
    )
    
    print(f"\nQualifying stocks: {result1}")
    print(f"Count: {len(result1)}")
    
    # Test 2: Stricter criteria
    print("\n" + "=" * 70)
    print("Test 2: Stricter Filter Criteria")
    print("=" * 70)
    print(f"Min Price: $50.00 | Min Volume: 20,000,000 | Min Market Cap: $500,000,000,000")
    print()
    
    result2 = universe_filter.filter(
        sample_stocks,
        min_price=50.0,
        min_volume=20000000,
        min_market_cap=500000000000
    )
    
    print(f"\nQualifying stocks: {result2}")
    print(f"Count: {len(result2)}")
    
    # Test 3: Very lenient criteria
    print("\n" + "=" * 70)
    print("Test 3: Lenient Filter Criteria")
    print("=" * 70)
    print(f"Min Price: $10.00 | Min Volume: 100,000 | Min Market Cap: $50,000,000")
    print()
    
    result3 = universe_filter.filter(
        sample_stocks,
        min_price=10.0,
        min_volume=100000,
        min_market_cap=50000000
    )
    
    print(f"\nQualifying stocks: {result3}")
    print(f"Count: {len(result3)}")
    
    print("\n" + "=" * 70)
    print("Demonstration Complete")
    print("=" * 70)


if __name__ == '__main__':
    main()
