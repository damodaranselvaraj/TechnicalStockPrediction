"""
Unit tests for the API routes module.

Tests the execute_scan workflow function to ensure proper orchestration
of all service components and correct handling of edge cases.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from backend.api.routes import execute_scan
from backend.models import StockAnalysis, StockPrice


class TestExecuteScan:
    """Test suite for the execute_scan workflow function."""
    
    @patch('backend.api.routes.PolygonClient')
    @patch('backend.api.routes.CacheManager')
    @patch('backend.api.routes.UniverseFilter')
    @patch('backend.api.routes.SMACalculator')
    @patch('backend.api.routes.ScoringEngine')
    @patch('backend.api.routes.ResultRanker')
    def test_execute_scan_full_workflow_with_cache_hit(
        self,
        mock_ranker_class,
        mock_scorer_class,
        mock_sma_calc_class,
        mock_filter_class,
        mock_cache_class,
        mock_polygon_class
    ):
        """Test complete scan workflow with cached data."""
        # Setup mocks
        mock_polygon = Mock()
        mock_cache = Mock()
        mock_filter = Mock()
        mock_sma_calc = Mock()
        mock_scorer = Mock()
        mock_ranker = Mock()
        
        mock_polygon_class.return_value = mock_polygon
        mock_cache_class.return_value = mock_cache
        mock_filter_class.return_value = mock_filter
        mock_sma_calc_class.return_value = mock_sma_calc
        mock_scorer_class.return_value = mock_scorer
        mock_ranker_class.return_value = mock_ranker
        
        # Mock cached ticker list
        cached_tickers = [
            {'ticker': 'AAPL', 'last_price': 175.0, 'volume': 50000000, 'market_cap': 2800000000000},
            {'ticker': 'MSFT', 'last_price': 380.0, 'volume': 25000000, 'market_cap': 2800000000000}
        ]
        mock_cache.get.side_effect = [
            cached_tickers,  # Ticker list cache hit
            [  # AAPL price history cache hit
                {'ticker': 'AAPL', 'date': '2024-01-01', 'close': 170.0, 'volume': 50000000, 'market_cap': None},
                {'ticker': 'AAPL', 'date': '2024-01-02', 'close': 175.0, 'volume': 50000000, 'market_cap': None}
            ] * 30,  # 60 days of data
            [  # MSFT price history cache hit
                {'ticker': 'MSFT', 'date': '2024-01-01', 'close': 375.0, 'volume': 25000000, 'market_cap': None},
                {'ticker': 'MSFT', 'date': '2024-01-02', 'close': 380.0, 'volume': 25000000, 'market_cap': None}
            ] * 30
        ]
        
        # Mock universe filter
        mock_filter.filter.return_value = ['AAPL', 'MSFT']
        
        # Mock SMA calculator
        mock_sma_calc.calculate_stock_smas.side_effect = [
            {'sma_20': 172.0, 'sma_50': 168.0},  # AAPL
            {'sma_20': 377.0, 'sma_50': 372.0}   # MSFT
        ]
        
        # Mock scoring engine
        mock_scorer.calculate_score.side_effect = [100.0, 100.0]
        
        # Mock result ranker
        expected_results = [
            StockAnalysis(ticker='AAPL', current_price=175.0, sma_20=172.0, sma_50=168.0, score=100.0),
            StockAnalysis(ticker='MSFT', current_price=380.0, sma_20=377.0, sma_50=372.0, score=100.0)
        ]
        mock_ranker.rank_and_select.return_value = expected_results
        
        # Execute scan
        results = execute_scan(
            min_price=5.0,
            min_volume=100000,
            min_market_cap=100000000.0,
            top_n=10
        )
        
        # Assertions
        assert len(results) == 2
        assert results[0].ticker == 'AAPL'
        assert results[1].ticker == 'MSFT'
        
        # Verify cache was checked for ticker list
        mock_cache.get.assert_any_call("tickers:stocks")
        
        # Verify universe filter was called
        mock_filter.filter.assert_called_once()
        
        # Verify SMA calculation was called for each ticker
        assert mock_sma_calc.calculate_stock_smas.call_count == 2
        
        # Verify scoring was done for each ticker
        assert mock_scorer.calculate_score.call_count == 2
        
        # Verify ranking was performed
        mock_ranker.rank_and_select.assert_called_once_with(
            [expected_results[0], expected_results[1]],
            top_n=10
        )
    
    @patch('backend.api.routes.PolygonClient')
    @patch('backend.api.routes.CacheManager')
    @patch('backend.api.routes.UniverseFilter')
    @patch('backend.api.routes.SMACalculator')
    @patch('backend.api.routes.ScoringEngine')
    @patch('backend.api.routes.ResultRanker')
    def test_execute_scan_with_cache_miss(
        self,
        mock_ranker_class,
        mock_scorer_class,
        mock_sma_calc_class,
        mock_filter_class,
        mock_cache_class,
        mock_polygon_class
    ):
        """Test scan workflow when cache misses and API calls are needed."""
        # Setup mocks
        mock_polygon = Mock()
        mock_cache = Mock()
        mock_filter = Mock()
        mock_sma_calc = Mock()
        mock_scorer = Mock()
        mock_ranker = Mock()
        
        mock_polygon_class.return_value = mock_polygon
        mock_cache_class.return_value = mock_cache
        mock_filter_class.return_value = mock_filter
        mock_sma_calc_class.return_value = mock_sma_calc
        mock_scorer_class.return_value = mock_scorer
        mock_ranker_class.return_value = mock_ranker
        
        # Mock cache misses
        mock_cache.get.return_value = None
        
        # Mock Polygon API responses
        mock_polygon.get_tickers.return_value = [
            {'ticker': 'AAPL', 'last_price': 175.0, 'volume': 50000000, 'market_cap': 2800000000000}
        ]
        
        price_history = [
            StockPrice(ticker='AAPL', date='2024-01-01', close=170.0, volume=50000000)
            for _ in range(60)
        ]
        mock_polygon.get_price_history.return_value = price_history
        
        # Mock universe filter
        mock_filter.filter.return_value = ['AAPL']
        
        # Mock SMA calculator
        mock_sma_calc.calculate_stock_smas.return_value = {'sma_20': 172.0, 'sma_50': 168.0}
        
        # Mock scoring engine
        mock_scorer.calculate_score.return_value = 100.0
        
        # Mock result ranker
        expected_result = StockAnalysis(
            ticker='AAPL',
            current_price=170.0,
            sma_20=172.0,
            sma_50=168.0,
            score=100.0
        )
        mock_ranker.rank_and_select.return_value = [expected_result]
        
        # Execute scan
        results = execute_scan(
            min_price=5.0,
            min_volume=100000,
            min_market_cap=100000000.0,
            top_n=10
        )
        
        # Assertions
        assert len(results) == 1
        assert results[0].ticker == 'AAPL'
        
        # Verify API was called when cache missed
        mock_polygon.get_tickers.assert_called_once_with(market="stocks", active=True)
        mock_polygon.get_price_history.assert_called_once_with('AAPL', days=60)
        
        # Verify cache.set was called to store fresh data
        assert mock_cache.set.call_count >= 2  # Ticker list + at least one price history
    
    @patch('backend.api.routes.PolygonClient')
    @patch('backend.api.routes.CacheManager')
    @patch('backend.api.routes.UniverseFilter')
    @patch('backend.api.routes.SMACalculator')
    @patch('backend.api.routes.ScoringEngine')
    @patch('backend.api.routes.ResultRanker')
    def test_execute_scan_excludes_stocks_with_insufficient_data(
        self,
        mock_ranker_class,
        mock_scorer_class,
        mock_sma_calc_class,
        mock_filter_class,
        mock_cache_class,
        mock_polygon_class
    ):
        """Test that stocks with insufficient price data are excluded."""
        # Setup mocks
        mock_polygon = Mock()
        mock_cache = Mock()
        mock_filter = Mock()
        mock_sma_calc = Mock()
        mock_scorer = Mock()
        mock_ranker = Mock()
        
        mock_polygon_class.return_value = mock_polygon
        mock_cache_class.return_value = mock_cache
        mock_filter_class.return_value = mock_filter
        mock_sma_calc_class.return_value = mock_sma_calc
        mock_scorer_class.return_value = mock_scorer
        mock_ranker_class.return_value = mock_ranker
        
        # Mock cache miss
        mock_cache.get.return_value = None
        
        # Mock Polygon API
        mock_polygon.get_tickers.return_value = [
            {'ticker': 'GOOD', 'last_price': 100.0, 'volume': 1000000, 'market_cap': 1000000000},
            {'ticker': 'BAD', 'last_price': 50.0, 'volume': 500000, 'market_cap': 500000000}
        ]
        
        good_prices = [StockPrice(ticker='GOOD', date='2024-01-01', close=100.0, volume=1000000) for _ in range(60)]
        bad_prices = [StockPrice(ticker='BAD', date='2024-01-01', close=50.0, volume=500000) for _ in range(20)]  # Only 20 days
        
        mock_polygon.get_price_history.side_effect = [good_prices, bad_prices]
        
        # Mock universe filter
        mock_filter.filter.return_value = ['GOOD', 'BAD']
        
        # Mock SMA calculator - returns None for insufficient data
        mock_sma_calc.calculate_stock_smas.side_effect = [
            {'sma_20': 98.0, 'sma_50': 95.0},  # GOOD has enough data
            None  # BAD has insufficient data
        ]
        
        # Mock scoring engine
        mock_scorer.calculate_score.return_value = 66.67
        
        # Mock result ranker
        expected_result = StockAnalysis(
            ticker='GOOD',
            current_price=100.0,
            sma_20=98.0,
            sma_50=95.0,
            score=66.67
        )
        mock_ranker.rank_and_select.return_value = [expected_result]
        
        # Execute scan
        results = execute_scan(
            min_price=5.0,
            min_volume=100000,
            min_market_cap=100000000.0,
            top_n=10
        )
        
        # Assertions
        assert len(results) == 1
        assert results[0].ticker == 'GOOD'
        
        # Verify both stocks were attempted but only one succeeded
        assert mock_sma_calc.calculate_stock_smas.call_count == 2
        assert mock_scorer.calculate_score.call_count == 1  # Only called for GOOD
    
    @patch('backend.api.routes.PolygonClient')
    @patch('backend.api.routes.CacheManager')
    @patch('backend.api.routes.UniverseFilter')
    @patch('backend.api.routes.SMACalculator')
    @patch('backend.api.routes.ScoringEngine')
    @patch('backend.api.routes.ResultRanker')
    def test_execute_scan_handles_empty_results(
        self,
        mock_ranker_class,
        mock_scorer_class,
        mock_sma_calc_class,
        mock_filter_class,
        mock_cache_class,
        mock_polygon_class
    ):
        """Test scan workflow when no stocks meet criteria."""
        # Setup mocks
        mock_polygon = Mock()
        mock_cache = Mock()
        mock_filter = Mock()
        mock_sma_calc = Mock()
        mock_scorer = Mock()
        mock_ranker = Mock()
        
        mock_polygon_class.return_value = mock_polygon
        mock_cache_class.return_value = mock_cache
        mock_filter_class.return_value = mock_filter
        mock_sma_calc_class.return_value = mock_sma_calc
        mock_scorer_class.return_value = mock_scorer
        mock_ranker_class.return_value = mock_ranker
        
        # Mock cache miss
        mock_cache.get.return_value = None
        
        # Mock Polygon API
        mock_polygon.get_tickers.return_value = [
            {'ticker': 'PENNY', 'last_price': 2.0, 'volume': 10000, 'market_cap': 5000000}
        ]
        
        # Mock universe filter - no stocks qualify
        mock_filter.filter.return_value = []
        
        # Mock result ranker - empty results
        mock_ranker.rank_and_select.return_value = []
        
        # Execute scan
        results = execute_scan(
            min_price=5.0,
            min_volume=100000,
            min_market_cap=100000000.0,
            top_n=10
        )
        
        # Assertions
        assert len(results) == 0
        
        # Verify filter was called
        mock_filter.filter.assert_called_once()
        
        # Verify SMA calculation and scoring were NOT called (no qualifying stocks)
        mock_sma_calc.calculate_stock_smas.assert_not_called()
        mock_scorer.calculate_score.assert_not_called()
        
        # Verify ranker was still called (with empty list)
        mock_ranker.rank_and_select.assert_called_once_with([], top_n=10)
    
    @patch('backend.api.routes.PolygonClient')
    @patch('backend.api.routes.CacheManager')
    @patch('backend.api.routes.UniverseFilter')
    @patch('backend.api.routes.SMACalculator')
    @patch('backend.api.routes.ScoringEngine')
    @patch('backend.api.routes.ResultRanker')
    def test_execute_scan_continues_on_individual_stock_error(
        self,
        mock_ranker_class,
        mock_scorer_class,
        mock_sma_calc_class,
        mock_filter_class,
        mock_cache_class,
        mock_polygon_class
    ):
        """Test that scan continues when individual stock analysis fails."""
        # Setup mocks
        mock_polygon = Mock()
        mock_cache = Mock()
        mock_filter = Mock()
        mock_sma_calc = Mock()
        mock_scorer = Mock()
        mock_ranker = Mock()
        
        mock_polygon_class.return_value = mock_polygon
        mock_cache_class.return_value = mock_cache
        mock_filter_class.return_value = mock_filter
        mock_sma_calc_class.return_value = mock_sma_calc
        mock_scorer_class.return_value = mock_scorer
        mock_ranker_class.return_value = mock_ranker
        
        # Mock cache miss
        mock_cache.get.return_value = None
        
        # Mock Polygon API
        mock_polygon.get_tickers.return_value = [
            {'ticker': 'ERROR', 'last_price': 100.0, 'volume': 1000000, 'market_cap': 1000000000},
            {'ticker': 'SUCCESS', 'last_price': 50.0, 'volume': 500000, 'market_cap': 500000000}
        ]
        
        # Mock price history - first call raises exception, second succeeds
        success_prices = [StockPrice(ticker='SUCCESS', date='2024-01-01', close=50.0, volume=500000) for _ in range(60)]
        mock_polygon.get_price_history.side_effect = [
            Exception("API error"),
            success_prices
        ]
        
        # Mock universe filter
        mock_filter.filter.return_value = ['ERROR', 'SUCCESS']
        
        # Mock SMA calculator
        mock_sma_calc.calculate_stock_smas.return_value = {'sma_20': 48.0, 'sma_50': 45.0}
        
        # Mock scoring engine
        mock_scorer.calculate_score.return_value = 100.0
        
        # Mock result ranker
        expected_result = StockAnalysis(
            ticker='SUCCESS',
            current_price=50.0,
            sma_20=48.0,
            sma_50=45.0,
            score=100.0
        )
        mock_ranker.rank_and_select.return_value = [expected_result]
        
        # Execute scan - should not raise exception
        results = execute_scan(
            min_price=5.0,
            min_volume=100000,
            min_market_cap=100000000.0,
            top_n=10
        )
        
        # Assertions
        assert len(results) == 1
        assert results[0].ticker == 'SUCCESS'
        
        # Verify both stocks were attempted
        assert mock_polygon.get_price_history.call_count == 2
        
        # Verify only one succeeded
        assert mock_sma_calc.calculate_stock_smas.call_count == 1
        assert mock_scorer.calculate_score.call_count == 1
