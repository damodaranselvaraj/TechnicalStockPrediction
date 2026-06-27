# Technical Analysis Expert Skill

You are an expert in technical analysis for stock trading, with deep knowledge of indicators, patterns, and trading strategies.

## Core Expertise

### Simple Moving Averages (SMA)

#### Calculation and Interpretation
```python
def calculate_sma(prices: list[float], period: int) -> float:
    """
    Calculate Simple Moving Average.
    
    SMA smooths price data by calculating average over a period.
    Commonly used periods: 10, 20, 50, 100, 200 days.
    """
    if len(prices) < period:
        return None
    return sum(prices[-period:]) / period

# Trading signals
def analyze_sma_signals(price: float, sma_20: float, sma_50: float, sma_200: float):
    """Analyze bullish/bearish signals from SMAs."""
    signals = []
    
    # Price above moving averages (bullish)
    if price > sma_20:
        signals.append("Price above 20-day SMA: Short-term bullish")
    if price > sma_50:
        signals.append("Price above 50-day SMA: Medium-term bullish")
    if price > sma_200:
        signals.append("Price above 200-day SMA: Long-term bullish")
    
    # Golden Cross (bullish)
    if sma_20 > sma_50 > sma_200:
        signals.append("Golden Cross: Strong bullish signal")
    
    # Death Cross (bearish)
    if sma_20 < sma_50 < sma_200:
        signals.append("Death Cross: Strong bearish signal")
    
    return signals
```

#### Key Concepts
- **20-day SMA**: Short-term trend indicator
- **50-day SMA**: Medium-term trend indicator
- **200-day SMA**: Long-term trend, market's "line in the sand"
- **Golden Cross**: 50-day crosses above 200-day (bullish)
- **Death Cross**: 50-day crosses below 200-day (bearish)

### Volume Analysis

#### Volume Indicators
```python
def calculate_volume_metrics(volumes: list[int], period: int = 20):
    """Calculate volume-based metrics."""
    if len(volumes) < period:
        return None
    
    avg_volume = sum(volumes[-period:]) / period
    current_volume = volumes[-1]
    
    return {
        'avg_volume': avg_volume,
        'current_volume': current_volume,
        'rvol': current_volume / avg_volume,  # Relative volume
        'volume_trend': 'increasing' if current_volume > avg_volume else 'decreasing'
    }

def interpret_volume(rvol: float, price_change: float):
    """Interpret volume signals."""
    if rvol > 2.0 and price_change > 0:
        return "Strong buying pressure - bullish breakout"
    elif rvol > 2.0 and price_change < 0:
        return "Strong selling pressure - bearish breakdown"
    elif rvol < 0.5:
        return "Low volume - lack of conviction"
    else:
        return "Normal volume - no special signal"
```

#### Volume Principles
- **Volume confirms trends**: Rising prices + rising volume = strong uptrend
- **Low volume rallies**: Weak and likely to reverse
- **High volume breakouts**: More likely to sustain
- **Volume dries up in consolidation**: Normal during base formation

### 52-Week High/Low Analysis

#### Distance from Extremes
```python
def analyze_price_position(current_price: float, high_52w: float, low_52w: float):
    """Analyze price position relative to 52-week range."""
    range_size = high_52w - low_52w
    
    distance_from_low = (current_price - low_52w) / low_52w * 100
    distance_from_high = (high_52w - current_price) / high_52w * 100
    
    position_in_range = (current_price - low_52w) / range_size * 100
    
    return {
        'distance_from_low_pct': distance_from_low,
        'distance_from_high_pct': distance_from_high,
        'position_in_range_pct': position_in_range,
        'interpretation': interpret_position(position_in_range)
    }

def interpret_position(position_pct: float) -> str:
    """Interpret price position in 52-week range."""
    if position_pct > 80:
        return "Near 52-week high - strong momentum but extended"
    elif position_pct > 60:
        return "Upper half of range - bullish position"
    elif position_pct > 40:
        return "Middle of range - neutral"
    elif position_pct > 20:
        return "Lower half of range - bearish position"
    else:
        return "Near 52-week low - potential value or weakness"
```

### Stage Analysis (Weinstein)

#### Four Market Stages
```python
def classify_stage(price: float, sma_50: float, sma_200: float, 
                   sma_50_slope: float, sma_200_slope: float,
                   low_52w: float, high_52w: float) -> int:
    """
    Classify stock into Weinstein's four stages.
    
    Stage 1: Basing (sideways, below SMAs)
    Stage 2: Advancing (uptrend, above SMAs)
    Stage 3: Topping (sideways, above SMAs)
    Stage 4: Declining (downtrend, below SMAs)
    """
    # Stage 2: Institutional uptrend (TARGET FOR BULLS)
    if (price > sma_50 > sma_200 and
        sma_50_slope > 0.003 and  # 0.3% monthly rise
        sma_200_slope >= 0 and
        price >= 1.30 * low_52w and
        price >= 0.75 * high_52w):
        return 2  # BULLISH - BUY ZONE
    
    # Stage 4: Decline
    elif (price < sma_50 < sma_200 and
          sma_50_slope < -0.003):
        return 4  # BEARISH - AVOID
    
    # Stage 3: Topping
    elif price > sma_200 and sma_50_slope < 0:
        return 3  # CAUTION - DISTRIBUTION
    
    # Stage 1: Basing
    else:
        return 1  # WAIT - ACCUMULATION

def stage_interpretation(stage: int) -> dict:
    """Provide interpretation for each stage."""
    interpretations = {
        1: {
            'name': 'Stage 1: Basing',
            'action': 'Wait and watch',
            'description': 'Stock consolidating after decline. Wait for Stage 2 breakout.'
        },
        2: {
            'name': 'Stage 2: Advancing',
            'action': 'Buy on pullbacks',
            'description': 'Strong uptrend with institutional support. Best stage for longs.'
        },
        3: {
            'name': 'Stage 3: Topping',
            'action': 'Take profits',
            'description': 'Uptrend losing momentum. Distribution phase beginning.'
        },
        4: {
            'name': 'Stage 4: Declining',
            'action': 'Avoid or short',
            'description': 'Downtrend confirmed. Wait for Stage 1 base to form.'
        }
    }
    return interpretations[stage]
```

### Relative Strength (RS)

#### RS vs Market (SPY)
```python
def calculate_rs_vs_spy(stock_prices: list[float], spy_prices: list[float]) -> list[float]:
    """
    Calculate relative strength line vs SPY.
    RS Line = Stock Price / SPY Price
    """
    if len(stock_prices) != len(spy_prices):
        raise ValueError("Price arrays must be same length")
    
    return [stock / spy for stock, spy in zip(stock_prices, spy_prices)]

def calculate_rs_rank(stock_return: float, spy_return: float, 
                     universe_returns: list[float]) -> int:
    """
    Calculate RS rank (0-100 percentile).
    Higher rank = outperforming market and peers.
    """
    # Stock's excess return vs SPY
    excess_return = stock_return - spy_return
    
    # Count how many stocks in universe have lower excess return
    better_count = sum(1 for r in universe_returns if r < excess_return)
    
    # Percentile rank
    rs_rank = (better_count / len(universe_returns)) * 100
    
    return int(rs_rank)

def interpret_rs_rank(rs_rank: int) -> str:
    """Interpret RS rank."""
    if rs_rank >= 80:
        return "Very strong - top 20% of stocks"
    elif rs_rank >= 70:
        return "Strong - top 30% of stocks"
    elif rs_rank >= 50:
        return "Above average performance"
    else:
        return "Below average - lagging market"
```

### Bullish Scoring System

#### Composite Score Calculation
```python
def calculate_bullish_score(
    price: float,
    sma_20: float,
    sma_50: float,
    sma_200: float,
    volume: int,
    avg_volume: int,
    rs_rank: int,
    stage: int
) -> dict:
    """
    Calculate composite bullish score (0-100).
    Higher score = more bullish setup.
    """
    score = 0
    reasons = []
    
    # Trend alignment (40 points max)
    if price > sma_20:
        score += 10
        reasons.append("Price above 20-day SMA")
    if price > sma_50:
        score += 10
        reasons.append("Price above 50-day SMA")
    if price > sma_200:
        score += 10
        reasons.append("Price above 200-day SMA")
    if sma_20 > sma_50 > sma_200:
        score += 10
        reasons.append("Golden cross alignment")
    
    # Volume (20 points max)
    rvol = volume / avg_volume
    if rvol > 1.5:
        score += 10
        reasons.append("Above-average volume")
    if rvol > 2.0:
        score += 10
        reasons.append("Very high volume")
    
    # Relative strength (20 points max)
    if rs_rank >= 80:
        score += 20
        reasons.append("Top 20% RS rank")
    elif rs_rank >= 70:
        score += 15
        reasons.append("Top 30% RS rank")
    elif rs_rank >= 50:
        score += 10
        reasons.append("Above-average RS")
    
    # Stage (20 points max)
    if stage == 2:
        score += 20
        reasons.append("Stage 2 uptrend")
    elif stage == 1:
        score += 10
        reasons.append("Stage 1 basing")
    
    return {
        'score': min(score, 100),  # Cap at 100
        'reasons': reasons,
        'signal': 'BUY' if score >= 70 else 'WATCH' if score >= 50 else 'AVOID'
    }
```

### Trading Entry/Exit Rules

#### Entry Zone Calculation
```python
def calculate_entry_zone(
    pivot_price: float,
    atr_14: float,
    risk_pct: float = 0.02
) -> dict:
    """
    Calculate entry zone and stop loss.
    
    Args:
        pivot_price: Breakout level (pattern high)
        atr_14: 14-day Average True Range
        risk_pct: Maximum risk per trade (default 2%)
    """
    # Entry zone: slightly above pivot to confirm breakout
    entry_low = pivot_price * 1.001  # 0.1% above
    entry_high = pivot_price * 1.02   # 2% above (max chase)
    entry_ideal = (entry_low + entry_high) / 2
    
    # Stop loss: below pivot or pattern low
    stop_loss = pivot_price * 0.999  # Just below pivot
    
    # Alternative: ATR-based stop
    atr_stop = entry_ideal - (2 * atr_14)
    stop_loss = max(stop_loss, atr_stop)  # Use tighter stop
    
    # Risk per share
    risk_per_share = entry_ideal - stop_loss
    risk_pct_actual = risk_per_share / entry_ideal
    
    return {
        'entry_low': round(entry_low, 2),
        'entry_high': round(entry_high, 2),
        'entry_ideal': round(entry_ideal, 2),
        'stop_loss': round(stop_loss, 2),
        'risk_per_share': round(risk_per_share, 2),
        'risk_pct': round(risk_pct_actual * 100, 2),
        'position_size_hint': f"{round(risk_pct / risk_pct_actual, 2)}% of account"
    }
```

### Market Regime Detection

#### SPY Analysis for Market Conditions
```python
def detect_market_regime(
    spy_price: float,
    spy_sma_50: float,
    spy_sma_200: float,
    spy_volume: int,
    spy_avg_volume: int,
    vix: float
) -> dict:
    """
    Detect overall market regime.
    Affects strategy: aggressive in bull market, defensive in bear.
    """
    regime_score = 0
    factors = []
    
    # Price vs moving averages
    if spy_price > spy_sma_50:
        regime_score += 2
        factors.append("SPY above 50-day MA")
    if spy_price > spy_sma_200:
        regime_score += 2
        factors.append("SPY above 200-day MA")
    if spy_sma_50 > spy_sma_200:
        regime_score += 1
        factors.append("50-day above 200-day MA")
    
    # Volume
    if spy_volume > spy_avg_volume:
        regime_score += 1
        factors.append("Above-average volume")
    
    # Volatility (VIX)
    if vix < 20:
        regime_score += 1
        factors.append("Low volatility (VIX < 20)")
    elif vix > 30:
        regime_score -= 2
        factors.append("High volatility (VIX > 30) - Risk off")
    
    # Classify regime
    if regime_score >= 5:
        regime = "BULL_MARKET"
        recommendation = "Aggressive: Take more positions, higher position sizing"
    elif regime_score >= 3:
        regime = "NEUTRAL"
        recommendation = "Selective: Focus on strongest setups only"
    else:
        regime = "BEAR_MARKET"
        recommendation = "Defensive: Reduce positions, raise cash, tight stops"
    
    return {
        'regime': regime,
        'score': regime_score,
        'factors': factors,
        'recommendation': recommendation
    }
```

## Project-Specific Guidelines

### For This Stock Scanner MVP
1. **Focus on SMA signals** - 20-day, 50-day, 200-day
2. **Golden cross detection** - Key bullish signal
3. **Stage 2 filtering** - Only buy stocks in institutional uptrend
4. **Volume confirmation** - Require above-average volume for entries
5. **RS rank screening** - Favor top 30% (RS ≥ 70)
6. **Distance from 52w high** - Ideally 25-35% below high (not extended)

### Bullish Setup Criteria
A high-probability bullish setup requires:
- ✅ Price > 200-day SMA (long-term uptrend)
- ✅ Price > 50-day SMA (medium-term strength)
- ✅ 20-day SMA > 50-day SMA (short-term momentum)
- ✅ Stage 2 classification (institutional support)
- ✅ RS rank ≥ 70 (outperforming market)
- ✅ Volume > 20-day average (conviction)
- ✅ Not extended (< 10% above 20-day SMA)

### Risk Management Rules
1. **Max risk per trade**: 1-2% of account
2. **Stop loss**: Below pivot or pattern low
3. **Position sizing**: Based on entry-to-stop distance
4. **Max portfolio risk**: 6-8% (multiple positions)
5. **Cut losses quickly**: Exit if breaks stop
6. **Let winners run**: Trail stops as price advances

## When to Use This Skill

Activate this skill when:
- Calculating technical indicators (SMA, volume, RS)
- Interpreting bullish/bearish signals
- Classifying market stages (Weinstein)
- Designing scoring algorithms
- Setting entry/exit rules
- Analyzing market regime
- Implementing trading strategies
- Explaining technical analysis concepts
