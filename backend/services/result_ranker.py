"""
Result Ranker Service

Responsible for sorting and selecting the top N stocks by bullish score.

**Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5**
"""

from typing import List
import logging
from backend.models import StockAnalysis

# Configure logging
logger = logging.getLogger(__name__)


class ResultRanker:
    """
    Ranks stock analysis results and selects top performers.
    
    The ResultRanker sorts stocks by their bullish score in descending order
    and returns the top N candidates for user review.
    """
    
    def rank_and_select(
        self,
        analyses: List[StockAnalysis],
        top_n: int = 10
    ) -> List[StockAnalysis]:
        """
        Sort stocks by score in descending order and return top N results.
        
        This method implements the ranking logic specified in Requirement 6:
        - Sort by score (highest first)
        - Select top N stocks
        - Default to 10 stocks if not specified
        - Return empty list if no analyses provided
        
        Args:
            analyses: List of StockAnalysis objects to rank
            top_n: Number of top results to return (default: 10)
            
        Returns:
            List of top N StockAnalysis objects sorted by score descending,
            or fewer if the input list is shorter than top_n
            
        **Validates:**
        - Requirement 6.1: Sort stocks by score in descending order
        - Requirement 6.2: Select the top N stocks from the sorted list
        - Requirement 6.3: Default to returning top 10 stocks when N not specified
        - Requirement 6.4: Include ticker, current_price, SMAs, and score in results
        - Requirement 6.5: Return empty list when no stocks meet criteria
        """
        # Handle empty input (Requirement 6.5)
        if not analyses:
            logger.info("No stock analyses provided for ranking")
            return []
        
        # Sort by score in descending order (Requirement 6.1)
        sorted_analyses = sorted(
            analyses,
            key=lambda x: x.score,
            reverse=True
        )
        
        # Select top N stocks (Requirement 6.2)
        # If list is shorter than top_n, return all available
        top_stocks = sorted_analyses[:top_n]
        
        logger.info(
            f"Ranked {len(analyses)} stocks, returning top {len(top_stocks)} "
            f"(requested: {top_n})"
        )
        
        # Log the score range for debugging
        if top_stocks:
            highest_score = top_stocks[0].score
            lowest_score = top_stocks[-1].score
            logger.debug(
                f"Score range: {lowest_score:.2f} to {highest_score:.2f}"
            )
        
        # StockAnalysis model already includes all required fields (Requirement 6.4):
        # ticker, current_price, sma_20, sma_50, score
        return top_stocks
