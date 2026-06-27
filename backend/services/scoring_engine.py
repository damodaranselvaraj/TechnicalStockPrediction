"""
Scoring Engine Service

This module implements the bullish scoring algorithm for the Stock Scanner MVP.
It assigns points based on technical criteria and normalizes scores to a 0-100 scale.

Requirements References:
- 5.1: Assign positive points when current price > 20-day SMA
- 5.2: Assign positive points when current price > 50-day SMA
- 5.3: Assign positive points when 20-day SMA > 50-day SMA (golden cross)
- 5.4: Calculate total score by summing individual criteria scores
- 5.5: Normalize scores to 0-100 scale
"""

import logging
from typing import Dict

logger = logging.getLogger(__name__)


class ScoringEngine:
    """
    Calculates bullish scores for stocks based on Simple Moving Average criteria.
    
    The scoring algorithm evaluates three technical conditions:
    1. Price above 20-day SMA (bullish signal)
    2. Price above 50-day SMA (strong trend)
    3. Golden cross: 20-day SMA > 50-day SMA (momentum confirmation)
    
    Each criterion contributes equally to the final score, which is normalized
    to a 0-100 scale for easy comparison across stocks.
    """
    
    def __init__(self):
        """
        Initialize the ScoringEngine with equal-weighted criteria.
        
        In MVP, all criteria have equal weight (1.0). Future versions may
        introduce configurable weighting.
        """
        self.criteria_weights = {
            "price_above_sma20": 1.0,
            "price_above_sma50": 1.0,
            "golden_cross": 1.0
        }
        self.max_raw_score = sum(self.criteria_weights.values())
        logger.info(
            f"ScoringEngine initialized with {len(self.criteria_weights)} criteria, "
            f"max raw score: {self.max_raw_score}"
        )
    
    def calculate_score(
        self,
        current_price: float,
        sma_20: float,
        sma_50: float
    ) -> float:
        """
        Calculate bullish score based on technical criteria.
        
        Args:
            current_price: Most recent closing price
            sma_20: 20-day Simple Moving Average
            sma_50: 50-day Simple Moving Average
        
        Returns:
            float: Normalized score on 0-100 scale with two decimal precision
        
        Algorithm:
            1. Start with raw_score = 0
            2. Add 1 point if current_price > sma_20
            3. Add 1 point if current_price > sma_50
            4. Add 1 point if sma_20 > sma_50 (golden cross)
            5. Normalize: (raw_score / max_score) * 100
            6. Round to 2 decimal places
        
        Examples:
            >>> engine = ScoringEngine()
            >>> engine.calculate_score(175.43, 172.15, 168.90)
            100.0  # All three criteria met
            
            >>> engine.calculate_score(165.00, 172.15, 168.90)
            0.0  # No criteria met
            
            >>> engine.calculate_score(170.00, 172.15, 168.90)
            33.33  # Only criterion 2 met (price > 50-day SMA)
        """
        # Validate inputs
        if current_price <= 0 or sma_20 <= 0 or sma_50 <= 0:
            logger.warning(
                f"Invalid input values: price={current_price}, "
                f"sma_20={sma_20}, sma_50={sma_50}"
            )
            return 0.0
        
        raw_score = 0.0
        criteria_met = []
        
        # Criterion 1: Price above 20-day SMA
        if current_price > sma_20:
            raw_score += self.criteria_weights["price_above_sma20"]
            criteria_met.append("price_above_sma20")
        
        # Criterion 2: Price above 50-day SMA
        if current_price > sma_50:
            raw_score += self.criteria_weights["price_above_sma50"]
            criteria_met.append("price_above_sma50")
        
        # Criterion 3: Golden cross (20-day SMA > 50-day SMA)
        if sma_20 > sma_50:
            raw_score += self.criteria_weights["golden_cross"]
            criteria_met.append("golden_cross")
        
        # Normalize to 0-100 scale
        normalized_score = (raw_score / self.max_raw_score) * 100
        
        # Round to two decimal precision
        final_score = round(normalized_score, 2)
        
        logger.debug(
            f"Score calculation: price={current_price}, sma_20={sma_20}, "
            f"sma_50={sma_50}, criteria_met={criteria_met}, score={final_score}"
        )
        
        return final_score
    
    def get_score_breakdown(
        self,
        current_price: float,
        sma_20: float,
        sma_50: float
    ) -> Dict[str, any]:
        """
        Get detailed breakdown of score calculation for debugging and transparency.
        
        Args:
            current_price: Most recent closing price
            sma_20: 20-day Simple Moving Average
            sma_50: 50-day Simple Moving Average
        
        Returns:
            dict: Detailed scoring information including:
                - final_score: Normalized 0-100 score
                - raw_score: Unnormalized sum of criteria points
                - criteria: Boolean status of each criterion
                - inputs: Echo of input values for verification
        
        Example:
            >>> engine = ScoringEngine()
            >>> breakdown = engine.get_score_breakdown(175.43, 172.15, 168.90)
            >>> print(breakdown)
            {
                'final_score': 100.0,
                'raw_score': 3.0,
                'criteria': {
                    'price_above_sma20': True,
                    'price_above_sma50': True,
                    'golden_cross': True
                },
                'inputs': {
                    'current_price': 175.43,
                    'sma_20': 172.15,
                    'sma_50': 168.90
                }
            }
        """
        criteria = {
            "price_above_sma20": current_price > sma_20,
            "price_above_sma50": current_price > sma_50,
            "golden_cross": sma_20 > sma_50
        }
        
        raw_score = sum(
            self.criteria_weights[criterion]
            for criterion, met in criteria.items()
            if met
        )
        
        final_score = self.calculate_score(current_price, sma_20, sma_50)
        
        return {
            "final_score": final_score,
            "raw_score": raw_score,
            "criteria": criteria,
            "inputs": {
                "current_price": current_price,
                "sma_20": sma_20,
                "sma_50": sma_50
            }
        }
