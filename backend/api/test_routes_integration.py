"""
Integration tests for the scan workflow.

These tests verify the execute_scan function with more realistic scenarios
and data to ensure the workflow functions correctly end-to-end.
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime, timedelta

from backend.api.routes import execute_scan
from backend.models import StockAnalysis, StockPrice


class TestExecuteScanIntegration:
    """Integration tests for execute_scan workflow."""
    
    @patch('backend.api.routes.PolygonClient')
    @patch('backend.api.routes.CacheManager')
    def test_realistic_bullish_scan_scenario(
        self,
        mock_cache_class,
        mock_polygon_class
    ):
        """Test a realistic scenario with multiple stocks showing different bullish signals."""
        # Setup
        mock_polygon = Mock()
        mock_cache = Mock()
        mock_polygon_class.return_value = mock_polygon
        mock_cache_class.return_value = mock_cache
        
        # Mock cache miss for fresh data
        mock_cache.get.return_value = None
        
        # Mock ticker list with 3 stocks
        mock_polygon.get_tickers.return_value = [
            {
                'ticker': 'AAPL',
                'last_price': 180.50,
                'volume': 55000000,
                'market_cap': 2850000000000
            },
            {
                'ticker': 'TSLA',
                'last_price': 250.00,
                'volume': 125000000,
                'market_cap': 790000000000
            },
            {
                'ticker': 'NVDA',
                'last_price': 495.00,
                'volume': 45000000,
                'market_cap': 1200000000000
            }
        ]
        
        # Generate realistic price history for AAPL (strong bullish - all criteria met)
        base_date = datetime.now() - timedelta(days=60)
        aapl_prices = []
        for i in range(60):
            # Uptrend from 160 to 180
            price = 160.0 + (i * 0.35)
            date_str = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
            aapl_prices.append(
                StockPrice(
                    ticker='AAPL',
                    date=date_str,
                    close=price,
                    volume=50000000 + (i * 100000)
                )
            )
        
        # Generate price history for TSLA (moderate bullish - price above 20-day only)
        tsla_prices = []
        for i in range(60):
            # Consolidation around 245-255
            price = 245.0 + ((i % 10) * 1.0)
            date_str = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
            tsla_prices.append(
                StockPrice(
                    ticker='TSLA',
                    date=date_str,
                    close=price,
                    volume=120000000
                )
            )
        
        # Generate price history for NVDA (weak bullish - below both SMAs)
        nvda_prices = []
        for i in range(60):
            # Downtrend from 520 to 495
            price = 520.0 - (i * 0.42)
            date_str = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
            nvda_prices.append(
                StockPrice(
                    ticker='NVDA',
                    date=date_str,
                    close=price,
                    volume=45000000
                )
            )
        
        # Mock price history calls
        mock_polygon.get_price_history.side_effect = [aapl_prices, tsla_prices, nvda_prices]
        
        # Execute scan
        results = execute_scan(
            min_price=10.0,
            min_volume=1000000,
            min_market_cap=100000000.0,
            top_n=10
        )
        
        # Assertions
        assert len(results) == 3, "All three stocks should be analyzed"
        
        # Results should be sorted by score descending
        assert results[0].score >= results[1].score >= results[2].score
        
        # AAPL should be ranked highest (strong uptrend, all criteria met)
        assert results[0].ticker == 'AAPL'
        assert results[0].score == 100.0, "AAPL should have perfect score"
        assert 180.0 < results[0].current_price < 181.0, "Current price should be around 180.65"
        assert results[0].sma_20 > 0
        assert results[0].sma_50 > 0
        assert results[0].current_price > results[0].sma_20  # Price above 20-day SMA
        assert results[0].current_price > results[0].sma_50  # Price above 50-day SMA
        assert results[0].sma_20 > results[0].sma_50  # Golden cross
        
        # TSLA should have moderate score
        assert results[1].ticker in ['TSLA', 'NVDA']
        
        # Verify API calls
        mock_polygon.get_tickers.assert_called_once_with(market="stocks", active=True)
        assert mock_polygon.get_price_history.call_count == 3
        
        # Verify caching was attempted
        assert mock_cache.set.call_count >= 4  # Ticker list + 3 price histories
    
    @patch('backend.api.routes.PolygonClient')
    @patch('backend.api.routes.CacheManager')
    def test_scan_with_mixed_data_quality(
        self,
        mock_cache_class,
        mock_polygon_class
    ):
        """Test scan handling stocks with various data quality issues."""
        # Setup
        mock_polygon = Mock()
        mock_cache = Mock()
        mock_polygon_class.return_value = mock_polygon
        mock_cache_class.return_value = mock_cache
        
        # Mock cache miss
        mock_cache.get.return_value = None
        
        # Mock ticker list
        mock_polygon.get_tickers.return_value = [
            {'ticker': 'GOOD', 'last_price': 100.0, 'volume': 5000000, 'market_cap': 500000000},
            {'ticker': 'SHORT', 'last_price': 50.0, 'volume': 2000000, 'market_cap': 200000000},
            {'ticker': 'EMPTY', 'last_price': 75.0, 'volume': 1000000, 'market_cap': 150000000}
        ]
        
        # Generate good price history (60 days)
        base_date = datetime.now() - timedelta(days=60)
        good_prices = [
            StockPrice(
                ticker='GOOD',
                date=(base_date + timedelta(days=i)).strftime("%Y-%m-%d"),
                close=100.0,
                volume=5000000
            )
            for i in range(60)
        ]
        
        # Generate short price history (only 30 days - insufficient for 50-day SMA)
        short_prices = [
            StockPrice(
                ticker='SHORT',
                date=(base_date + timedelta(days=i)).strftime("%Y-%m-%d"),
                close=50.0,
                volume=2000000
            )
            for i in range(30)
        ]
        
        # Empty price history
        empty_prices = []
        
        mock_polygon.get_price_history.side_effect = [good_prices, short_prices, empty_prices]
        
        # Execute scan
        results = execute_scan(
            min_price=10.0,
            min_volume=500000,
            min_market_cap=50000000.0,
            top_n=10
        )
        
        # Assertions
        assert len(results) == 1, "Only GOOD should have sufficient data"
        assert results[0].ticker == 'GOOD'
        
        # Verify all three stocks were attempted
        assert mock_polygon.get_price_history.call_count == 3
    
    @patch('backend.api.routes.PolygonClient')
    @patch('backend.api.routes.CacheManager')
    def test_scan_respects_top_n_parameter(
        self,
        mock_cache_class,
        mock_polygon_class
    ):
        """Test that top_n parameter correctly limits results."""
        # Setup
        mock_polygon = Mock()
        mock_cache = Mock()
        mock_polygon_class.return_value = mock_polygon
        mock_cache_class.return_value = mock_cache
        
        # Mock cache miss
        mock_cache.get.return_value = None
        
        # Create 20 stocks
        tickers = [
            {
                'ticker': f'STOCK{i:02d}',
                'last_price': 50.0 + i,
                'volume': 1000000,
                'market_cap': 100000000
            }
            for i in range(20)
        ]
        mock_polygon.get_tickers.return_value = tickers
        
        # Generate price history for all stocks
        base_date = datetime.now() - timedelta(days=60)
        def generate_prices(ticker_num):
            return [
                StockPrice(
                    ticker=f'STOCK{ticker_num:02d}',
                    date=(base_date + timedelta(days=i)).strftime("%Y-%m-%d"),
                    close=50.0 + ticker_num,
                    volume=1000000
                )
                for i in range(60)
            ]
        
        price_histories = [generate_prices(i) for i in range(20)]
        mock_polygon.get_price_history.side_effect = price_histories
        
        # Execute scan with top_n=5
        results = execute_scan(
            min_price=10.0,
            min_volume=500000,
            min_market_cap=50000000.0,
            top_n=5
        )
        
        # Assertions
        assert len(results) == 5, "Should return exactly 5 results"
        assert all(isinstance(r, StockAnalysis) for r in results)
        
        # Verify all 20 stocks were analyzed but only 5 returned
        assert mock_polygon.get_price_history.call_count == 20
