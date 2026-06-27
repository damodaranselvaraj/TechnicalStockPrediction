"""
Scoring Engine Demonstration

This script demonstrates the ScoringEngine functionality with various stock scenarios.
"""

from scoring_engine import ScoringEngine


def print_score_analysis(ticker: str, price: float, sma_20: float, sma_50: float):
    """Print detailed score analysis for a stock"""
    engine = ScoringEngine()
    breakdown = engine.get_score_breakdown(price, sma_20, sma_50)
    
    print(f"\n{'='*60}")
    print(f"Stock: {ticker}")
    print(f"{'='*60}")
    print(f"Current Price:  ${price:,.2f}")
    print(f"20-Day SMA:     ${sma_20:,.2f}")
    print(f"50-Day SMA:     ${sma_50:,.2f}")
    print(f"\nCriteria Status:")
    print(f"  ✓ Price > 20-Day SMA:  {breakdown['criteria']['price_above_sma20']}")
    print(f"  ✓ Price > 50-Day SMA:  {breakdown['criteria']['price_above_sma50']}")
    print(f"  ✓ Golden Cross:        {breakdown['criteria']['golden_cross']}")
    print(f"\nRaw Score:      {breakdown['raw_score']}/3")
    print(f"Final Score:    {breakdown['final_score']}/100")
    
    # Interpretation
    if breakdown['final_score'] == 100.0:
        print("\n🎯 HIGHLY BULLISH - All criteria met!")
    elif breakdown['final_score'] >= 66.0:
        print("\n📈 BULLISH - Most criteria met")
    elif breakdown['final_score'] >= 33.0:
        print("\n⚠️  NEUTRAL - Mixed signals")
    else:
        print("\n📉 BEARISH - No bullish signals")


def main():
    """Demonstrate scoring engine with various scenarios"""
    
    print("\n" + "="*60)
    print("SCORING ENGINE DEMONSTRATION")
    print("="*60)
    print("\nThis demo shows how the scoring engine evaluates stocks")
    print("based on their relationship to Simple Moving Averages.")
    
    # Scenario 1: Highly bullish (all criteria met)
    print_score_analysis("AAPL", 175.43, 172.15, 168.90)
    
    # Scenario 2: Moderately bullish (2 criteria met)
    print_score_analysis("MSFT", 380.00, 375.50, 385.00)
    
    # Scenario 3: Neutral (1 criterion met)
    print_score_analysis("GOOGL", 140.00, 145.00, 135.00)
    
    # Scenario 4: Bearish (no criteria met)
    print_score_analysis("TSLA", 200.00, 220.00, 235.00)
    
    # Scenario 5: Perfect golden cross setup
    print_score_analysis("NVDA", 500.00, 490.00, 470.00)
    
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    print("\nThe Scoring Engine evaluates three key criteria:")
    print("1. Current price above 20-day SMA (short-term bullish)")
    print("2. Current price above 50-day SMA (long-term bullish)")
    print("3. Golden cross: 20-day > 50-day SMA (momentum)")
    print("\nScores range from 0 (bearish) to 100 (highly bullish).")
    print("Higher scores indicate stronger bullish signals.\n")


if __name__ == "__main__":
    main()
