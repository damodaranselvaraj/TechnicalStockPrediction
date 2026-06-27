"""
Simple Moving Average (SMA) Calculator Service

This module provides functionality to calculate Simple Moving Averages for stock
price data. It calculates both 20-day and 50-day SMAs used for technical analysis
in the Bullish Stock Scanner.

**Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5**
"""

from typing import Optional
import logging
from backend.models import StockPrice


logger = logging.getLogger(__name__)


class SMACalculator:
    """
    Calculator for Simple Moving Averages (SMAs).
    
    This class provides methods to calculate moving averages over specified periods
    and handles edge cases like insufficient data gracefully.
    """
    
    def calculate_sma(self, prices: list[float], period: int) -> Optional[float]:
        """
        Calculate Simple Moving Average for a given period.
        
        The SMA is calculated as the arithmetic mean of the most recent N prices,
        where N is the period. If insufficient data is available, returns None.
        
        Args:
            prices: List of closing prices (ordered chronologically, oldest first)
            period: Number of periods to average (e.g., 20 for 20-day SMA)
            
        Returns:
            SMA value rounded to 2 decimal places, or None if insufficient data
            
        Examples:
            >>> calc = SMACalculator()
            >>> calc.calculate_sma([10.0, 11.0, 12.0, 13.0, 14.0], 3)
            13.0
            >>> calc.calculate_sma([10.0, 11.0], 5)
            None
        """
        # Validate inputs
        if not prices:
            logger.debug("Empty price list provided to calculate_sma")
            return None
            
        if period <= 0:
            logger.warning(f"Invalid period {period} provided to calculate_sma")
            return None
        
        # Check if we have enough data
        if len(prices) < period:
            logger.debug(
                f"Insufficient data: {len(prices)} prices available, "
                f"{period} required for SMA calculation"
            )
            return None
        
        # Calculate SMA using the most recent 'period' prices
        recent_prices = prices[-period:]
        sma = sum(recent_prices) / period
        
        # Round to 2 decimal places as per specification
        return round(sma, 2)
    
    def calculate_stock_smas(
        self, 
        price_history: list[StockPrice]
    ) -> Optional[dict[str, float]]:
        """
        Calculate both 20-day and 50-day SMAs for a stock.
        
        This is the primary method used by the scanning workflow. It extracts
        closing prices from StockPrice objects and calculates both required SMAs.
        
        Args:
            price_history: List of StockPrice objects (ordered chronologically)
            
        Returns:
            Dictionary with 'sma_20' and 'sma_50' keys, or None if insufficient
            data (less than 50 days of price history)
            
        Examples:
            >>> calc = SMACalculator()
            >>> prices = [StockPrice(ticker="AAPL", date="2024-01-01", 
            ...                      close=150.0, volume=1000000) for _ in range(60)]
            >>> result = calc.calculate_stock_smas(prices)
            >>> 'sma_20' in result and 'sma_50' in result
            True
        """
        # Validate input
        if not price_history:
            logger.debug("Empty price history provided to calculate_stock_smas")
            return None
        
        # Require at least 50 days for 50-day SMA
        if len(price_history) < 50:
            logger.info(
                f"Insufficient price history: {len(price_history)} days available, "
                f"50 days required for SMA calculations"
            )
            return None
        
        # Extract closing prices from StockPrice objects
        closing_prices = [price.close for price in price_history]
        
        # Calculate both SMAs
        sma_20 = self.calculate_sma(closing_prices, 20)
        sma_50 = self.calculate_sma(closing_prices, 50)
        
        # Both should succeed given we have ≥50 days, but check to be safe
        if sma_20 is None or sma_50 is None:
            logger.warning(
                f"Failed to calculate SMAs despite having {len(price_history)} days"
            )
            return None
        
        return {
            "sma_20": sma_20,
            "sma_50": sma_50
        }
