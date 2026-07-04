# Tavily MCP Integration Plan
## Bullish Stock Scanner Enhancement

**Status**: Planning Phase  
**Priority**: Phase 2 Enhancement  
**Estimated Effort**: 2-3 weeks  
**Dependencies**: Tavily account, API key/OAuth setup

---

## Executive Summary

This plan outlines how to integrate **Tavily MCP** (Model Context Protocol) into the Bullish Stock Scanner to add **intelligent market research, news analysis, and sentiment capabilities**. Tavily will enhance the scanner with real-time market insights, company research, and contextual information beyond pure technical analysis.

---

## Use Cases: How Tavily Enhances the Scanner

### 🎯 **Primary Use Cases**

#### 1. **Company News & Sentiment Analysis**
**Problem**: Technical indicators show a stock is bullish, but negative news could invalidate the signal.

**Tavily Solution**:
```python
# For each top-ranked stock, search recent news
tavily_search({
  "query": f"{ticker} stock news earnings",
  "time_range": "week",
  "max_results": 5,
  "search_depth": "advanced"
})
```

**Output**: 
- Recent news headlines (earnings, product launches, scandals)
- Sentiment indicators (positive/negative/neutral)
- Source credibility scores

**Integration Point**: After Step 4 (Ranking), enrich top N results with news sentiment

---

#### 2. **Market Regime & Sector Analysis**
**Problem**: A stock may be bullish, but the overall market or sector is bearish.

**Tavily Solution**:
```python
# Research current market conditions
tavily_research({
  "input": "Current US stock market conditions, sector performance, and economic indicators",
  "model": "mini"
})

# Or search specific sector trends
tavily_search({
  "query": "semiconductor sector outlook 2026",
  "time_range": "month"
})
```

**Output**:
- Market regime assessment (bull/bear/sideways)
- Sector rotation insights
- Economic calendar highlights

**Integration Point**: Run once per scan, cache for 24 hours, add to scan metadata

---

#### 3. **Company Fundamental Validation**
**Problem**: Stock passes technical filters but company fundamentals are weak.

**Tavily Solution**:
```python
# Extract company financials and business info
tavily_research({
  "input": f"Analyze {company_name} financial health, revenue growth, profitability, and competitive position",
  "model": "pro"
})
```

**Output**:
- Revenue trends
- Profitability metrics
- Competitive positioning
- Management quality

**Integration Point**: Optional enrichment for top 5 results (on-demand or automatic)

---

#### 4. **Catalyst Discovery**
**Problem**: Why is this stock moving? Is there a catalyst?

**Tavily Solution**:
```python
# Find recent catalysts
tavily_search({
  "query": f"{ticker} catalyst earnings product launch merger",
  "start_date": "2026-06-01",
  "end_date": "2026-06-28"
})
```

**Output**:
- Upcoming earnings dates
- Product launches
- M&A rumors
- Regulatory approvals

**Integration Point**: Add "Catalysts" column to results table

---

#### 5. **Technical Pattern Validation via Research**
**Problem**: Need to understand if current price action matches known patterns.

**Tavily Solution**:
```python
# Research pattern characteristics
tavily_research({
  "input": "VCP pattern characteristics, entry criteria, success rate, and case studies",
  "model": "mini"
})
```

**Output**:
- Pattern definitions
- Entry/exit rules
- Historical success rates
- Example trades

**Integration Point**: Background research for algorithm improvement (not per-scan)

---

## Architecture Design

### **Option A: Backend Integration (Recommended)**

Add Tavily as a new backend service alongside PolygonClient.

```
backend/
├── services/
│   ├── polygon_client.py       # Existing
│   ├── tavily_client.py        # NEW - Tavily MCP integration
│   ├── news_analyzer.py        # NEW - News sentiment analysis
│   ├── market_regime.py        # NEW - Market condition assessment
│   └── enrichment_service.py   # NEW - Orchestrates Tavily enrichments
```

**Pros**:
- Centralized logic
- Cacheable results
- Works with any frontend
- Easier to test

**Cons**:
- Backend complexity increases
- Requires Python Tavily client

---

### **Option B: Kiro Agent Integration**

Use Tavily MCP through Kiro agents invoked by the backend.

```python
# In backend/api/routes.py
def enrich_with_tavily(stocks: List[StockAnalysis]) -> List[EnrichedStockAnalysis]:
    """Invoke Kiro agent with Tavily access to enrich stocks"""
    # Trigger Kiro agent that uses Tavily MCP
    # Agent returns enriched data
```

**Pros**:
- Leverages existing Kiro infrastructure
- No need to implement Tavily client
- Flexible for one-off research

**Cons**:
- Requires Kiro agent setup
- Less control over caching
- More complex orchestration

---

### **Recommended: Hybrid Approach**

1. **Backend Service** (Option A) for high-frequency operations:
   - News sentiment for top N stocks
   - Market regime caching (once per scan)
   
2. **Kiro Agent** (Option B) for on-demand research:
   - Deep company analysis (user-triggered)
   - Pattern research (background research)

---

## Implementation Roadmap

### **Phase 1: Setup & Configuration (1-2 days)**

#### Task 1.1: Install Tavily MCP
```bash
# Configure MCP server
# Edit .kiro/settings/mcp.json (or create if not exists)
```

```json
{
  "mcpServers": {
    "tavily": {
      "url": "https://mcp.tavily.com/mcp",
      "env": {
        "TAVILY_API_KEY": "your-api-key-here"
      }
    }
  }
}
```

**Deliverables**:
- ✅ Tavily account created
- ✅ API key obtained
- ✅ MCP server configured
- ✅ Test Tavily search working

---

#### Task 1.2: Test Tavily Integration
```python
# Create test script: backend/test_tavily.py
from kiro_powers import kiro_powers

# Test search
result = kiro_powers(
    action="use",
    powerName="tavily",
    serverName="tavily",
    toolName="tavily_search",
    arguments={"query": "Apple stock news", "max_results": 3}
)
print(result)
```

**Deliverables**:
- ✅ Test script validates connectivity
- ✅ Sample results reviewed
- ✅ Rate limits understood

---

### **Phase 2: News Sentiment Module (3-5 days)**

#### Task 2.1: Create Tavily Client Wrapper
File: `backend/services/tavily_client.py`

```python
"""
Tavily MCP client for the Bullish Stock Scanner.
Provides news search, sentiment analysis, and market research.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class TavilyClient:
    """
    Client for Tavily MCP operations via Kiro Powers.
    """
    
    def __init__(self, cache_manager=None):
        """Initialize Tavily client with optional caching."""
        self.cache_manager = cache_manager
        logger.info("Initialized TavilyClient")
    
    def search_stock_news(
        self,
        ticker: str,
        days_back: int = 7,
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search recent news for a specific stock ticker.
        
        Args:
            ticker: Stock ticker symbol (e.g., "AAPL")
            days_back: Number of days to look back (default: 7)
            max_results: Maximum number of results (default: 5)
        
        Returns:
            List of news articles with title, url, snippet, published_date, score
        """
        # Check cache first
        cache_key = f"news:{ticker}:{days_back}"
        if self.cache_manager:
            cached = self.cache_manager.get(cache_key)
            if cached:
                logger.debug(f"Using cached news for {ticker}")
                return cached
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        # Search via Tavily
        logger.info(f"Searching news for {ticker} (last {days_back} days)")
        
        try:
            # Use kiro_powers to invoke Tavily MCP
            from kiro_powers import kiro_powers
            
            result = kiro_powers(
                action="use",
                powerName="tavily",
                serverName="tavily",
                toolName="tavily_search",
                arguments={
                    "query": f"{ticker} stock news",
                    "start_date": start_date.strftime("%Y-%m-%d"),
                    "end_date": end_date.strftime("%Y-%m-%d"),
                    "max_results": max_results,
                    "search_depth": "advanced"
                }
            )
            
            # Extract results
            articles = result.get("results", [])
            
            # Cache results
            if self.cache_manager and articles:
                self.cache_manager.set(cache_key, articles)
            
            logger.info(f"Found {len(articles)} news articles for {ticker}")
            return articles
            
        except Exception as e:
            logger.error(f"Failed to search news for {ticker}: {str(e)}")
            return []
    
    def analyze_sentiment(self, articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze sentiment from news articles.
        
        Args:
            articles: List of news articles from search_stock_news
        
        Returns:
            Dictionary with sentiment metrics:
                - overall_sentiment: "positive", "negative", "neutral"
                - sentiment_score: -1.0 to 1.0
                - positive_count: Number of positive articles
                - negative_count: Number of negative articles
                - neutral_count: Number of neutral articles
        """
        if not articles:
            return {
                "overall_sentiment": "neutral",
                "sentiment_score": 0.0,
                "positive_count": 0,
                "negative_count": 0,
                "neutral_count": 0
            }
        
        # Simple keyword-based sentiment (can be improved with NLP)
        positive_keywords = ["surge", "beat", "upgrade", "bullish", "growth", "record"]
        negative_keywords = ["drop", "miss", "downgrade", "bearish", "loss", "concern"]
        
        positive_count = 0
        negative_count = 0
        neutral_count = 0
        
        for article in articles:
            title = article.get("title", "").lower()
            snippet = article.get("content", "").lower()
            text = title + " " + snippet
            
            positive_score = sum(1 for kw in positive_keywords if kw in text)
            negative_score = sum(1 for kw in negative_keywords if kw in text)
            
            if positive_score > negative_score:
                positive_count += 1
            elif negative_score > positive_score:
                negative_count += 1
            else:
                neutral_count += 1
        
        # Calculate overall sentiment
        total = len(articles)
        sentiment_score = (positive_count - negative_count) / total if total > 0 else 0.0
        
        if sentiment_score > 0.2:
            overall_sentiment = "positive"
        elif sentiment_score < -0.2:
            overall_sentiment = "negative"
        else:
            overall_sentiment = "neutral"
        
        return {
            "overall_sentiment": overall_sentiment,
            "sentiment_score": sentiment_score,
            "positive_count": positive_count,
            "negative_count": negative_count,
            "neutral_count": neutral_count
        }
```

**Deliverables**:
- ✅ TavilyClient class implemented
- ✅ News search with caching
- ✅ Basic sentiment analysis
- ✅ Unit tests

---

#### Task 2.2: Create Enriched Stock Model
File: `backend/models.py` (add new model)

```python
class EnrichedStockAnalysis(StockAnalysis):
    """
    Extended stock analysis with Tavily-powered enrichments.
    """
    # News sentiment
    news_sentiment: Optional[str] = None  # "positive", "negative", "neutral"
    sentiment_score: Optional[float] = None  # -1.0 to 1.0
    news_count: Optional[int] = None
    latest_news_headline: Optional[str] = None
    latest_news_url: Optional[str] = None
    
    # Market context (optional)
    market_regime: Optional[str] = None  # "bull", "bear", "sideways"
    sector_trend: Optional[str] = None  # "strong", "weak", "neutral"
```

**Deliverables**:
- ✅ Extended data model
- ✅ Optional fields for enrichments
- ✅ Backward compatible

---

#### Task 2.3: Update Scan Workflow
File: `backend/api/routes.py` (modify `execute_scan`)

```python
def execute_scan(
    min_price: float,
    min_volume: int,
    min_market_cap: float,
    top_n: int,
    max_stocks: int = 100,
    enable_enrichment: bool = False  # NEW parameter
) -> List[StockAnalysis]:
    """Execute scan with optional Tavily enrichment."""
    
    # ... existing scan logic ...
    
    # Step 5 (NEW): Enrich top results with news sentiment
    if enable_enrichment and top_stocks:
        logger.info("Step 5: Enriching results with Tavily news sentiment")
        tavily = TavilyClient(cache_manager=cache)
        
        enriched_stocks = []
        for stock in top_stocks[:top_n]:  # Only enrich top N
            # Search news
            articles = tavily.search_stock_news(stock.ticker, days_back=7)
            
            # Analyze sentiment
            sentiment = tavily.analyze_sentiment(articles)
            
            # Create enriched result
            enriched = EnrichedStockAnalysis(
                **stock.model_dump(),
                news_sentiment=sentiment["overall_sentiment"],
                sentiment_score=sentiment["sentiment_score"],
                news_count=len(articles),
                latest_news_headline=articles[0]["title"] if articles else None,
                latest_news_url=articles[0]["url"] if articles else None
            )
            enriched_stocks.append(enriched)
        
        return enriched_stocks
    
    return top_stocks
```

**Deliverables**:
- ✅ Enrichment as optional feature
- ✅ Only enrich top N stocks (performance)
- ✅ Caching for news data

---

### **Phase 3: Frontend Integration (2-3 days)**

#### Task 3.1: Update Frontend Types
File: `frontend/src/types/index.ts`

```typescript
export interface EnrichedStockAnalysis extends StockAnalysis {
  news_sentiment?: "positive" | "negative" | "neutral";
  sentiment_score?: number;
  news_count?: number;
  latest_news_headline?: string;
  latest_news_url?: string;
}

export interface ScanFilters {
  // ... existing fields ...
  enable_enrichment?: boolean;  // NEW
}
```

**Deliverables**:
- ✅ Type definitions updated
- ✅ Optional enrichment fields

---

#### Task 3.2: Add Enrichment Toggle to Form
File: `frontend/src/components/ScanForm.tsx`

```tsx
<FormField label="Enable News Enrichment">
  <Checkbox
    checked={enableEnrichment}
    onChange={({ detail }) => setEnableEnrichment(detail.checked)}
    disabled={disabled}
  >
    Enrich results with recent news and sentiment analysis (slower)
  </Checkbox>
</FormField>
```

**Deliverables**:
- ✅ UI toggle for enrichment
- ✅ Clear user messaging about performance impact

---

#### Task 3.3: Update Results Table
File: `frontend/src/components/ResultsTable.tsx`

Add new columns:
- **News Sentiment** (with color coding: green=positive, red=negative, gray=neutral)
- **Latest News** (clickable headline linking to article)

```tsx
{
  id: "news_sentiment",
  header: "News Sentiment",
  cell: (item) => (
    <Badge color={
      item.news_sentiment === "positive" ? "green" :
      item.news_sentiment === "negative" ? "red" : "grey"
    }>
      {item.news_sentiment || "N/A"}
    </Badge>
  )
},
{
  id: "latest_news",
  header: "Latest News",
  cell: (item) => item.latest_news_headline ? (
    <Link external href={item.latest_news_url}>
      {item.latest_news_headline}
    </Link>
  ) : "No recent news"
}
```

**Deliverables**:
- ✅ Sentiment badges
- ✅ Clickable news headlines
- ✅ Graceful handling of missing data

---

### **Phase 4: Market Regime Module (2-3 days)**

#### Task 4.1: Create Market Regime Service
File: `backend/services/market_regime.py`

```python
"""
Market regime analysis using Tavily research.
"""

class MarketRegimeAnalyzer:
    """Analyzes overall market conditions using Tavily."""
    
    def get_market_regime(self) -> Dict[str, Any]:
        """
        Determine current market regime (bull/bear/sideways).
        
        Returns:
            {
                "regime": "bull" | "bear" | "sideways",
                "confidence": 0.0-1.0,
                "summary": "Brief market overview",
                "sector_leaders": ["sector1", "sector2"],
                "sector_laggards": ["sector3", "sector4"]
            }
        """
        # Use Tavily research for comprehensive market analysis
        result = kiro_powers(
            action="use",
            powerName="tavily",
            serverName="tavily",
            toolName="tavily_research",
            arguments={
                "input": "Current US stock market conditions, trends, sector rotation, and economic outlook",
                "model": "mini"
            }
        )
        
        # Parse research results
        # ... implementation ...
        
        return regime_data
```

**Deliverables**:
- ✅ Market regime detection
- ✅ Sector rotation insights
- ✅ Cached for 24 hours

---

#### Task 4.2: Add to Scan Response
Update `ScanResponse` model to include market context:

```python
class ScanResponse(BaseModel):
    results: list[StockAnalysis]
    scan_time: str
    stocks_analyzed: int
    message: Optional[str] = None
    market_regime: Optional[Dict[str, Any]] = None  # NEW
```

Display in frontend as an info banner above results.

**Deliverables**:
- ✅ Market context in scan metadata
- ✅ UI banner with market regime

---

### **Phase 5: Testing & Documentation (2-3 days)**

#### Task 5.1: Create Test Suite
Files:
- `backend/services/test_tavily_client.py`
- `backend/services/test_market_regime.py`

Test cases:
- News search with mock responses
- Sentiment analysis with various article types
- Market regime caching
- Error handling (API failures, rate limits)

**Deliverables**:
- ✅ Unit tests (>80% coverage)
- ✅ Integration tests with mock Tavily responses
- ✅ Performance tests (scan time impact)

---

#### Task 5.2: Update Documentation
Files to update:
- `README.md` - Add Tavily setup instructions
- `TAVILY_INTEGRATION.md` - New file with detailed usage
- `.kiro/steering/tech.md` - Document MCP integration
- `.kiro/steering/product.md` - Document new features

**Deliverables**:
- ✅ Setup guide
- ✅ Usage examples
- ✅ Troubleshooting section
- ✅ Steering files updated

---

## API Changes

### **New Backend Endpoint Parameter**

```python
GET /api/scan?enable_enrichment=true
```

### **New Response Fields**

```json
{
  "results": [
    {
      "ticker": "AAPL",
      "current_price": 150.00,
      "sma_20": 148.50,
      "sma_50": 145.00,
      "score": 85.00,
      "news_sentiment": "positive",
      "sentiment_score": 0.6,
      "news_count": 5,
      "latest_news_headline": "Apple announces new AI features",
      "latest_news_url": "https://..."
    }
  ],
  "market_regime": {
    "regime": "bull",
    "confidence": 0.8,
    "summary": "Strong market with tech sector leadership",
    "sector_leaders": ["Technology", "Healthcare"],
    "sector_laggards": ["Energy", "Utilities"]
  }
}
```

---

## Performance Considerations

### **API Rate Limits**
- **Tavily Free Tier**: 500 searches/month
- **Tavily Pro**: 1000+ searches/month
- **Research API**: 20 requests/minute

### **Scan Time Impact**

| Scenario | Without Tavily | With Tavily (top 10) | Increase |
|----------|---------------|---------------------|----------|
| Cold cache | ~1 min | ~2 min | +100% |
| Warm cache | ~1 min | ~1.1 min | +10% |

**Mitigation**:
- Cache news for 6-24 hours
- Make enrichment optional (opt-in)
- Only enrich top N results (not all qualifying stocks)
- Run enrichment async (if possible)

---

## Cost Estimate

### **Tavily Pricing**
- **Free Tier**: $0 (500 searches/month)
- **Pro Tier**: $50/month (1000 searches + research)
- **Enterprise**: Custom pricing

### **Estimated Usage** (with enrichment enabled)
- News search per stock: 1 request
- Market regime per scan: 1 request
- Scans per day: ~50 (assuming multiple users)
- Searches per day: ~50 (market regime) + 500 (10 stocks × 50 scans) = 550/day
- Monthly: ~16,500 searches

**Recommendation**: Start with Pro tier ($50/month), monitor usage, upgrade if needed.

---

## Risks & Mitigation

### **Risk 1: API Rate Limits Exceeded**
**Mitigation**:
- Implement aggressive caching (6-24 hour TTL)
- Queue requests with exponential backoff
- Fail gracefully (return results without enrichment)

### **Risk 2: Slow Scan Performance**
**Mitigation**:
- Make enrichment opt-in (disabled by default)
- Only enrich top 10 results (not all)
- Show loading progress in UI

### **Risk 3: Poor Sentiment Accuracy**
**Mitigation**:
- Start with simple keyword-based sentiment
- Collect user feedback
- Upgrade to NLP model if needed (VADER, FinBERT)

### **Risk 4: Cost Overruns**
**Mitigation**:
- Set monthly budget alerts
- Implement usage tracking
- Fallback to free tier if budget exceeded

---

## Success Metrics

### **Phase 2 (6 weeks)**
- ✅ News enrichment working for top 10 stocks
- ✅ Sentiment accuracy >70% (manual validation)
- ✅ Scan time <2 minutes with enrichment
- ✅ >80% test coverage

### **Phase 3 (3 months)**
- ✅ Market regime detection operational
- ✅ User adoption >30% (enrichment enabled)
- ✅ Positive user feedback on news quality

---

## Next Steps

### **Immediate Actions** (This Week)
1. ✅ Create Tavily account
2. ✅ Configure MCP server in Kiro
3. ✅ Test basic Tavily search
4. ✅ Review this plan with stakeholders

### **Week 1-2** (Phase 1 + Phase 2 Start)
1. Setup Tavily integration
2. Create TavilyClient wrapper
3. Implement news search
4. Implement basic sentiment analysis

### **Week 3-4** (Phase 2 Complete + Phase 3)
1. Finish sentiment module
2. Update backend API
3. Update frontend UI
4. Add enrichment toggle

### **Week 5-6** (Phase 4 + Phase 5)
1. Implement market regime
2. Complete testing
3. Update documentation
4. Deploy to production

---

## Appendix A: Alternative Use Cases

### **Future Enhancements (Phase 3+)**

1. **Earnings Calendar Integration**
   - Search upcoming earnings for scanned stocks
   - Flag stocks with earnings in next 7 days
   - Historical earnings surprise analysis

2. **Competitive Intelligence**
   - Compare company against peers
   - Track market share shifts
   - Monitor competitive threats

3. **Macro Event Monitoring**
   - Fed announcements
   - Economic data releases
   - Geopolitical events

4. **Pattern Research Assistant**
   - User asks: "What is a VCP pattern?"
   - Tavily research returns comprehensive guide
   - Help users understand technical patterns

5. **Stock Comparison Tool**
   - User selects 2-3 stocks from results
   - Tavily research compares them
   - Returns side-by-side analysis

---

## Appendix B: Code Snippets

### **Example: News Search**
```python
from backend.services.tavily_client import TavilyClient

client = TavilyClient(cache_manager=cache)
articles = client.search_stock_news("AAPL", days_back=7, max_results=5)

for article in articles:
    print(f"{article['title']}")
    print(f"  URL: {article['url']}")
    print(f"  Score: {article['score']}")
    print(f"  Published: {article['published_date']}")
```

### **Example: Market Regime**
```python
from backend.services.market_regime import MarketRegimeAnalyzer

analyzer = MarketRegimeAnalyzer()
regime = analyzer.get_market_regime()

print(f"Market Regime: {regime['regime']}")
print(f"Confidence: {regime['confidence']}")
print(f"Summary: {regime['summary']}")
```

---

## Questions for Stakeholders

1. **Priority**: Which use case should we implement first?
   - [ ] News sentiment for top stocks
   - [ ] Market regime analysis
   - [ ] Both simultaneously

2. **Default Behavior**: Should enrichment be:
   - [ ] Enabled by default (slower but richer)
   - [ ] Disabled by default (faster, opt-in for power users)

3. **Budget**: What's the monthly budget for Tavily API?
   - [ ] Free tier only ($0, 500 searches)
   - [ ] Pro tier ($50/month, 1000 searches)
   - [ ] Enterprise (custom pricing)

4. **Scope**: Should we include:
   - [ ] Only news sentiment (simpler)
   - [ ] News + market regime (more comprehensive)
   - [ ] News + market + catalysts (full enrichment)

---

## Conclusion

Integrating Tavily MCP will transform the Bullish Stock Scanner from a **pure technical analysis tool** into a **comprehensive market intelligence platform**. By combining technical signals with real-time news sentiment and market context, users will make more informed trading decisions.

**Recommended Start**: Phase 1-2 (News Sentiment), then evaluate user feedback before expanding to Phase 4 (Market Regime).

**Total Effort**: 2-3 weeks for full implementation
**Cost**: $50/month (Tavily Pro tier)
**Impact**: High - significantly enhances user value proposition

---

**Next Step**: Review this plan, approve priority use cases, and begin Phase 1 setup!
