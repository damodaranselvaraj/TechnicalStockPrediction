"""
Pydantic data models for the Bullish Stock Scanner.

This module defines the data structures used throughout the application for
API requests/responses, internal data processing, and caching.
"""

from typing import Optional, Union, List, Dict, Any
from pydantic import BaseModel, Field, field_validator


class StockPrice(BaseModel):
    """
    Represents a single day's price data for a stock.
    
    Attributes:
        ticker: Stock ticker symbol (e.g., "AAPL")
        date: Trading date in ISO format (e.g., "2024-01-15")
        close: Closing price for the day
        volume: Number of shares traded
        market_cap: Market capitalization in dollars (optional)
    """
    ticker: str
    date: str
    close: float
    volume: int
    market_cap: Optional[float] = None
    
    @field_validator('volume', mode='before')
    @classmethod
    def convert_volume_to_int(cls, v):
        """Convert float volumes to integers (handles weighted averages from API)."""
        if isinstance(v, float):
            return int(v)
        return v


class StockAnalysis(BaseModel):
    """
    Analysis results for a single stock including technical indicators and score.
    
    Attributes:
        ticker: Stock ticker symbol
        current_price: Most recent closing price
        sma_20: 20-day Simple Moving Average
        sma_50: 50-day Simple Moving Average
        score: Bullish score on 0-100 scale
    """
    ticker: str
    current_price: float
    sma_20: float
    sma_50: float
    score: float


class ScanRequest(BaseModel):
    """
    Request parameters for stock scanning.
    
    Attributes:
        min_price: Minimum stock price filter (default: $5.00)
        min_volume: Minimum average daily volume filter (default: 100,000 shares)
        min_market_cap: Minimum market capitalization filter (default: $100M)
        top_n: Number of top-ranked results to return (default: 10)
    """
    min_price: float = Field(default=5.0, gt=0, description="Minimum stock price in dollars")
    min_volume: int = Field(default=100000, gt=0, description="Minimum average daily volume")
    min_market_cap: float = Field(default=100000000.0, gt=0, description="Minimum market cap in dollars")
    top_n: int = Field(default=10, gt=0, le=100, description="Number of top results to return")


class ScanResponse(BaseModel):
    """
    Response containing scan results and metadata.
    
    Attributes:
        results: List of analyzed stocks sorted by score (descending)
        scan_time: ISO timestamp when the scan was executed
        stocks_analyzed: Total number of stocks analyzed
        message: Optional informational message (e.g., "No stocks met criteria")
    """
    results: list[StockAnalysis]
    scan_time: str
    stocks_analyzed: int
    message: Optional[str] = None


class CacheEntry(BaseModel):
    """
    Cache entry structure for file-based caching.
    
    Attributes:
        timestamp: Unix timestamp when the data was cached
        data: Arbitrary data from API response (dict or list)
    """
    timestamp: float
    data: Union[Dict[str, Any], List[Any]]  # Flexible structure for different API responses (dict or list)
