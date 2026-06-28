"""
Polygon.io / Massive REST API client for stock data retrieval.

This module handles communication with the Massive REST API (formerly Polygon.io)
including authentication, rate limiting, error handling, and retry logic.

Requirement References: 1.1, 1.2, 1.3, 1.4, 1.5
"""

import logging
import time
from typing import Optional, List, Dict, Any
import requests
from datetime import datetime, timedelta

from backend.utils.rate_limiter import RateLimiter
from backend.models import StockPrice


logger = logging.getLogger(__name__)


class PolygonClient:
    """
    Client for interacting with the Massive REST API (formerly Polygon.io).
    
    Handles authentication, rate limiting, error handling, and retry logic
    for retrieving ticker lists and price history data.
    
    Attributes:
        api_token: Authentication token for API requests
        rate_limiter: RateLimiter instance to enforce request throttling
        base_url: Base URL for the API (https://api.massive.com)
        max_retries: Maximum number of retry attempts for failed requests
        retry_delay: Initial delay in seconds for exponential backoff
    
    Example:
        >>> client = PolygonClient(api_token="your_token_here", rate_limit_per_minute=5)
        >>> tickers = client.get_tickers(market="stocks")
        >>> prices = client.get_price_history(ticker="AAPL", days=60)
    """
    
    def __init__(
        self,
        api_token: str,
        rate_limit_per_minute: int = 5,
        base_url: str = "https://api.massive.com"
    ):
        """
        Initialize the Polygon client with authentication and rate limiting.
        
        Args:
            api_token: API authentication token from Polygon.io/Massive
            rate_limit_per_minute: Maximum requests per minute (default: 5 for paid tier)
            base_url: Base URL for the API (default: https://api.massive.com)
        
        Raises:
            ValueError: If api_token is empty or None
        """
        if not api_token:
            raise ValueError("API token is required")
        
        self.api_token = api_token
        self.rate_limiter = RateLimiter(requests_per_minute=rate_limit_per_minute)
        self.base_url = base_url.rstrip('/')
        self.max_retries = 3
        self.retry_delay = 1.0  # Initial delay in seconds
        
        logger.info(
            f"Initialized PolygonClient with base_url={self.base_url}, "
            f"rate_limit={rate_limit_per_minute}/min"
        )
    
    def get_tickers(
        self,
        market: str = "stocks",
        active: bool = True,
        limit: int = 1000
    ) -> List[Dict[str, Any]]:
        """
        Retrieve list of tickers from Polygon.io API.
        
        Fetches ticker metadata including symbol, name, market cap, and pricing info.
        Results are paginated and this method handles fetching all pages.
        
        Args:
            market: Market type to filter (default: "stocks")
            active: Filter for active tickers only (default: True)
            limit: Number of results per page (default: 1000, max per API)
        
        Returns:
            List of ticker dictionaries with metadata
        
        Raises:
            requests.exceptions.RequestException: If API request fails after retries
        
        Requirement References: 1.2
        """
        logger.info(f"Fetching ticker list for market={market}, active={active}")
        start_time = time.time()
        
        url = f"{self.base_url}/v3/reference/tickers"
        params = {
            "market": market,
            "active": str(active).lower(),
            "limit": limit
        }
        
        all_tickers = []
        next_url = None
        page_count = 0
        
        try:
            while True:
                page_count += 1
                
                # Use next_url if available (pagination), otherwise use base params
                if next_url:
                    response_data = self._make_request(next_url, params={})
                else:
                    response_data = self._make_request(url, params=params)
                
                # Extract results
                results = response_data.get("results", [])
                all_tickers.extend(results)
                
                logger.debug(f"Page {page_count}: Retrieved {len(results)} tickers")
                
                # Check for pagination
                next_url = response_data.get("next_url")
                if not next_url:
                    break
            
            duration = time.time() - start_time
            logger.info(
                f"Successfully retrieved {len(all_tickers)} tickers "
                f"in {duration:.2f}s ({page_count} pages)"
            )
            
            return all_tickers
            
        except Exception as e:
            logger.error(f"Failed to retrieve tickers: {str(e)}")
            raise
    
    def get_price_history(
        self,
        ticker: str,
        days: int = 60,
        timespan: str = "day",
        adjusted: bool = True
    ) -> List[StockPrice]:
        """
        Retrieve price history for a specific ticker.
        
        Fetches daily OHLCV bars for the specified number of days.
        Data is adjusted for splits and dividends by default.
        
        Args:
            ticker: Stock ticker symbol (e.g., "AAPL")
            days: Number of days of history to retrieve (default: 60)
            timespan: Bar timespan - "day", "week", "month" (default: "day")
            adjusted: Whether to adjust for splits/dividends (default: True)
        
        Returns:
            List of StockPrice objects sorted by date (oldest to newest)
        
        Raises:
            requests.exceptions.RequestException: If API request fails after retries
            ValueError: If ticker is empty or invalid
        
        Requirement References: 1.3
        """
        if not ticker:
            raise ValueError("Ticker symbol is required")
        
        ticker = ticker.upper()
        logger.info(f"Fetching {days} days of price history for {ticker}")
        start_time = time.time()
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Format dates for API (YYYY-MM-DD)
        from_date = start_date.strftime("%Y-%m-%d")
        to_date = end_date.strftime("%Y-%m-%d")
        
        # Build URL for aggregates endpoint
        url = f"{self.base_url}/v2/aggs/ticker/{ticker}/range/1/{timespan}/{from_date}/{to_date}"
        params = {
            "adjusted": str(adjusted).lower(),
            "sort": "asc",  # Oldest to newest
            "limit": 50000  # Maximum allowed by API
        }
        
        try:
            response_data = self._make_request(url, params=params)
            
            # Extract results
            results = response_data.get("results", [])
            
            if not results:
                logger.warning(f"No price data returned for {ticker}")
                return []
            
            # Convert to StockPrice objects
            price_history = []
            for bar in results:
                # Convert timestamp (milliseconds) to date string
                timestamp_ms = bar.get("t")
                if timestamp_ms:
                    date_obj = datetime.fromtimestamp(timestamp_ms / 1000)
                    date_str = date_obj.strftime("%Y-%m-%d")
                else:
                    logger.warning(f"Missing timestamp for bar in {ticker}")
                    continue
                
                stock_price = StockPrice(
                    ticker=ticker,
                    date=date_str,
                    close=bar.get("c", 0.0),
                    volume=bar.get("v", 0),
                    market_cap=None  # Not provided in aggregates endpoint
                )
                price_history.append(stock_price)
            
            duration = time.time() - start_time
            logger.info(
                f"Successfully retrieved {len(price_history)} bars for {ticker} "
                f"in {duration:.2f}s"
            )
            
            return price_history
            
        except Exception as e:
            logger.error(f"Failed to retrieve price history for {ticker}: {str(e)}")
            raise
    
    def get_ticker_details(self, ticker: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve detailed information for a specific ticker including market cap.
        
        Fetches ticker metadata from the reference endpoint including:
        - Market capitalization
        - Shares outstanding
        - Company description, industry, sector
        - Exchange information
        
        Args:
            ticker: Stock ticker symbol (e.g., "AAPL")
        
        Returns:
            Dictionary with ticker details, or None if ticker not found
        
        Raises:
            requests.exceptions.RequestException: If API request fails after retries
            ValueError: If ticker is empty or invalid
        
        Example:
            >>> details = client.get_ticker_details("AAPL")
            >>> market_cap = details.get("market_cap")
        """
        if not ticker:
            raise ValueError("Ticker symbol is required")
        
        ticker = ticker.upper()
        logger.debug(f"Fetching ticker details for {ticker}")
        start_time = time.time()
        
        # Build URL for ticker details endpoint
        url = f"{self.base_url}/v3/reference/tickers/{ticker}"
        params = {}
        
        try:
            response_data = self._make_request(url, params=params)
            
            # Extract results
            results = response_data.get("results")
            
            if not results:
                logger.warning(f"No details returned for {ticker}")
                return None
            
            duration = time.time() - start_time
            logger.debug(
                f"Successfully retrieved details for {ticker} in {duration:.2f}s"
            )
            
            return results
            
        except requests.exceptions.RequestException as e:
            # If ticker not found (404), return None instead of raising
            if hasattr(e, 'response') and e.response.status_code == 404:
                logger.warning(f"Ticker {ticker} not found in API")
                return None
            logger.error(f"Failed to retrieve details for {ticker}: {str(e)}")
            raise
    
    def _make_request(
        self,
        url: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make authenticated API request with error handling and retry logic.
        
        Implements exponential backoff for transient failures and rate limit errors.
        Enforces rate limiting before making requests.
        
        Args:
            url: Full URL or endpoint path to request
            params: Query parameters to include (API token added automatically)
        
        Returns:
            Parsed JSON response as dictionary
        
        Raises:
            requests.exceptions.RequestException: If request fails after all retries
            ValueError: If response JSON is invalid
        
        Requirement References: 1.1, 1.4, 1.5
        """
        if params is None:
            params = {}
        
        # Add authentication token to params
        params["apiKey"] = self.api_token
        
        last_exception = None
        
        for attempt in range(self.max_retries):
            try:
                # Wait if needed to respect rate limit
                self.rate_limiter.wait_if_needed()
                
                # Log request
                logger.debug(f"Request attempt {attempt + 1}/{self.max_retries}: {url}")
                
                # Make request with timeout
                response = requests.get(
                    url,
                    params=params,
                    timeout=30
                )
                
                # Handle HTTP error codes
                if response.status_code == 429:
                    # Rate limit exceeded - exponential backoff
                    retry_delay = self.retry_delay * (2 ** attempt)
                    logger.warning(
                        f"Rate limit exceeded (429), retrying in {retry_delay:.2f}s "
                        f"(attempt {attempt + 1}/{self.max_retries})"
                    )
                    time.sleep(retry_delay)
                    continue
                
                elif response.status_code == 401:
                    # Authentication failed - don't retry
                    logger.error("Authentication failed (401): Invalid API token")
                    response.raise_for_status()
                
                elif response.status_code == 404:
                    # Not found - don't retry
                    logger.error(f"Resource not found (404): {url}")
                    response.raise_for_status()
                
                elif response.status_code >= 500:
                    # Server error - retry with backoff
                    retry_delay = self.retry_delay * (2 ** attempt)
                    logger.warning(
                        f"Server error ({response.status_code}), retrying in {retry_delay:.2f}s "
                        f"(attempt {attempt + 1}/{self.max_retries})"
                    )
                    time.sleep(retry_delay)
                    continue
                
                elif response.status_code >= 400:
                    # Other client error - don't retry
                    logger.error(f"Client error ({response.status_code}): {response.text}")
                    response.raise_for_status()
                
                # Success - parse and return JSON
                response.raise_for_status()
                
                try:
                    data = response.json()
                    
                    # Check for API-level error status
                    status = data.get("status")
                    if status == "ERROR":
                        error_msg = data.get("error", "Unknown API error")
                        logger.error(f"API returned error status: {error_msg}")
                        raise ValueError(f"API error: {error_msg}")
                    
                    return data
                    
                except ValueError as e:
                    logger.error(f"Failed to parse JSON response: {str(e)}")
                    raise
            
            except requests.exceptions.Timeout as e:
                last_exception = e
                retry_delay = self.retry_delay * (2 ** attempt)
                logger.warning(
                    f"Request timeout, retrying in {retry_delay:.2f}s "
                    f"(attempt {attempt + 1}/{self.max_retries})"
                )
                time.sleep(retry_delay)
                continue
            
            except requests.exceptions.ConnectionError as e:
                last_exception = e
                retry_delay = self.retry_delay * (2 ** attempt)
                logger.warning(
                    f"Connection error, retrying in {retry_delay:.2f}s "
                    f"(attempt {attempt + 1}/{self.max_retries}): {str(e)}"
                )
                time.sleep(retry_delay)
                continue
            
            except requests.exceptions.RequestException as e:
                # Other request exceptions - log and re-raise
                logger.error(f"Request failed: {str(e)}")
                raise
        
        # All retries exhausted
        error_msg = f"Request failed after {self.max_retries} attempts"
        if last_exception:
            error_msg += f": {str(last_exception)}"
        logger.error(error_msg)
        raise requests.exceptions.RequestException(error_msg)
