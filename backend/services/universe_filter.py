"""
Universe Filter service for the Bullish Stock Scanner.

This module filters stocks based on price, volume, and market capitalization
criteria to create a tradable universe of liquid stocks.

Requirement References: 3.1, 3.2, 3.3, 3.4, 3.5
"""

import logging
from typing import List

# Get logger for this module
logger = logging.getLogger(__name__)


class UniverseFilter:
    """
    Filters stocks based on price, volume, and market cap criteria.
    
    The filter applies criteria sequentially and logs the number of stocks
    excluded by each filter for transparency and debugging.
    """
    
    def filter(
        self,
        stocks: List[dict],
        min_price: float = 5.0,
        min_volume: int = 100000,
        min_market_cap: float = 100000000.0
    ) -> List[str]:
        """
        Filter stocks and return list of qualifying tickers.
        
        Applies filters sequentially in the following order:
        1. Minimum price filter
        2. Minimum volume filter
        3. Minimum market cap filter
        
        Args:
            stocks: List of stock dictionaries with 'ticker', 'price', 'volume', 
                   and 'market_cap' keys
            min_price: Minimum stock price threshold (default: $5.00)
            min_volume: Minimum average daily volume threshold (default: 100,000 shares)
            min_market_cap: Minimum market capitalization threshold (default: $100,000,000)
        
        Returns:
            List of ticker symbols that meet all filter criteria
        
        Example:
            >>> filter = UniverseFilter()
            >>> stocks = [
            ...     {'ticker': 'AAPL', 'price': 175.0, 'volume': 50000000, 'market_cap': 2800000000000},
            ...     {'ticker': 'PENNY', 'price': 2.0, 'volume': 50000, 'market_cap': 10000000}
            ... ]
            >>> qualifying = filter.filter(stocks, min_price=5.0, min_volume=100000)
            >>> print(qualifying)
            ['AAPL']
        """
        initial_count = len(stocks)
        logger.info(f"Starting universe filter with {initial_count} stocks")
        logger.info(f"Filter criteria: price>=${min_price}, volume>=${min_volume}, market_cap>=${min_market_cap}")
        
        # Filter 1: Minimum price
        price_filtered = [s for s in stocks if s.get('price', 0) >= min_price]
        price_excluded = initial_count - len(price_filtered)
        logger.info(f"Price filter (>=${min_price}): {price_excluded} stocks excluded, {len(price_filtered)} remaining")
        
        # Filter 2: Minimum volume
        volume_filtered = [s for s in price_filtered if s.get('volume', 0) >= min_volume]
        volume_excluded = len(price_filtered) - len(volume_filtered)
        logger.info(f"Volume filter (>=${min_volume}): {volume_excluded} stocks excluded, {len(volume_filtered)} remaining")
        
        # Filter 3: Minimum market cap
        market_cap_filtered = [s for s in volume_filtered if s.get('market_cap', 0) >= min_market_cap]
        market_cap_excluded = len(volume_filtered) - len(market_cap_filtered)
        logger.info(f"Market cap filter (>=${min_market_cap}): {market_cap_excluded} stocks excluded, {len(market_cap_filtered)} remaining")
        
        # Extract ticker symbols from qualifying stocks
        qualifying_tickers = [stock['ticker'] for stock in market_cap_filtered]
        
        # Log final summary
        total_excluded = initial_count - len(qualifying_tickers)
        logger.info(f"Universe filter complete: {len(qualifying_tickers)} stocks qualify, {total_excluded} total excluded")
        
        return qualifying_tickers
