"""
Unit tests for SMA Calculator Service

Tests the Simple Moving Average calculation logic including:
- Basic SMA calculations
- Edge cases (insufficient data, empty inputs)
- Integration with StockPrice model
- Rounding behavior
"""

import pytest
from backend.services.sma_calculator import SMACalculator
from backend.models import StockPrice


class TestSMACalculator:
    """Test suite for SMACalculator class"""
    
    def setup_method(self):
        """Initialize calculator for each test"""
        self.calculator = SMACalculator()
    
    # Basic SMA calculation tests
    
    def test_calculate_sma_basic(self):
        """Test basic SMA calculation with sufficient data"""
        prices = [10.0, 12.0, 14.0, 16.0, 18.0]
        result = self.calculator.calculate_sma(prices, 3)
        
        # SMA of last 3 prices: (14 + 16 + 18) / 3 = 16.0
        assert result == 16.0
    
    def test_calculate_sma_exact_period(self):
        """Test SMA when data length equals period"""
        prices = [10.0, 11.0, 12.0, 13.0, 14.0]
        result = self.calculator.calculate_sma(prices, 5)
        
        # SMA of all prices: (10 + 11 + 12 + 13 + 14) / 5 = 12.0
        assert result == 12.0
    
    def test_calculate_sma_rounding(self):
        """Test that SMA is rounded to 2 decimal places"""
        prices = [10.123, 10.456, 10.789]
        result = self.calculator.calculate_sma(prices, 3)
        
        # SMA: (10.123 + 10.456 + 10.789) / 3 = 10.456 -> 10.46 (rounded)
        assert result == 10.46
    
    def test_calculate_sma_single_period(self):
        """Test SMA with period of 1 (should return last price)"""
        prices = [10.0, 11.0, 12.0]
        result = self.calculator.calculate_sma(prices, 1)
        
        assert result == 12.0
    
    # Edge case tests
    
    def test_calculate_sma_insufficient_data(self):
        """Test SMA returns None when insufficient data"""
        prices = [10.0, 11.0, 12.0]
        result = self.calculator.calculate_sma(prices, 5)
        
        assert result is None
    
    def test_calculate_sma_empty_list(self):
        """Test SMA returns None for empty price list"""
        result = self.calculator.calculate_sma([], 5)
        
        assert result is None
    
    def test_calculate_sma_zero_period(self):
        """Test SMA returns None for zero period"""
        prices = [10.0, 11.0, 12.0]
        result = self.calculator.calculate_sma(prices, 0)
        
        assert result is None
    
    def test_calculate_sma_negative_period(self):
        """Test SMA returns None for negative period"""
        prices = [10.0, 11.0, 12.0]
        result = self.calculator.calculate_sma(prices, -1)
        
        assert result is None
    
    # Stock SMAs calculation tests
    
    def test_calculate_stock_smas_valid_data(self):
        """Test calculating both 20-day and 50-day SMAs with valid data"""
        # Create 60 days of price history with increasing prices
        price_history = [
            StockPrice(
                ticker="TEST",
                date=f"2024-01-{i+1:02d}",
                close=100.0 + i,
                volume=1000000
            )
            for i in range(60)
        ]
        
        result = self.calculator.calculate_stock_smas(price_history)
        
        assert result is not None
        assert "sma_20" in result
        assert "sma_50" in result
        
        # Verify 20-day SMA (last 20 prices: 140-159)
        # Expected: (140 + 141 + ... + 159) / 20 = 149.5
        assert result["sma_20"] == 149.5
        
        # Verify 50-day SMA (last 50 prices: 110-159)
        # Expected: (110 + 111 + ... + 159) / 50 = 134.5
        assert result["sma_50"] == 134.5
    
    def test_calculate_stock_smas_exact_50_days(self):
        """Test with exactly 50 days of data (minimum required)"""
        price_history = [
            StockPrice(
                ticker="TEST",
                date=f"2024-01-{i+1:02d}",
                close=100.0,
                volume=1000000
            )
            for i in range(50)
        ]
        
        result = self.calculator.calculate_stock_smas(price_history)
        
        assert result is not None
        assert result["sma_20"] == 100.0
        assert result["sma_50"] == 100.0
    
    def test_calculate_stock_smas_insufficient_data(self):
        """Test that insufficient data (< 50 days) returns None"""
        price_history = [
            StockPrice(
                ticker="TEST",
                date=f"2024-01-{i+1:02d}",
                close=100.0,
                volume=1000000
            )
            for i in range(49)  # Only 49 days
        ]
        
        result = self.calculator.calculate_stock_smas(price_history)
        
        assert result is None
    
    def test_calculate_stock_smas_empty_history(self):
        """Test that empty price history returns None"""
        result = self.calculator.calculate_stock_smas([])
        
        assert result is None
    
    def test_calculate_stock_smas_realistic_prices(self):
        """Test with realistic stock price data"""
        # Simulate 60 days of realistic AAPL-like prices
        base_price = 175.0
        price_history = [
            StockPrice(
                ticker="AAPL",
                date=f"2024-01-{(i % 28) + 1:02d}",
                close=base_price + (i % 10) - 5,  # Oscillate around base
                volume=50000000 + (i * 100000)
            )
            for i in range(60)
        ]
        
        result = self.calculator.calculate_stock_smas(price_history)
        
        assert result is not None
        assert isinstance(result["sma_20"], float)
        assert isinstance(result["sma_50"], float)
        # Both should be close to base price
        assert 165.0 < result["sma_20"] < 185.0
        assert 165.0 < result["sma_50"] < 185.0
    
    def test_calculate_stock_smas_rounding(self):
        """Test that SMAs are properly rounded to 2 decimal places"""
        price_history = [
            StockPrice(
                ticker="TEST",
                date=f"2024-01-{i+1:02d}",
                close=100.333333,  # Repeating decimal
                volume=1000000
            )
            for i in range(60)
        ]
        
        result = self.calculator.calculate_stock_smas(price_history)
        
        assert result is not None
        # Check that values are rounded to 2 decimal places
        assert result["sma_20"] == 100.33
        assert result["sma_50"] == 100.33
    
    # Integration tests
    
    def test_multiple_calculations_same_instance(self):
        """Test that calculator can be reused for multiple calculations"""
        prices1 = [10.0, 11.0, 12.0, 13.0, 14.0]
        prices2 = [20.0, 21.0, 22.0, 23.0, 24.0]
        
        result1 = self.calculator.calculate_sma(prices1, 3)
        result2 = self.calculator.calculate_sma(prices2, 3)
        
        assert result1 == 13.0
        assert result2 == 23.0
    
    def test_large_dataset(self):
        """Test with a larger dataset (150 days)"""
        price_history = [
            StockPrice(
                ticker="TEST",
                date=f"2024-{(i // 30) + 1:02d}-{(i % 30) + 1:02d}",
                close=100.0 + (i * 0.5),
                volume=1000000
            )
            for i in range(150)
        ]
        
        result = self.calculator.calculate_stock_smas(price_history)
        
        assert result is not None
        # With increasing prices, 20-day SMA should be > 50-day SMA
        assert result["sma_20"] > result["sma_50"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
