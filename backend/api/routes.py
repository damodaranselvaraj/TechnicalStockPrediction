"""
API Routes for the Bullish Stock Scanner.

This module defines the REST API endpoints and orchestrates the scan workflow
by coordinating all service components: PolygonClient, CacheManager, UniverseFilter,
SMACalculator, ScoringEngine, and ResultRanker.

Requirement References: 1.2, 1.3, 2.1, 2.2, 3.5, 4.4, 5.4, 6.4
"""

import logging
from datetime import datetime
from typing import List

from backend.config import settings
from backend.models import StockAnalysis, StockPrice
from backend.services.polygon_client import PolygonClient
from backend.services.cache_manager import CacheManager
from backend.services.universe_filter import UniverseFilter
from backend.services.sma_calculator import SMACalculator
from backend.services.scoring_engine import ScoringEngine
from backend.services.result_ranker import ResultRanker

logger = logging.getLogger(__name__)


def execute_scan(
    min_price: float,
    min_volume: int,
    min_market_cap: float,
    top_n: int,
    max_stocks: int = 100
) -> List[StockAnalysis]:
    """
    Execute complete stock scan workflow and return top bullish stocks.
    
    This function orchestrates all components of the scanning system:
    1. Get ticker list from Polygon.io (with caching)
    2. Apply universe filters (price, volume, market cap)
    3. For each qualifying ticker:
       - Get price history (with caching)
       - Calculate SMAs
       - Calculate bullish score
       - Exclude stocks with insufficient data
    4. Rank results and select top N
    
    Args:
        min_price: Minimum stock price filter (e.g., 5.0 for $5)
        min_volume: Minimum average daily volume filter (e.g., 100000 shares)
        min_market_cap: Minimum market capitalization filter (e.g., 100000000.0 for $100M)
        top_n: Number of top-ranked results to return (e.g., 10)
        max_stocks: Maximum number of stocks to scan (default: 100, limits scan time)
    
    Returns:
        List of StockAnalysis objects sorted by score (descending), limited to top_n
    
    Raises:
        Exception: If critical errors occur (API failures, configuration issues)
    
    Requirement References:
        - 1.2: Retrieve ticker lists from Polygon.io
        - 1.3: Retrieve price history for tickers
        - 2.1: Store API responses in cache
        - 2.2: Check cache before making API calls
        - 3.5: Return list of qualifying tickers
        - 4.4: Exclude stocks with insufficient data
        - 5.4: Calculate total score for each stock
        - 6.4: Include all required fields in results
    """
    logger.info(
        f"Starting scan: min_price=${min_price}, min_volume={min_volume}, "
        f"min_market_cap=${min_market_cap}, top_n={top_n}, max_stocks={max_stocks}"
    )
    workflow_start = datetime.now()
    
    # Initialize all service components
    logger.info("Initializing service components")
    polygon = PolygonClient(
        api_token=settings.polygon_token,
        rate_limit_per_minute=settings.rate_limit_per_minute
    )
    cache = CacheManager(
        cache_dir=settings.cache_dir,
        ttl_hours=settings.cache_ttl_hours
    )
    universe_filter = UniverseFilter()
    sma_calc = SMACalculator()
    scorer = ScoringEngine()
    ranker = ResultRanker()
    
    # Step 1: Get ticker list (with caching)
    logger.info("Step 1: Retrieving ticker list")
    step_start = datetime.now()
    
    cache_key = "tickers:stocks"
    cached_tickers = cache.get(cache_key)
    
    if cached_tickers:
        logger.info("Using cached ticker list")
        tickers_data = cached_tickers
    else:
        logger.info("Fetching fresh ticker list from Polygon.io API")
        tickers_data = polygon.get_tickers(market="stocks", active=True)
        cache.set(cache_key, tickers_data)
        logger.info(f"Cached {len(tickers_data)} tickers")
    
    step_duration = (datetime.now() - step_start).total_seconds()
    logger.info(f"Step 1 complete: {len(tickers_data)} tickers retrieved in {step_duration:.2f}s")
    
    # Step 2: Extract ticker symbols for analysis
    # Note: The ticker list endpoint doesn't include price/volume/market_cap data
    # We'll apply filters during Step 3 as we fetch price history for each ticker
    logger.info("Step 2: Extracting ticker symbols")
    step_start = datetime.now()
    
    # Extract just ticker symbols from the response
    # Filter only common stocks (type='CS') to exclude ETFs, mutual funds, etc.
    qualifying_tickers = [
        ticker_info.get('ticker', '') 
        for ticker_info in tickers_data 
        if ticker_info.get('type') == 'CS' and ticker_info.get('ticker')
    ]
    
    # Limit to max_stocks to control scan time
    if len(qualifying_tickers) > max_stocks:
        logger.info(f"Limiting scan to first {max_stocks} tickers (out of {len(qualifying_tickers)} total)")
        qualifying_tickers = qualifying_tickers[:max_stocks]
    
    step_duration = (datetime.now() - step_start).total_seconds()
    logger.info(
        f"Step 2 complete: {len(qualifying_tickers)} stocks selected for analysis "
        f"(from {len(tickers_data)} total tickers in {step_duration:.2f}s)"
    )
    
    # Step 3: Analyze each ticker and apply filters
    logger.info("Step 3: Analyzing stocks and applying filters")
    step_start = datetime.now()
    
    analyses = []
    excluded_count = 0
    excluded_reasons = {
        'no_price_history': 0,
        'insufficient_history': 0,
        'price_too_low': 0,
        'volume_too_low': 0,
        'market_cap_too_low': 0,
        'api_error': 0
    }
    
    for idx, ticker in enumerate(qualifying_tickers, 1):
        try:
            # Progress logging every 100 stocks
            if idx % 100 == 0:
                logger.info(f"Progress: Analyzing stock {idx}/{len(qualifying_tickers)}")
            
            # Get price history (with caching)
            price_cache_key = f"prices:{ticker}:60"
            cached_prices = cache.get(price_cache_key)
            
            if cached_prices:
                logger.debug(f"Using cached price history for {ticker}")
                # Reconstruct StockPrice objects from cached data
                price_history = [StockPrice(**price_data) for price_data in cached_prices]
            else:
                logger.debug(f"Fetching fresh price history for {ticker}")
                price_history = polygon.get_price_history(ticker, days=60)
                
                # Cache as serializable dicts
                if price_history:
                    cache.set(price_cache_key, [p.model_dump() for p in price_history])
            
            # Check if we got any price data
            if not price_history:
                logger.debug(f"Excluded {ticker}: No price history available")
                excluded_count += 1
                excluded_reasons['no_price_history'] += 1
                continue
            
            # Get current price (most recent closing price)
            current_price = price_history[-1].close
            
            # Apply price filter
            if current_price < min_price:
                logger.debug(f"Excluded {ticker}: Price ${current_price:.2f} < ${min_price}")
                excluded_count += 1
                excluded_reasons['price_too_low'] += 1
                continue
            
            # Calculate average volume from recent bars (last 20 days)
            recent_bars = price_history[-20:] if len(price_history) >= 20 else price_history
            avg_volume = sum(bar.volume for bar in recent_bars) / len(recent_bars) if recent_bars else 0
            
            # Apply volume filter
            if avg_volume < min_volume:
                logger.debug(f"Excluded {ticker}: Avg volume {avg_volume:.0f} < {min_volume}")
                excluded_count += 1
                excluded_reasons['volume_too_low'] += 1
                continue
            
            # Get market cap from ticker details (with caching)
            market_cap = None
            if min_market_cap > 0:  # Only fetch if filter is active
                details_cache_key = f"details:{ticker}"
                cached_details = cache.get(details_cache_key)
                
                if cached_details:
                    logger.debug(f"Using cached ticker details for {ticker}")
                    ticker_details = cached_details
                else:
                    logger.debug(f"Fetching fresh ticker details for {ticker}")
                    ticker_details = polygon.get_ticker_details(ticker)
                    
                    # Cache the details (valid for 24 hours)
                    if ticker_details:
                        cache.set(details_cache_key, ticker_details)
                
                # Extract market cap from details
                if ticker_details:
                    market_cap = ticker_details.get('market_cap')
                
                # Apply market cap filter
                if market_cap is None or market_cap < min_market_cap:
                    logger.debug(
                        f"Excluded {ticker}: Market cap "
                        f"${market_cap if market_cap else 'N/A'} < ${min_market_cap}"
                    )
                    excluded_count += 1
                    excluded_reasons['market_cap_too_low'] = excluded_reasons.get('market_cap_too_low', 0) + 1
                    continue
            
            # Calculate SMAs
            smas = sma_calc.calculate_stock_smas(price_history)
            if smas is None:
                logger.debug(f"Excluded {ticker}: Insufficient price history for SMA calculation")
                excluded_count += 1
                excluded_reasons['insufficient_history'] += 1
                continue
            
            # Calculate bullish score
            score = scorer.calculate_score(
                current_price=current_price,
                sma_20=smas["sma_20"],
                sma_50=smas["sma_50"]
            )
            
            # Create analysis object
            analysis = StockAnalysis(
                ticker=ticker,
                current_price=current_price,
                sma_20=smas["sma_20"],
                sma_50=smas["sma_50"],
                score=score
            )
            analyses.append(analysis)
            
            logger.debug(
                f"{ticker}: price=${current_price:.2f}, vol={avg_volume:.0f}, "
                f"mkt_cap=${market_cap if market_cap else 'N/A'}, "
                f"sma_20=${smas['sma_20']:.2f}, sma_50=${smas['sma_50']:.2f}, score={score:.2f}"
            )
            
        except Exception as e:
            logger.error(f"Error analyzing {ticker}: {str(e)}")
            excluded_count += 1
            excluded_reasons['api_error'] += 1
            continue
    
    step_duration = (datetime.now() - step_start).total_seconds()
    logger.info(
        f"Step 3 complete: {len(analyses)} stocks passed all filters, {excluded_count} excluded "
        f"in {step_duration:.2f}s"
    )
    logger.info(
        f"Exclusion breakdown: no_price_history={excluded_reasons['no_price_history']}, "
        f"price_too_low={excluded_reasons['price_too_low']}, "
        f"volume_too_low={excluded_reasons['volume_too_low']}, "
        f"market_cap_too_low={excluded_reasons['market_cap_too_low']}, "
        f"insufficient_history={excluded_reasons['insufficient_history']}, "
        f"api_error={excluded_reasons['api_error']}"
    )
    
    # Step 4: Rank and select top N stocks
    logger.info("Step 4: Ranking and selecting top results")
    step_start = datetime.now()
    
    top_stocks = ranker.rank_and_select(analyses, top_n=top_n)
    
    step_duration = (datetime.now() - step_start).total_seconds()
    logger.info(f"Step 4 complete: Top {len(top_stocks)} stocks selected in {step_duration:.2f}s")
    
    # Log workflow summary
    workflow_duration = (datetime.now() - workflow_start).total_seconds()
    logger.info(
        f"Scan workflow complete: {len(top_stocks)} results returned in {workflow_duration:.2f}s "
        f"(analyzed {len(analyses)}, excluded {excluded_count})"
    )
    
    # Log top results for debugging
    if top_stocks:
        logger.info("Top 3 results:")
        for i, stock in enumerate(top_stocks[:3], 1):
            logger.info(
                f"  {i}. {stock.ticker}: score={stock.score:.2f}, "
                f"price=${stock.current_price:.2f}"
            )
    else:
        logger.warning("No stocks met the specified criteria")
    
    return top_stocks
