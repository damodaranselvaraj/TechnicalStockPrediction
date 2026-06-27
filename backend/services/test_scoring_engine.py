"""
Unit Tests for Scoring Engine

Tests scoring algorithm correctness against requirements 5.1-5.5:
- 5.1: Price above 20-day SMA earns points
- 5.2: Price above 50-day SMA earns points
- 5.3: Golden cross (20-day SMA > 50-day SMA) earns points
- 5.4: Total score = sum of individual criteria
- 5.5: Score normalized to 0-100 scale
"""

import pytest
from scoring_engine import ScoringEngine


class TestScoringEngine:
    """Test suite for ScoringEngine class"""
    
    @pytest.fixture
    def engine(self):
        """Fixture providing a ScoringEngine instance"""
        return ScoringEngine()
    
    # Test Requirement 5.1: Price above 20-day SMA
    def test_price_above_sma20_only(self, engine):
        """Test scoring when only price > 20-day SMA criterion is met"""
        # Price > SMA20, but Price < SMA50 and SMA20 < SMA50
        score = engine.calculate_score(
            current_price=100.0,
            sma_20=95.0,
            sma_50=105.0
        )
        expected = 33.33  # 1 out of 3 criteria = 33.33%
        assert score == expected, f"Expected {expected}, got {score}"
    
    # Test Requirement 5.2: Price above 50-day SMA
    def test_price_above_sma50_only(self, engine):
        """Test scoring when only price > 50-day SMA criterion is met"""
        # Need: Price > SMA50, Price < SMA20, SMA20 < SMA50 (no golden cross)
        # This is actually impossible - if SMA20 < SMA50 and price > SMA50, then price > SMA20
        # So we test a realistic scenario with 2 criteria met instead
        score = engine.calculate_score(
            current_price=100.0,
            sma_20=110.0,
            sma_50=95.0
        )
        expected = 66.67  # Price > SMA50 and golden cross (SMA20 > SMA50)
        assert score == expected, f"Expected {expected}, got {score}"
    
    # Test Requirement 5.3: Golden cross
    def test_golden_cross_only(self, engine):
        """Test scoring when only golden cross criterion is met"""
        # SMA20 > SMA50, but Price < both SMAs
        score = engine.calculate_score(
            current_price=90.0,
            sma_20=100.0,
            sma_50=95.0
        )
        expected = 33.33  # 1 out of 3 criteria = 33.33%
        assert score == expected, f"Expected {expected}, got {score}"
    
    # Test Requirement 5.4: Sum of individual criteria
    def test_two_criteria_met(self, engine):
        """Test scoring when two criteria are met"""
        # Price > SMA50 and golden cross, but Price < SMA20
        score = engine.calculate_score(
            current_price=97.0,
            sma_20=100.0,
            sma_50=95.0
        )
        expected = 66.67  # Price > SMA50 and golden cross (SMA20 > SMA50)
        assert score == expected, f"Expected {expected}, got {score}"
        
        # Price > both SMAs, but no golden cross
        score = engine.calculate_score(
            current_price=105.0,
            sma_20=100.0,
            sma_50=102.0
        )
        expected = 66.67  # 2 out of 3 criteria = 66.67%
        assert score == expected, f"Expected {expected}, got {score}"
    
    # Test Requirement 5.5: Normalize to 0-100 scale
    def test_all_criteria_met_perfect_score(self, engine):
        """Test maximum score when all criteria are met"""
        # Price > SMA20 > SMA50 (all bullish)
        score = engine.calculate_score(
            current_price=175.43,
            sma_20=172.15,
            sma_50=168.90
        )
        expected = 100.0  # 3 out of 3 criteria = 100%
        assert score == expected, f"Expected {expected}, got {score}"
    
    def test_no_criteria_met_zero_score(self, engine):
        """Test minimum score when no criteria are met"""
        # Price < SMA50 < SMA20 (all bearish, no golden cross)
        score = engine.calculate_score(
            current_price=160.0,
            sma_20=172.15,
            sma_50=175.00
        )
        expected = 0.0  # 0 out of 3 criteria = 0%
        assert score == expected, f"Expected {expected}, got {score}"
    
    # Edge cases
    def test_equal_values_no_strict_greater_than(self, engine):
        """Test that equal values don't trigger criteria (must be strictly greater)"""
        # All values equal
        score = engine.calculate_score(
            current_price=100.0,
            sma_20=100.0,
            sma_50=100.0
        )
        expected = 0.0  # No criterion met (needs strict >)
        assert score == expected, f"Expected {expected}, got {score}"
    
    def test_price_equals_sma20(self, engine):
        """Test price exactly equal to SMA20"""
        score = engine.calculate_score(
            current_price=100.0,
            sma_20=100.0,
            sma_50=95.0
        )
        # Price = SMA20 (not >), Price > SMA50, SMA20 > SMA50
        expected = 66.67  # 2 out of 3 criteria
        assert score == expected, f"Expected {expected}, got {score}"
    
    def test_precision_two_decimals(self, engine):
        """Test that scores are rounded to exactly 2 decimal places"""
        score = engine.calculate_score(
            current_price=100.0,
            sma_20=95.0,
            sma_50=105.0
        )
        # Check it's exactly 33.33, not 33.333...
        assert isinstance(score, float)
        assert score == 33.33
        # Check decimal places
        score_str = str(score)
        if '.' in score_str:
            decimals = len(score_str.split('.')[1])
            assert decimals <= 2, f"Score has {decimals} decimal places, expected ≤2"
    
    def test_invalid_zero_values(self, engine):
        """Test handling of zero/negative values"""
        # Zero price should return 0 score
        score = engine.calculate_score(
            current_price=0.0,
            sma_20=100.0,
            sma_50=95.0
        )
        assert score == 0.0
        
        # Negative price should return 0 score
        score = engine.calculate_score(
            current_price=-10.0,
            sma_20=100.0,
            sma_50=95.0
        )
        assert score == 0.0
    
    def test_very_small_positive_values(self, engine):
        """Test scoring with very small but valid positive values"""
        score = engine.calculate_score(
            current_price=0.05,
            sma_20=0.03,
            sma_50=0.02
        )
        # All criteria met
        expected = 100.0
        assert score == expected, f"Expected {expected}, got {score}"
    
    def test_very_large_values(self, engine):
        """Test scoring with very large values"""
        score = engine.calculate_score(
            current_price=10000.50,
            sma_20=9500.25,
            sma_50=9000.75
        )
        # All criteria met
        expected = 100.0
        assert score == expected, f"Expected {expected}, got {score}"
    
    # Test score breakdown functionality
    def test_score_breakdown_structure(self, engine):
        """Test that score breakdown returns correct structure"""
        breakdown = engine.get_score_breakdown(
            current_price=175.43,
            sma_20=172.15,
            sma_50=168.90
        )
        
        # Check structure
        assert "final_score" in breakdown
        assert "raw_score" in breakdown
        assert "criteria" in breakdown
        assert "inputs" in breakdown
        
        # Check criteria structure
        assert "price_above_sma20" in breakdown["criteria"]
        assert "price_above_sma50" in breakdown["criteria"]
        assert "golden_cross" in breakdown["criteria"]
        
        # Check inputs echo
        assert breakdown["inputs"]["current_price"] == 175.43
        assert breakdown["inputs"]["sma_20"] == 172.15
        assert breakdown["inputs"]["sma_50"] == 168.90
    
    def test_score_breakdown_all_criteria_met(self, engine):
        """Test breakdown when all criteria are met"""
        breakdown = engine.get_score_breakdown(
            current_price=175.43,
            sma_20=172.15,
            sma_50=168.90
        )
        
        assert breakdown["final_score"] == 100.0
        assert breakdown["raw_score"] == 3.0
        assert breakdown["criteria"]["price_above_sma20"] is True
        assert breakdown["criteria"]["price_above_sma50"] is True
        assert breakdown["criteria"]["golden_cross"] is True
    
    def test_score_breakdown_no_criteria_met(self, engine):
        """Test breakdown when no criteria are met"""
        breakdown = engine.get_score_breakdown(
            current_price=160.0,
            sma_20=172.15,
            sma_50=175.00
        )
        
        assert breakdown["final_score"] == 0.0
        assert breakdown["raw_score"] == 0.0
        assert breakdown["criteria"]["price_above_sma20"] is False
        assert breakdown["criteria"]["price_above_sma50"] is False
        assert breakdown["criteria"]["golden_cross"] is False
    
    def test_score_breakdown_partial_criteria(self, engine):
        """Test breakdown with partial criteria met"""
        breakdown = engine.get_score_breakdown(
            current_price=170.0,
            sma_20=165.0,
            sma_50=168.0
        )
        
        # Price > SMA20, Price > SMA50, but SMA20 < SMA50 (no golden cross)
        assert breakdown["final_score"] == 66.67
        assert breakdown["raw_score"] == 2.0
        assert breakdown["criteria"]["price_above_sma20"] is True
        assert breakdown["criteria"]["price_above_sma50"] is True
        assert breakdown["criteria"]["golden_cross"] is False
    
    # Real-world example from design doc
    def test_design_doc_example(self, engine):
        """Test example from design document"""
        # Example: AAPL at 175.43, SMA20=172.15, SMA50=168.90
        score = engine.calculate_score(
            current_price=175.43,
            sma_20=172.15,
            sma_50=168.90
        )
        assert score == 100.0, "Design doc example should score 100.0"
        
        # All conditions should be met
        breakdown = engine.get_score_breakdown(175.43, 172.15, 168.90)
        assert breakdown["criteria"]["price_above_sma20"] is True
        assert breakdown["criteria"]["price_above_sma50"] is True
        assert breakdown["criteria"]["golden_cross"] is True


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v"])
