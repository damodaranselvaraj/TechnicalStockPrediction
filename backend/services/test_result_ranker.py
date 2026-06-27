"""
Unit tests for the ResultRanker service.

Tests verify compliance with Requirement 6 acceptance criteria.
"""

import pytest
from backend.services.result_ranker import ResultRanker
from backend.models import StockAnalysis


class TestResultRanker:
    """Test suite for ResultRanker class"""
    
    @pytest.fixture
    def ranker(self):
        """Create a ResultRanker instance for testing"""
        return ResultRanker()
    
    @pytest.fixture
    def sample_analyses(self):
        """Create sample stock analyses with varying scores"""
        return [
            StockAnalysis(
                ticker="AAPL",
                current_price=175.43,
                sma_20=172.15,
                sma_50=168.90,
                score=100.0
            ),
            StockAnalysis(
                ticker="MSFT",
                current_price=380.50,
                sma_20=375.20,
                sma_50=370.10,
                score=100.0
            ),
            StockAnalysis(
                ticker="GOOGL",
                current_price=142.30,
                sma_20=140.50,
                sma_50=138.20,
                score=100.0
            ),
            StockAnalysis(
                ticker="TSLA",
                current_price=245.80,
                sma_20=248.30,
                sma_50=240.10,
                score=66.67
            ),
            StockAnalysis(
                ticker="NVDA",
                current_price=495.20,
                sma_20=490.50,
                sma_50=500.30,
                score=33.33
            ),
            StockAnalysis(
                ticker="AMD",
                current_price=145.60,
                sma_20=150.20,
                sma_50=148.90,
                score=0.0
            ),
        ]
    
    def test_sorts_by_score_descending(self, ranker, sample_analyses):
        """
        Test Requirement 6.1: Sort stocks by score in descending order
        """
        result = ranker.rank_and_select(sample_analyses, top_n=10)
        
        # Verify scores are in descending order
        scores = [analysis.score for analysis in result]
        assert scores == sorted(scores, reverse=True), \
            "Stocks should be sorted by score in descending order"
    
    def test_selects_top_n_stocks(self, ranker, sample_analyses):
        """
        Test Requirement 6.2: Select the top N stocks from the sorted list
        """
        top_n = 3
        result = ranker.rank_and_select(sample_analyses, top_n=top_n)
        
        assert len(result) == top_n, \
            f"Should return exactly {top_n} stocks when enough are available"
        
        # Verify these are the top 3 by score
        assert result[0].ticker in ["AAPL", "MSFT", "GOOGL"]
        assert result[1].ticker in ["AAPL", "MSFT", "GOOGL"]
        assert result[2].ticker in ["AAPL", "MSFT", "GOOGL"]
    
    def test_defaults_to_top_10(self, ranker, sample_analyses):
        """
        Test Requirement 6.3: Default to returning top 10 stocks when N not specified
        """
        # Call without specifying top_n (should default to 10)
        result = ranker.rank_and_select(sample_analyses)
        
        # We only have 6 stocks, so should return all 6
        assert len(result) == 6, \
            "Should return all available stocks when fewer than default (10)"
        
        # Create a larger list to test the default limit
        many_analyses = sample_analyses * 3  # 18 stocks
        result = ranker.rank_and_select(many_analyses)
        
        assert len(result) == 10, \
            "Should default to returning 10 stocks when not specified"
    
    def test_includes_all_required_fields(self, ranker, sample_analyses):
        """
        Test Requirement 6.4: Include ticker, current_price, SMAs, and score in results
        """
        result = ranker.rank_and_select(sample_analyses, top_n=1)
        
        assert len(result) == 1
        stock = result[0]
        
        # Verify all required fields are present
        assert hasattr(stock, 'ticker'), "Result should include ticker"
        assert hasattr(stock, 'current_price'), "Result should include current_price"
        assert hasattr(stock, 'sma_20'), "Result should include sma_20"
        assert hasattr(stock, 'sma_50'), "Result should include sma_50"
        assert hasattr(stock, 'score'), "Result should include score"
        
        # Verify values are populated
        assert stock.ticker is not None
        assert stock.current_price > 0
        assert stock.sma_20 > 0
        assert stock.sma_50 > 0
        assert stock.score >= 0
    
    def test_returns_empty_list_when_no_stocks(self, ranker):
        """
        Test Requirement 6.5: Return empty list when no stocks meet criteria
        """
        result = ranker.rank_and_select([], top_n=10)
        
        assert result == [], \
            "Should return empty list when no analyses provided"
        assert isinstance(result, list), \
            "Should return a list (empty) not None"
    
    def test_handles_fewer_stocks_than_requested(self, ranker, sample_analyses):
        """
        Test edge case: Request more stocks than available
        """
        result = ranker.rank_and_select(sample_analyses, top_n=100)
        
        assert len(result) == len(sample_analyses), \
            "Should return all stocks when top_n exceeds available stocks"
        
        # Verify still sorted correctly
        scores = [analysis.score for analysis in result]
        assert scores == sorted(scores, reverse=True)
    
    def test_handles_single_stock(self, ranker):
        """
        Test edge case: Only one stock to rank
        """
        single_stock = [
            StockAnalysis(
                ticker="AAPL",
                current_price=175.43,
                sma_20=172.15,
                sma_50=168.90,
                score=100.0
            )
        ]
        
        result = ranker.rank_and_select(single_stock, top_n=10)
        
        assert len(result) == 1
        assert result[0].ticker == "AAPL"
    
    def test_handles_tied_scores(self, ranker):
        """
        Test edge case: Multiple stocks with identical scores
        """
        tied_analyses = [
            StockAnalysis(
                ticker="STOCK1",
                current_price=100.0,
                sma_20=95.0,
                sma_50=90.0,
                score=100.0
            ),
            StockAnalysis(
                ticker="STOCK2",
                current_price=200.0,
                sma_20=195.0,
                sma_50=190.0,
                score=100.0
            ),
            StockAnalysis(
                ticker="STOCK3",
                current_price=300.0,
                sma_20=295.0,
                sma_50=290.0,
                score=100.0
            ),
        ]
        
        result = ranker.rank_and_select(tied_analyses, top_n=2)
        
        # Should return 2 stocks even though all have same score
        assert len(result) == 2
        
        # All returned stocks should have score 100.0
        assert all(stock.score == 100.0 for stock in result)
    
    def test_preserves_stock_data_integrity(self, ranker, sample_analyses):
        """
        Test that ranking doesn't modify the original stock data
        """
        # Get original data
        original_ticker = sample_analyses[0].ticker
        original_price = sample_analyses[0].current_price
        original_score = sample_analyses[0].score
        
        # Rank stocks
        result = ranker.rank_and_select(sample_analyses, top_n=3)
        
        # Find the original stock in results (if it's in top 3)
        original_in_results = next(
            (s for s in result if s.ticker == original_ticker),
            None
        )
        
        if original_in_results:
            # Verify data wasn't modified
            assert original_in_results.current_price == original_price
            assert original_in_results.score == original_score


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
