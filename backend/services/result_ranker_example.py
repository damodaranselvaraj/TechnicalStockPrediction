"""
Example usage of the ResultRanker service.

This demonstrates how to use the ResultRanker to sort and select
top-performing stocks from a list of analyzed stocks.

Run from project root:
    python -m backend.services.result_ranker_example
"""

from backend.services.result_ranker import ResultRanker
from backend.models import StockAnalysis


def main():
    """Demonstrate ResultRanker functionality"""
    
    # Create sample stock analyses
    analyses = [
        StockAnalysis(
            ticker="AAPL",
            current_price=175.43,
            sma_20=172.15,
            sma_50=168.90,
            score=100.0  # All three criteria met
        ),
        StockAnalysis(
            ticker="MSFT",
            current_price=380.50,
            sma_20=375.20,
            sma_50=370.10,
            score=100.0  # All three criteria met
        ),
        StockAnalysis(
            ticker="GOOGL",
            current_price=142.30,
            sma_20=140.50,
            sma_50=138.20,
            score=100.0  # All three criteria met
        ),
        StockAnalysis(
            ticker="TSLA",
            current_price=245.80,
            sma_20=248.30,
            sma_50=240.10,
            score=66.67  # Two criteria met
        ),
        StockAnalysis(
            ticker="NVDA",
            current_price=495.20,
            sma_20=490.50,
            sma_50=500.30,
            score=33.33  # One criterion met
        ),
        StockAnalysis(
            ticker="AMD",
            current_price=145.60,
            sma_20=150.20,
            sma_50=148.90,
            score=0.0  # No criteria met
        ),
    ]
    
    # Create ranker instance
    ranker = ResultRanker()
    
    # Example 1: Get top 3 stocks (default behavior would be top 10)
    print("Example 1: Top 3 bullish stocks")
    print("=" * 70)
    top_3 = ranker.rank_and_select(analyses, top_n=3)
    
    for i, stock in enumerate(top_3, 1):
        print(f"\n{i}. {stock.ticker}")
        print(f"   Current Price: ${stock.current_price:.2f}")
        print(f"   20-Day SMA:    ${stock.sma_20:.2f}")
        print(f"   50-Day SMA:    ${stock.sma_50:.2f}")
        print(f"   Bullish Score: {stock.score:.2f}")
    
    # Example 2: Get all stocks, ranked
    print("\n\n" + "=" * 70)
    print("Example 2: All stocks ranked by score")
    print("=" * 70)
    all_ranked = ranker.rank_and_select(analyses, top_n=100)
    
    print(f"\n{'Rank':<6}{'Ticker':<10}{'Price':<12}{'SMA-20':<12}{'SMA-50':<12}{'Score':<10}")
    print("-" * 70)
    
    for i, stock in enumerate(all_ranked, 1):
        print(
            f"{i:<6}{stock.ticker:<10}"
            f"${stock.current_price:<11.2f}"
            f"${stock.sma_20:<11.2f}"
            f"${stock.sma_50:<11.2f}"
            f"{stock.score:<10.2f}"
        )
    
    # Example 3: Using default top_n (10 stocks)
    print("\n\n" + "=" * 70)
    print("Example 3: Default behavior (top 10, but only 6 available)")
    print("=" * 70)
    default_result = ranker.rank_and_select(analyses)
    print(f"Returned {len(default_result)} stocks (requested default of 10)")
    
    # Example 4: Empty list handling
    print("\n\n" + "=" * 70)
    print("Example 4: Handling empty input")
    print("=" * 70)
    empty_result = ranker.rank_and_select([])
    print(f"Empty input result: {empty_result}")
    print(f"Result is empty list: {empty_result == []}")


if __name__ == "__main__":
    main()
