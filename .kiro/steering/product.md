# Product Overview

## MVP Status: ✅ COMPLETE - Fully Operational

**Implementation Date**: January 2025
**Status**: Phase 1 complete with all features operational. Ready for immediate use.

## Quick Start

1. Set `POLYGON_TOKEN` in `backend/.env` (copy from `backend/.env.example`)
2. Run backend: `cd backend && pip install -r requirements.txt && uvicorn main:app --reload`
3. Run frontend: `cd frontend && npm install && npm run dev`
4. Open http://localhost:5173 and start scanning!

## Purpose
The Bullish Stock Scanner is a web application that identifies and ranks the most bullish stock opportunities from a filtered universe of US equities. The system analyzes stocks using technical indicators (Simple Moving Averages) and scores them based on bullish criteria to help traders identify promising opportunities for the next ~30 trading days.

## Core Functionality

### Stock Universe Filtering
- Filter US common stocks by minimum price threshold (default ≥$5)
- Filter by minimum average daily volume (default ≥100,000 shares)
- Filter by minimum market capitalization (default ≥$100M) - **ENABLED**
- Ensure sufficient trading history (≥50 days for SMA calculations)
- Market cap data fetched from Polygon.io ticker details API with 24-hour caching

### Technical Analysis
- Calculate 20-day and 50-day Simple Moving Averages (SMAs)
- Analyze price position relative to SMAs
- Detect golden cross pattern (20-day SMA > 50-day SMA)
- Weekly bar resampling from daily data for multi-timeframe analysis

### Bullish Scoring System
- Score stocks on 0-100 scale based on:
  - Current price above 20-day SMA (bullish signal)
  - Current price above 50-day SMA (strong trend)
  - Golden cross condition (momentum confirmation)
- Normalize and rank all qualifying stocks
- Return top N candidates (default: top 10)

### Data Integration
- Real-time data from Massive REST API (https://api.massive.com)
- Formerly Polygon.io, same authentication token works
- Daily OHLCV bars adjusted for splits and dividends
- Market cap and company details from ticker details endpoint
- File-based caching (24-hour TTL) for price history and ticker details
- Intelligent caching minimizes API costs

### User Interface
- Professional, lightweight design using AWS CloudScape components
- Input filters: price, volume, market cap, number of results, max stocks to scan
- Results table showing: ticker, current price, 20-day SMA, 50-day SMA, bullish score
- Scan metadata: timestamp, number of stocks analyzed
- Loading states and error handling with user-friendly messages
- Performance control: configurable scan size (50-5000 stocks) for time management

## MVP Scope (✅ Implemented - January 2025)

The initial release focuses on core scanning functionality with:
- ✅ Basic technical indicators (20-day and 50-day SMAs)
- ✅ Simple composite scoring algorithm (price vs SMAs, golden cross)
- ✅ File-based caching for performance (24-hour TTL)
- ✅ Single-page React frontend with CloudScape components
- ✅ FastAPI backend with synchronous request processing
- ✅ Comprehensive unit tests for all backend services
- ✅ Integration tests for end-to-end workflow
- ✅ Rate limiting and error handling
- ✅ 2-hour implementation constraint met
- ✅ Performance optimization with configurable scan size (post-MVP enhancement)

**All 31 implementation tasks completed successfully.**

**Post-MVP Enhancements (January 2025):**
- ✅ Cache validation fixes for mixed API response types
- ✅ Universe filtering workflow optimized for Polygon.io API structure
- ✅ Volume type conversion handling
- ✅ `max_stocks` parameter for scan time control (50-5000 stocks)
- ✅ Market cap filtering enabled with ticker details API integration

**Deferred to Phase 2:**
- Additional indicators (RSI, MACD, ATR, volume analysis)
- Advanced pattern detection (VCP, Darvas Box, Flat Base, Tight Flag)
- Strategy confluence (Minervini, Stine, Elder)
- Market regime overlay (SPY analysis)
- Entry/stop/target calculations
- Portfolio risk management
- Database integration
- Asynchronous processing
- User accounts and watchlists

## Target Users

### Primary Users
- **Active Traders**: Day traders and swing traders looking for bullish setups with 30-day horizon
- **Technical Analysts**: Traders who rely on price action and moving average analysis
- **Retail Investors**: Individual investors seeking data-driven stock selection

### Secondary Users
- **Quant Developers**: Developers building or researching technical analysis systems
- **Financial Educators**: Teachers demonstrating technical analysis concepts
- **API Integrators**: Users who want to integrate scanning results into other tools

## User Journey

1. **Access Application**: User opens web application in browser
2. **Configure Filters**: User adjusts filters (or uses defaults):
   - Minimum stock price
   - Minimum daily volume
   - Minimum market capitalization
   - Maximum stocks to scan (performance control)
   - Number of top results to display
3. **Trigger Scan**: User clicks "Scan Stocks" button
4. **View Results**: System displays ranked list of bullish candidates with:
   - Ticker symbol
   - Current price
   - 20-day and 50-day SMAs
   - Bullish score (0-100)
5. **Analyze Opportunities**: User reviews top-ranked stocks for further research or trading decisions

## Performance Characteristics

### Scan Time vs Stock Count

The `max_stocks` parameter and market cap filtering affect scan performance:

**Without Market Cap Filter** (`min_market_cap = 0`):
- **50 stocks**: ~30 seconds (quick preview)
- **100 stocks** (default): ~1 minute (balanced)
- **500 stocks**: ~5 minutes (comprehensive)
- **1000 stocks**: ~10 minutes (thorough analysis)

**With Market Cap Filter Enabled** (`min_market_cap > 0`, cold cache):
- **50 stocks**: ~1 minute (2x API calls)
- **100 stocks**: ~2 minutes (2x API calls)
- **500 stocks**: ~10 minutes (2x API calls)
- **1000 stocks**: ~20 minutes (2x API calls)

**With Warm Cache** (within 24 hours):
- Near-instant for all sizes (all data served from cache)

Users can start with default settings for fast results, then increase for more comprehensive scans. Set `min_market_cap = 0` to disable market cap filtering for faster scans.

## Key Product Principles

### Speed
- Target scan completion: ~1 minute for default settings (100 stocks)
- Configurable performance: 30s to 50min depending on max_stocks parameter
- Responsive UI with loading indicators
- Efficient caching strategy minimizes API calls
- Users control speed/thoroughness tradeoff

### Simplicity
- Clean, focused interface (Amazon/Google-style minimalism)
- Sensible defaults for all parameters
- No user accounts or complex setup required
- Clear, actionable results

### Transparency
- Show exactly how many stocks were analyzed
- Display all relevant technical data (price, SMAs, score)
- Clear error messages when issues occur
- Expose intermediate signals for debugging (via `/ticker/{symbol}` endpoint)

### Reliability
- Graceful handling of API errors and rate limits
- Deterministic results (same inputs = same outputs)
- No look-ahead bias (strict `as_of` date enforcement)
- Cached data reduces dependency on external API

## API Endpoints

### Implemented Endpoints

- **GET /api/scan**: Execute full scan and return top N bullish stocks
  - Query parameters: `min_price`, `min_volume`, `min_market_cap`, `top_n`, `max_stocks`
  - Returns: Ranked list with scores, metadata, and diagnostic info
  - Fully operational with caching, rate limiting, and error handling
  - Performance control via `max_stocks` (default: 100, max: 5000)

- **GET /**: Root endpoint with welcome message

- **GET /health**: Service health check endpoint

- **GET /docs**: Interactive API documentation (FastAPI automatic docs)

### Future Endpoints (Phase 2 Roadmap)
- **GET /scan/{scan_id}**: Retrieve previous scan results
- **GET /ticker/{symbol}**: Debug single ticker with all intermediate signals
- **GET /health**: Service health check

## Success Metrics

### Technical Performance
- Scan completion time: <30s (warm cache), <60s (cold cache)
- API call efficiency: ~5-10 calls per scan with caching
- Error rate: <5% of scans fail due to upstream issues

### User Satisfaction
- Results relevance: Top-ranked stocks show bullish price action
- System reliability: Consistent results across repeated scans
- User experience: Intuitive interface requiring minimal documentation

### Business Value (Phase 2)
- Win rate: 35-45% of BUY signals reach targets
- Reward-to-risk: 2:1 to 3:1 on winning trades
- T1 hit-rate: 40-55% within 30 days (risk-on regimes)

## Competitive Positioning

### Differentiators
- **Rapid MVP**: 2-hour implementation demonstrates technical feasibility
- **Cost-Efficient**: File-based caching minimizes API costs during development
- **Extensible Foundation**: Clean architecture enables Phase 2 enhancements
- **Professional UI**: CloudScape components provide Amazon-quality experience
- **Open Design**: Clear requirements and design documents for transparency
- **User-Controlled Performance**: Configurable scan size balances speed vs thoroughness
- **Complete Filtering**: Active market cap filtering with intelligent caching

### Limitations (MVP)
- Basic scoring (SMA-only, no advanced patterns)
- No backtesting or historical analysis
- No position sizing or risk management calculations
- No user accounts, watchlists, or alerts
- No mobile app or responsive design optimization
- Market cap filtering adds API overhead (mitigated by caching)

## Roadmap

### Phase 1: MVP ✅ COMPLETE (January 2025)
- ✅ Backend project structure with FastAPI
- ✅ Core utilities (caching, rate limiting, logging)
- ✅ Polygon.io/Massive API client integration
- ✅ Basic universe filtering (price, volume, market cap)
- ✅ SMA calculations (20-day, 50-day)
- ✅ Simple bullish scoring algorithm
- ✅ Result ranking and top N selection
- ✅ Scan workflow orchestration
- ✅ REST API endpoint implementation
- ✅ React frontend with CloudScape Design System
- ✅ Frontend-backend integration with CORS
- ✅ Comprehensive unit tests (services, utils, API)
- ✅ End-to-end integration tests
- ✅ File-based caching with 24-hour TTL
- ✅ Error handling and user-friendly messages
- ✅ Performance optimization (max_stocks parameter)

**All 31 tasks completed. Post-MVP fixes and enhancements applied. System is operational and ready for use.**

### Phase 2: Enhanced Analysis (Future)
- Additional indicators (RSI, MACD, volume analysis)
- Pattern detection (VCP, Flat Base, Darvas, Tight Flag)
- Strategy confluence scoring
- Market regime analysis
- Entry/stop/target calculations

### Phase 3: User Features (Future)
- User accounts and authentication
- Watchlists and favorites
- Email/SMS alerts
- Export to CSV/Excel
- Historical scan comparison

### Phase 4: Production Readiness (Future)
- Database integration (PostgreSQL/Redis)
- Asynchronous processing with task queues
- Comprehensive error handling
- Performance optimization (caching, CDN)
- Monitoring and alerting
- API rate limiting per user
- Docker containerization
- CI/CD pipeline
