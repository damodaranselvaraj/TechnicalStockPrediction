"""
Unit tests for UniverseFilter service.

Tests filtering logic for price, volume, and market cap criteria.
"""

import pytest
from universe_filter import UniverseFilter


class TestUniverseFilter:
    """Test suite for UniverseFilter class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.filter = UniverseFilter()
        
        # Sample stock data
        self.sample_stocks = [
            {
                'ticker': 'AAPL',
                'price': 175.0,
                'volume': 50000000,
                'market_cap': 2800000000000
            },
            {
                'ticker': 'GOOGL',
                'price': 140.0,
                'volume': 30000000,
                'market_cap': 1800000000000
            },
            {
                'ticker': 'PENNY',
                'price': 2.50,
                'volume': 200000,
                'market_cap': 50000000
            },
            {
                'ticker': 'LOWVOL',
                'price': 25.0,
                'volume': 50000,
                'market_cap': 500000000
            },
            {
                'ticker': 'SMALLCAP',
                'price': 15.0,
                'volume': 500000,
                'market_cap': 50000000
            },
            {
                'ticker': 'GOOD',
                'price': 50.0,
                'volume': 1000000,
                'market_cap': 5000000000
            }
        ]
    
    def test_filter_with_defaults(self):
        """Test filtering with default parameters."""
        result = self.filter.filter(self.sample_stocks)
        
        # Should exclude PENNY (price < $5), LOWVOL (volume < 100K), SMALLCAP (market cap < $100M)
        assert len(result) == 3
        assert 'AAPL' in result
        assert 'GOOGL' in result
        assert 'GOOD' in result
        assert 'PENNY' not in result
        assert 'LOWVOL' not in result
        assert 'SMALLCAP' not in result
    
    def test_filter_price_only(self):
        """Test price filter excludes low-priced stocks."""
        result = self.filter.filter(
            self.sample_stocks,
            min_price=10.0,
            min_volume=0,
            min_market_cap=0
        )
        
        # Should exclude only PENNY (price < $10)
        assert len(result) == 5
        assert 'PENNY' not in result
    
    def test_filter_volume_only(self):
        """Test volume filter excludes low-volume stocks."""
        result = self.filter.filter(
            self.sample_stocks,
            min_price=0,
            min_volume=500000,
            min_market_cap=0
        )
        
        # Should exclude PENNY, LOWVOL (volume < 500K)
        assert len(result) == 4
        assert 'LOWVOL' not in result
        assert 'PENNY' not in result
    
    def test_filter_market_cap_only(self):
        """Test market cap filter excludes small-cap stocks."""
        result = self.filter.filter(
            self.sample_stocks,
            min_price=0,
            min_volume=0,
            min_market_cap=1000000000
        )
        
        # Should exclude PENNY, LOWVOL, SMALLCAP (market cap < $1B)
        # GOOD has $5B market cap so it passes
        assert len(result) == 3
        assert 'AAPL' in result
        assert 'GOOGL' in result
        assert 'GOOD' in result
    
    def test_filter_strict_criteria(self):
        """Test filtering with very strict criteria."""
        result = self.filter.filter(
            self.sample_stocks,
            min_price=100.0,
            min_volume=25000000,
            min_market_cap=1000000000000
        )
        
        # Only AAPL and GOOGL meet all strict criteria
        assert len(result) == 2
        assert 'AAPL' in result
        assert 'GOOGL' in result
    
    def test_filter_empty_list(self):
        """Test filtering with empty stock list."""
        result = self.filter.filter([])
        
        assert len(result) == 0
        assert result == []
    
    def test_filter_no_qualifying_stocks(self):
        """Test when no stocks meet criteria."""
        result = self.filter.filter(
            self.sample_stocks,
            min_price=1000.0,  # Unreasonably high
            min_volume=100000000,
            min_market_cap=10000000000000
        )
        
        assert len(result) == 0
    
    def test_filter_missing_fields(self):
        """Test handling of stocks with missing fields."""
        incomplete_stocks = [
            {'ticker': 'INCOMPLETE1', 'price': 50.0},  # Missing volume and market_cap
            {'ticker': 'INCOMPLETE2', 'volume': 1000000},  # Missing price and market_cap
            {'ticker': 'COMPLETE', 'price': 50.0, 'volume': 1000000, 'market_cap': 1000000000}
        ]
        
        result = self.filter.filter(incomplete_stocks)
        
        # Only COMPLETE should pass (others have missing required fields that default to 0)
        assert len(result) == 1
        assert 'COMPLETE' in result
    
    def test_filter_returns_tickers_only(self):
        """Test that filter returns only ticker symbols, not full stock objects."""
        result = self.filter.filter(self.sample_stocks)
        
        # All results should be strings (ticker symbols)
        assert all(isinstance(ticker, str) for ticker in result)
    
    def test_filter_sequential_application(self):
        """Test that filters are applied sequentially (order matters for logging)."""
        # This test mainly verifies the method executes without error
        # and returns expected results
        result = self.filter.filter(
            self.sample_stocks,
            min_price=5.0,
            min_volume=100000,
            min_market_cap=100000000
        )
        
        assert isinstance(result, list)
        assert len(result) > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
