# Design Document

## Overview

The Bullish Stock Scanner MVP is a lightweight web application that identifies and ranks stocks showing bullish technical signals. The system consists of a FastAPI backend that retrieves and analyzes stock data, and a React frontend using AWS CloudScape components for display. The architecture prioritizes simplicity and speed, utilizing file-based caching to minimize API costs and enable rapid development within a 2-hour implementation constraint.

### Key Design Decisions

1. **File-Based Caching**: Instead of a database or in-memory cache, use simple JSON files with timestamps to store API responses
2. **Synchronous Processing**: No message queues or background jobs; scans execute synchronously within the HTTP request
3. **Minimal Dependencies**: Use standard libraries where possible; avoid heavy data processing frameworks
4. **Stateless Backend**: No user sessions or persistent state beyond file cache
5. **Single-Page Frontend**: Simple React app with CloudScape components, no routing or complex state management

## System Architecture

### High-Level Architecture

```
┌─────────────────┐
│  React Frontend │
│   (CloudScape)  │
└────────┬────────┘
         │ HTTP/JSON
         │
┌────────▼────────┐
│  FastAPI Server │
│   /api/scan     │
└────────┬────────┘
         │
    ┌────┴─────┬──────────┐
    │          │          │
┌───▼───┐  ┌──▼──┐  ┌────▼────┐
│ Cache │  │ SMA │  │ Scoring │
│Manager│  │Calc │  │ Engine  │
└───┬───┘  └─────┘  └─────────┘
    │
┌───▼───────┐
│Polygon.io │
│  REST API │
└───────────┘
```

### Component Responsibilities

1. **Frontend (React + CloudScape)**: User interface for inputting filters and displaying results
2. **Backend API (FastAPI)**: Orchestrates the scanning workflow and exposes REST endpoints
3. **Polygon Client**: Handles communication with Polygon.io API including authentication and error handling
4. **Cache Manager**: Manages file-based caching with timestamp-based expiration
5. **Universe Filter**: Filters stocks based on price, volume, and market cap criteria
6. **SMA Calculator**: Calculates 20-day and 50-day simple moving averages
7. **Scoring Engine**: Assigns bullish scores based on technical criteria
8. **Result Ranker**: Sorts and selects top N stocks by score

## Technology Stack

### Backend
- **Language**: Python 3.10+
- **Framework**: FastAPI (lightweight, fast, automatic API documentation)
- **HTTP Client**: requests or httpx for Polygon.io API calls
- **Dependencies**:
  - `fastapi` - Web framework
  - `uvicorn` - ASGI server
  - `requests` - HTTP client
  - `pydantic` - Data validation
  - `python-dotenv` - Environment variable management

### Frontend
- **Language**: JavaScript/TypeScript
- **Framework**: React 18
- **UI Library**: AWS CloudScape Design System
- **Build Tool**: Vite or Create React App
- **HTTP Client**: fetch API or axios

### Infrastructure
- **Caching**: Local filesystem with JSON files
- **Configuration**: Environment variables (.env file)
- **Deployment**: Local development (no production deployment in MVP)

## Data Models

### Stock Data Model

```python
from pydantic import BaseModel
from typing import Optional

class StockPrice(BaseModel):
    ticker: str
    date: str
    close: float
    volume: int
    market_cap: Optional[float] = None

class StockAnalysis(BaseModel):
    ticker: str
    current_price: float
    sma_20: float
    sma_50: float
    score: float
    
class ScanRequest(BaseModel):
    min_price: float = 5.0
    min_volume: int = 100000
    min_market_cap: float = 100000000.0
    top_n: int = 10

class ScanResponse(BaseModel):
    results: list[StockAnalysis]
    scan_time: str
    stocks_analyzed: int
    message: Optional[str] = None
```

### Cache Data Model

```python
class CacheEntry(BaseModel):
    timestamp: float  # Unix timestamp
    data: dict  # Arbitrary data from API
    
class CacheMetadata(BaseModel):
    cache_ttl_hours: int = 24
    cache_dir: str = "./cache"
```

### Frontend Data Models

```typescript
interface StockAnalysis {
  ticker: string;
  current_price: number;
  sma_20: number;
  sma_50: number;
  score: number;
}

interface ScanResponse {
  results: StockAnalysis[];
  scan_time: string;
  stocks_analyzed: number;
  message?: string;
}

interface ScanFilters {
  min_price: number;
  min_volume: number;
  min_market_cap: number;
  top_n: number;
}
```

## Component Design

### 1. Polygon Client

**Responsibilities**:
- Authenticate API requests with Polygon.io token
- Retrieve ticker lists from Polygon.io
- Retrieve price history for specified tickers
- Handle API errors and rate limiting

**Interface**:
```python
class PolygonClient:
    def __init__(self, api_token: str, rate_limit_per_minute: int = 5):
        self.api_token = api_token
        self.rate_limiter = RateLimiter(rate_limit_per_minute)
        
    def get_tickers(self, market: str = "stocks") -> list[dict]:
        """Retrieve list of tickers from Polygon.io"""
        
    def get_price_history(self, ticker: str, days: int = 60) -> list[StockPrice]:
        """Retrieve price history for a ticker"""
        
    def _make_request(self, url: str, params: dict) -> dict:
        """Internal method to make authenticated API requests with error handling"""
```

**Implementation Notes**:
- Use requests library for HTTP calls
- Include API token in query parameters: `?apiKey={token}`
- Implement simple rate limiting with timestamp tracking
- Retry logic: exponential backoff for 429 (rate limit) errors
- Log all errors with timestamp


### 2. Cache Manager

**Responsibilities**:
- Store API responses to local files
- Check cache before making API calls
- Validate cache freshness based on timestamp
- Manage cache directory structure

**Interface**:
```python
class CacheManager:
    def __init__(self, cache_dir: str = "./cache", ttl_hours: int = 24):
        self.cache_dir = cache_dir
        self.ttl_hours = ttl_hours
        
    def get(self, key: str) -> Optional[dict]:
        """Retrieve cached data if valid, None if expired or missing"""
        
    def set(self, key: str, data: dict) -> None:
        """Store data to cache with current timestamp"""
        
    def _is_valid(self, cache_entry: CacheEntry) -> bool:
        """Check if cache entry is within TTL"""
        
    def _get_cache_path(self, key: str) -> str:
        """Generate file path for cache key"""
```

**Cache File Format**:
```json
{
  "timestamp": 1699564800.123,
  "data": {
    // Actual API response data
  }
}
```

**Implementation Notes**:
- Use SHA256 hash of cache key as filename to avoid filesystem issues
- Create cache directory if it doesn't exist
- Handle file I/O errors gracefully (return None on read errors)
- Cache keys: `tickers:{market}`, `prices:{ticker}:{days}`


### 3. Universe Filter

**Responsibilities**:
- Filter stocks by price threshold
- Filter stocks by volume threshold
- Filter stocks by market cap threshold
- Return list of tickers meeting all criteria

**Interface**:
```python
class UniverseFilter:
    def filter(
        self,
        stocks: list[dict],
        min_price: float = 5.0,
        min_volume: int = 100000,
        min_market_cap: float = 100000000.0
    ) -> list[str]:
        """Filter stocks and return list of qualifying tickers"""
```

**Implementation Notes**:
- Input is list of stock dictionaries with ticker, price, volume, market_cap
- Apply all filters sequentially
- Default values match requirement specification
- Log count of stocks excluded by each filter

### 4. SMA Calculator

**Responsibilities**:
- Calculate 20-day Simple Moving Average
- Calculate 50-day Simple Moving Average
- Use closing prices only
- Handle insufficient data gracefully

**Interface**:
```python
class SMACalculator:
    def calculate_sma(self, prices: list[float], period: int) -> Optional[float]:
        """Calculate SMA for given period, return None if insufficient data"""
        
    def calculate_stock_smas(self, price_history: list[StockPrice]) -> Optional[dict]:
        """Calculate both 20 and 50 day SMAs, return None if insufficient data"""
```


**Algorithm**:
```python
def calculate_sma(prices: list[float], period: int) -> Optional[float]:
    if len(prices) < period:
        return None
    
    recent_prices = prices[-period:]  # Last N prices
    sma = sum(recent_prices) / period
    return round(sma, 2)  # Two decimal precision
```

**Implementation Notes**:
- Require at least 50 days of price history (for 50-day SMA)
- Extract closing prices from StockPrice objects
- Return None if insufficient data, allowing caller to exclude stock
- Log ticker when excluded due to insufficient data

### 5. Scoring Engine

**Responsibilities**:
- Assign points based on technical criteria
- Calculate total score
- Normalize score to 0-100 scale

**Interface**:
```python
class ScoringEngine:
    def __init__(self):
        self.criteria_weights = {
            "price_above_sma20": 1.0,
            "price_above_sma50": 1.0,
            "golden_cross": 1.0
        }
        
    def calculate_score(
        self,
        current_price: float,
        sma_20: float,
        sma_50: float
    ) -> float:
        """Calculate bullish score based on technical criteria"""
```


**Scoring Algorithm**:
```python
def calculate_score(current_price: float, sma_20: float, sma_50: float) -> float:
    raw_score = 0
    
    # Criterion 1: Price above 20-day SMA
    if current_price > sma_20:
        raw_score += 1
        
    # Criterion 2: Price above 50-day SMA
    if current_price > sma_50:
        raw_score += 1
        
    # Criterion 3: Golden cross (20-day SMA > 50-day SMA)
    if sma_20 > sma_50:
        raw_score += 1
    
    # Normalize to 0-100 scale
    max_score = 3  # Three criteria
    normalized_score = (raw_score / max_score) * 100
    
    return round(normalized_score, 2)
```

**Implementation Notes**:
- Maximum raw score is 3 (all three criteria met)
- Minimum score is 0 (no criteria met)
- Normalized score range: [0.00, 100.00]
- Equal weighting for all criteria in MVP

### 6. Result Ranker

**Responsibilities**:
- Sort stocks by score in descending order
- Select top N stocks
- Format results for API response
- Handle empty result sets


**Interface**:
```python
class ResultRanker:
    def rank_and_select(
        self,
        analyses: list[StockAnalysis],
        top_n: int = 10
    ) -> list[StockAnalysis]:
        """Sort by score and return top N results"""
```

**Implementation Notes**:
- Sort using `sorted(analyses, key=lambda x: x.score, reverse=True)`
- Return at most `top_n` stocks (or fewer if list is shorter)
- If results list is empty, caller should set appropriate message
- Include all required fields: ticker, current_price, sma_20, sma_50, score

## API Design

### Backend API Endpoints

#### GET /api/scan

**Description**: Execute stock scan and return top-ranked bullish stocks

**Query Parameters**:
- `min_price` (float, optional): Minimum stock price, default 5.0
- `min_volume` (int, optional): Minimum daily volume, default 100000
- `min_market_cap` (float, optional): Minimum market capitalization, default 100000000.0
- `top_n` (int, optional): Number of top results to return, default 10

**Response Format** (200 OK):
```json
{
  "results": [
    {
      "ticker": "AAPL",
      "current_price": 175.43,
      "sma_20": 172.15,
      "sma_50": 168.90,
      "score": 100.0
    }
  ],
  "scan_time": "2024-01-15T10:30:00Z",
  "stocks_analyzed": 87,
  "message": null
}
```


**Response Format** (Empty Results):
```json
{
  "results": [],
  "scan_time": "2024-01-15T10:30:00Z",
  "stocks_analyzed": 87,
  "message": "No stocks met the specified criteria"
}
```

**Error Response** (500 Internal Server Error):
```json
{
  "detail": "Failed to retrieve data from Polygon.io API"
}
```

**Error Response** (400 Bad Request):
```json
{
  "detail": "Invalid parameter: min_price must be positive"
}
```

### API Implementation

```python
from fastapi import FastAPI, HTTPException, Query
from datetime import datetime
import logging

app = FastAPI(title="Bullish Stock Scanner API")

@app.get("/api/scan")
async def scan_stocks(
    min_price: float = Query(5.0, gt=0),
    min_volume: int = Query(100000, gt=0),
    min_market_cap: float = Query(100000000.0, gt=0),
    top_n: int = Query(10, gt=0, le=100)
):
    """Execute stock scan and return top bullish stocks"""
    try:
        start_time = datetime.now()
        
        # Log request
        logging.info(f"Scan request: price>={min_price}, volume>={min_volume}, "
                    f"market_cap>={min_market_cap}, top_n={top_n}")
        
        # Execute scan workflow
        results = execute_scan(min_price, min_volume, min_market_cap, top_n)
        
        # Log response
        duration = (datetime.now() - start_time).total_seconds()
        logging.info(f"Scan completed in {duration:.2f}s, returned {len(results)} stocks")
        
        return ScanResponse(
            results=results,
            scan_time=datetime.now().isoformat(),
            stocks_analyzed=len(results),
            message=None if results else "No stocks met the specified criteria"
        )
        
    except Exception as e:
        logging.error(f"Scan failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
```


## Scan Workflow

### End-to-End Scan Process

```
1. Receive scan request with filter parameters
2. Check cache for ticker list (key: "tickers:stocks")
   - If valid cache exists: use cached data
   - If no valid cache: fetch from Polygon.io and cache
3. Apply universe filters to ticker list
4. For each qualifying ticker:
   a. Check cache for price history (key: "prices:{ticker}:60")
   b. If valid cache exists: use cached data
   c. If no valid cache: fetch from Polygon.io and cache
   d. Calculate 20-day and 50-day SMAs
   e. If insufficient data: exclude stock and log
   f. Calculate bullish score
   g. Create StockAnalysis object
5. Sort stocks by score (descending)
6. Select top N stocks
7. Return results with metadata
```

### Workflow Implementation

```python
def execute_scan(
    min_price: float,
    min_volume: int,
    min_market_cap: float,
    top_n: int
) -> list[StockAnalysis]:
    
    # Initialize components
    polygon = PolygonClient(api_token=os.getenv("POLYGON_API_TOKEN"))
    cache = CacheManager(cache_dir="./cache", ttl_hours=24)
    universe_filter = UniverseFilter()
    sma_calc = SMACalculator()
    scorer = ScoringEngine()
    ranker = ResultRanker()
    
    # Step 1: Get ticker list (with caching)
    cache_key = "tickers:stocks"
    cached_tickers = cache.get(cache_key)
    
    if cached_tickers:
        tickers_data = cached_tickers
    else:
        tickers_data = polygon.get_tickers()
        cache.set(cache_key, tickers_data)
    
    # Step 2: Apply universe filters
    qualifying_tickers = universe_filter.filter(
        tickers_data,
        min_price=min_price,
        min_volume=min_volume,
        min_market_cap=min_market_cap
    )
    
    logging.info(f"Universe filter: {len(qualifying_tickers)} stocks qualify")

    
    # Step 3: Analyze each stock
    analyses = []
    
    for ticker in qualifying_tickers:
        # Get price history (with caching)
        price_cache_key = f"prices:{ticker}:60"
        cached_prices = cache.get(price_cache_key)
        
        if cached_prices:
            price_history = cached_prices
        else:
            try:
                price_history = polygon.get_price_history(ticker, days=60)
                cache.set(price_cache_key, price_history)
            except Exception as e:
                logging.error(f"Failed to get prices for {ticker}: {str(e)}")
                continue
        
        # Calculate SMAs
        smas = sma_calc.calculate_stock_smas(price_history)
        if smas is None:
            logging.info(f"Excluded {ticker}: insufficient price history")
            continue
        
        # Calculate score
        current_price = price_history[-1].close
        score = scorer.calculate_score(
            current_price=current_price,
            sma_20=smas["sma_20"],
            sma_50=smas["sma_50"]
        )
        
        # Create analysis object
        analyses.append(StockAnalysis(
            ticker=ticker,
            current_price=current_price,
            sma_20=smas["sma_20"],
            sma_50=smas["sma_50"],
            score=score
        ))
    
    # Step 4: Rank and select top N
    top_stocks = ranker.rank_and_select(analyses, top_n=top_n)
    
    return top_stocks
```


## Frontend Design

### Component Structure

```
src/
├── App.tsx              # Main application component
├── components/
│   ├── ScanForm.tsx     # Filter input form
│   ├── ResultsTable.tsx # Results display table
│   └── LoadingState.tsx # Loading indicator
├── services/
│   └── api.ts           # API client
├── types/
│   └── index.ts         # TypeScript interfaces
└── main.tsx             # Application entry point
```

### Main Application Component

```typescript
// App.tsx
import { useState } from 'react';
import { AppLayout, ContentLayout } from '@cloudscape-design/components';
import ScanForm from './components/ScanForm';
import ResultsTable from './components/ResultsTable';
import LoadingState from './components/LoadingState';
import { scanStocks } from './services/api';
import { ScanFilters, ScanResponse } from './types';

function App() {
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<ScanResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  
  const handleScan = async (filters: ScanFilters) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await scanStocks(filters);
      setResults(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <AppLayout
      content={
        <ContentLayout header={<h1>Bullish Stock Scanner</h1>}>
          <ScanForm onSubmit={handleScan} disabled={loading} />
          {loading && <LoadingState />}
          {error && <Alert type="error">{error}</Alert>}
          {results && <ResultsTable data={results} />}
        </ContentLayout>
      }
      navigationHide
      toolsHide
    />
  );
}
```


### Scan Form Component

```typescript
// components/ScanForm.tsx
import { useState } from 'react';
import { 
  Form, 
  SpaceBetween, 
  FormField, 
  Input, 
  Button 
} from '@cloudscape-design/components';
import { ScanFilters } from '../types';

interface Props {
  onSubmit: (filters: ScanFilters) => void;
  disabled: boolean;
}

export default function ScanForm({ onSubmit, disabled }: Props) {
  const [minPrice, setMinPrice] = useState('5.0');
  const [minVolume, setMinVolume] = useState('100000');
  const [minMarketCap, setMinMarketCap] = useState('100000000');
  const [topN, setTopN] = useState('10');
  
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({
      min_price: parseFloat(minPrice),
      min_volume: parseInt(minVolume),
      min_market_cap: parseFloat(minMarketCap),
      top_n: parseInt(topN)
    });
  };
  
  return (
    <Form
      actions={
        <Button variant="primary" onClick={handleSubmit} disabled={disabled}>
          Scan Stocks
        </Button>
      }
    >
      <SpaceBetween size="l">
        <FormField label="Minimum Price ($)">
          <Input
            value={minPrice}
            onChange={({ detail }) => setMinPrice(detail.value)}
            type="number"
            disabled={disabled}
          />
        </FormField>
        
        <FormField label="Minimum Volume">
          <Input
            value={minVolume}
            onChange={({ detail }) => setMinVolume(detail.value)}
            type="number"
            disabled={disabled}
          />
        </FormField>
        
        <FormField label="Minimum Market Cap ($)">
          <Input
            value={minMarketCap}
            onChange={({ detail }) => setMinMarketCap(detail.value)}
            type="number"
            disabled={disabled}
          />
        </FormField>
        
        <FormField label="Number of Results">
          <Input
            value={topN}
            onChange={({ detail }) => setTopN(detail.value)}
            type="number"
            disabled={disabled}
          />
        </FormField>
      </SpaceBetween>
    </Form>
  );
}
```


### Results Table Component

```typescript
// components/ResultsTable.tsx
import { Table, Box, SpaceBetween, Header } from '@cloudscape-design/components';
import { ScanResponse } from '../types';

interface Props {
  data: ScanResponse;
}

export default function ResultsTable({ data }: Props) {
  return (
    <SpaceBetween size="l">
      <Box>
        <SpaceBetween size="xs">
          <div>Scan Time: {new Date(data.scan_time).toLocaleString()}</div>
          <div>Stocks Analyzed: {data.stocks_analyzed}</div>
          {data.message && <div>{data.message}</div>}
        </SpaceBetween>
      </Box>
      
      <Table
        columnDefinitions={[
          {
            id: 'ticker',
            header: 'Ticker',
            cell: item => item.ticker,
            sortingField: 'ticker'
          },
          {
            id: 'price',
            header: 'Current Price',
            cell: item => `$${item.current_price.toFixed(2)}`,
            sortingField: 'current_price'
          },
          {
            id: 'sma20',
            header: '20-Day SMA',
            cell: item => `$${item.sma_20.toFixed(2)}`,
            sortingField: 'sma_20'
          },
          {
            id: 'sma50',
            header: '50-Day SMA',
            cell: item => `$${item.sma_50.toFixed(2)}`,
            sortingField: 'sma_50'
          },
          {
            id: 'score',
            header: 'Bullish Score',
            cell: item => item.score.toFixed(2),
            sortingField: 'score'
          }
        ]}
        items={data.results}
        loadingText="Loading results"
        sortingDisabled={false}
        empty={
          <Box textAlign="center" color="inherit">
            <b>No results</b>
            <Box padding={{ bottom: 's' }} variant="p" color="inherit">
              No stocks matched the specified criteria.
            </Box>
          </Box>
        }
        header={<Header>Top Bullish Stocks</Header>}
      />
    </SpaceBetween>
  );
}
```


### API Service

```typescript
// services/api.ts
import { ScanFilters, ScanResponse } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export async function scanStocks(filters: ScanFilters): Promise<ScanResponse> {
  const params = new URLSearchParams({
    min_price: filters.min_price.toString(),
    min_volume: filters.min_volume.toString(),
    min_market_cap: filters.min_market_cap.toString(),
    top_n: filters.top_n.toString()
  });
  
  const response = await fetch(`${API_BASE_URL}/api/scan?${params}`);
  
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Scan failed');
  }
  
  return response.json();
}
```

## Configuration Management

### Environment Variables

**Backend (.env)**:
```
POLYGON_API_TOKEN=your_token_here
CACHE_DIR=./cache
CACHE_TTL_HOURS=24
LOG_LEVEL=INFO
DEFAULT_MIN_PRICE=5.0
DEFAULT_MIN_VOLUME=100000
DEFAULT_MIN_MARKET_CAP=100000000
DEFAULT_TOP_N=10
RATE_LIMIT_PER_MINUTE=5
```

**Frontend (.env)**:
```
VITE_API_URL=http://localhost:8000
```

### Configuration Loading

```python
# backend/config.py
from pydantic import BaseSettings

class Settings(BaseSettings):
    polygon_api_token: str
    cache_dir: str = "./cache"
    cache_ttl_hours: int = 24
    log_level: str = "INFO"
    default_min_price: float = 5.0
    default_min_volume: int = 100000
    default_min_market_cap: float = 100000000.0
    default_top_n: int = 10
    rate_limit_per_minute: int = 5
    
    class Config:
        env_file = ".env"

settings = Settings()
```


## Error Handling

### Backend Error Handling Strategy

1. **API Errors**: 
   - Catch requests exceptions
   - Log error with timestamp and details
   - Return 500 with descriptive message
   - Implement retry logic for transient failures

2. **Validation Errors**:
   - Use Pydantic for automatic validation
   - Return 400 with field-specific errors
   - Log validation failures

3. **Cache Errors**:
   - Handle file I/O errors gracefully
   - Fall through to API call if cache fails
   - Log cache failures but don't fail request

4. **Calculation Errors**:
   - Validate input data before calculations
   - Exclude problematic stocks, continue with others
   - Log exclusions with reason

### Frontend Error Handling Strategy

1. **Network Errors**:
   - Catch fetch failures
   - Display user-friendly error message in CloudScape Alert
   - Log errors to console

2. **Validation Errors**:
   - Validate input fields before submission
   - Show inline validation errors
   - Disable submit button for invalid input

3. **API Errors**:
   - Parse error responses
   - Display error message in Alert component
   - Allow user to retry

### Logging Strategy

```python
# backend/logging_config.py
import logging
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scanner.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
```

**Log Events**:
- Incoming API requests (method, path, parameters)
- API responses (status code, processing time)
- External API calls (URL, response time)
- Cache hits and misses
- Stock exclusions (ticker, reason)
- Errors (full exception details)


## Performance Considerations

### Optimization Strategies

1. **Caching**:
   - 24-hour TTL reduces API calls by ~95% during development
   - Cache ticker list once, reuse for all scans
   - Cache price history per ticker, reuse across scans

2. **Parallel Processing** (Future Enhancement):
   - Current: Sequential processing of stocks
   - Future: Use `asyncio` to fetch multiple price histories concurrently
   - Expected improvement: 3-5x faster for large universe

3. **Data Limiting**:
   - Limit initial universe to 100-200 tickers for MVP
   - Request only 60 days of price data (sufficient for 50-day SMA)
   - Apply filters early to reduce downstream processing

4. **API Rate Limiting**:
   - Implement simple rate limiter (5 requests/minute for free tier)
   - Use sleep/wait between requests if needed
   - Cached data eliminates most rate limit concerns

### Expected Performance

**With Cold Cache** (first run):
- Ticker list: ~2 seconds
- Price history per stock: ~0.5 seconds
- 100 stocks: ~50 seconds
- Exceeds 30-second target but acceptable for MVP

**With Warm Cache** (subsequent runs):
- Ticker list: <0.1 seconds (cached)
- Price history per stock: <0.01 seconds (cached)
- 100 stocks: ~1-2 seconds total
- Well under 30-second target

### Performance Monitoring

```python
import time

class PerformanceMonitor:
    def __init__(self):
        self.timings = {}
    
    def start(self, operation: str):
        self.timings[operation] = time.time()
    
    def end(self, operation: str):
        if operation in self.timings:
            duration = time.time() - self.timings[operation]
            logging.info(f"{operation} took {duration:.2f}s")
            return duration
```


## Project Structure

### Backend Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── config.py               # Configuration and environment variables
├── models.py               # Pydantic data models
├── api/
│   └── routes.py          # API endpoint definitions
├── services/
│   ├── polygon_client.py  # Polygon.io API integration
│   ├── cache_manager.py   # File-based caching
│   ├── universe_filter.py # Stock filtering logic
│   ├── sma_calculator.py  # SMA calculations
│   ├── scoring_engine.py  # Bullish scoring logic
│   └── result_ranker.py   # Ranking and selection
├── utils/
│   ├── rate_limiter.py    # API rate limiting
│   └── logging_config.py  # Logging configuration
├── cache/                  # Cache directory (gitignored)
├── requirements.txt        # Python dependencies
└── .env                    # Environment variables (gitignored)
```

### Frontend Structure

```
frontend/
├── src/
│   ├── main.tsx           # Application entry point
│   ├── App.tsx            # Main application component
│   ├── components/
│   │   ├── ScanForm.tsx   # Filter input form
│   │   ├── ResultsTable.tsx # Results display
│   │   └── LoadingState.tsx # Loading indicator
│   ├── services/
│   │   └── api.ts         # API client
│   ├── types/
│   │   └── index.ts       # TypeScript interfaces
│   └── styles/
│       └── index.css      # Global styles
├── package.json           # Node dependencies
├── vite.config.ts         # Vite configuration
├── tsconfig.json          # TypeScript configuration
└── .env                   # Environment variables (gitignored)
```


## Deployment and Development

### Local Development Setup

**Backend**:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your Polygon.io API token
uvicorn main:app --reload --port 8000
```

**Frontend**:
```bash
cd frontend
npm install
cp .env.example .env
# Edit .env if needed
npm run dev
```

### Dependencies

**Backend requirements.txt**:
```
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.0
pydantic-settings==2.1.0
requests==2.31.0
python-dotenv==1.0.0
```

**Frontend package.json**:
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "@cloudscape-design/components": "^3.0.0",
    "@cloudscape-design/global-styles": "^1.0.0"
  },
  "devDependencies": {
    "vite": "^5.0.0",
    "typescript": "^5.0.0",
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0"
  }
}
```

### Testing Strategy

**Unit Tests**:
- Test each component in isolation
- Mock external dependencies (Polygon API, file system)
- Focus on business logic correctness

**Integration Tests**:
- Test complete scan workflow with cached data
- Verify API endpoint responses
- Test error handling paths

**Test Frameworks**:
- Backend: `pytest` with `pytest-asyncio`
- Frontend: `vitest` with `@testing-library/react`


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: API Error Logging and Propagation

*For any* API error response from Polygon.io, the Polygon_Client SHALL log the error message with timestamp and return an error response to the caller.

**Validates: Requirements 1.4**

### Property 2: Rate Limiting Compliance

*For any* sequence of API requests within a time window, the Polygon_Client SHALL never exceed the configured rate limit threshold.

**Validates: Requirements 1.5**

### Property 3: Cache Storage Completeness

*For any* successful API response from Polygon.io, the Cache_Manager SHALL store the response data in a local file with a current timestamp.

**Validates: Requirements 2.1**

### Property 4: Cache-First Lookup

*For any* data request, the Cache_Manager SHALL check for valid cached data before making an API call.

**Validates: Requirements 2.2**

### Property 5: Cache Timestamp Presence

*For any* cached data file created by the Cache_Manager, the file SHALL contain a timestamp field indicating when the data was cached.

**Validates: Requirements 2.3**

### Property 6: Cache Validity by Age

*For any* cached data with a timestamp less than 24 hours old, the Cache_Manager SHALL return the cached data without making an API call.

**Validates: Requirements 2.4**


### Property 7: Cache Invalidation by Age

*For any* cached data with a timestamp 24 hours or older, the Cache_Manager SHALL fetch fresh data from the API rather than returning the stale cached data.

**Validates: Requirements 2.5**

### Property 8: Comprehensive Universe Filtering

*For any* stock list and filter criteria (price, volume, market cap), the Universe_Filter SHALL return only stocks that meet ALL specified criteria, and all returned stocks SHALL satisfy every filter condition.

**Validates: Requirements 3.1, 3.2, 3.3, 3.5**

### Property 9: SMA Calculation Correctness

*For any* price history with at least N days of data, the SMA_Calculator SHALL compute the N-day SMA as the arithmetic mean of the most recent N closing prices, rounded to two decimal places.

**Validates: Requirements 4.1, 4.2, 4.3, 4.5**

### Property 10: Price Above 20-Day SMA Scoring

*For any* stock where the current price exceeds the 20-day SMA, the Scoring_Engine SHALL assign positive points for this criterion.

**Validates: Requirements 5.1**

### Property 11: Price Above 50-Day SMA Scoring

*For any* stock where the current price exceeds the 50-day SMA, the Scoring_Engine SHALL assign positive points for this criterion.

**Validates: Requirements 5.2**

### Property 12: Golden Cross Scoring

*For any* stock where the 20-day SMA exceeds the 50-day SMA, the Scoring_Engine SHALL assign positive points for the golden cross condition.

**Validates: Requirements 5.3**


### Property 13: Score Aggregation

*For any* stock with individual scoring criterion values, the Scoring_Engine SHALL calculate the total score as the sum of all individual criterion scores.

**Validates: Requirements 5.4**

### Property 14: Score Normalization Range

*For any* calculated raw score, the Scoring_Engine SHALL normalize it to a value in the range [0.00, 100.00].

**Validates: Requirements 5.5**

### Property 15: Descending Score Sort Order

*For any* list of scored stocks, the Result_Ranker SHALL produce a sorted list where each stock's score is greater than or equal to the next stock's score.

**Validates: Requirements 6.1**

### Property 16: Top N Selection Size

*For any* sorted stock list and positive integer N, the Result_Ranker SHALL return exactly min(N, list_length) stocks.

**Validates: Requirements 6.2**

### Property 17: Result Completeness

*For any* result returned by the Result_Ranker, the result SHALL include ticker symbol, current price, 20-day SMA, 50-day SMA, and score fields.

**Validates: Requirements 6.4**

### Property 18: Query Parameter Parsing

*For any* valid query parameter values provided to the /api/scan endpoint, the Backend_API SHALL correctly parse and apply them to the scan filters.

**Validates: Requirements 7.2, 7.3**

### Property 19: JSON Response Format

*For any* scan results returned by the Backend_API, the response SHALL be valid JSON conforming to the ScanResponse schema.

**Validates: Requirements 7.4**


### Property 20: HTTP Error Response Format

*For any* error condition during scan processing, the Backend_API SHALL return an appropriate HTTP error status code with an error message in the response body.

**Validates: Requirements 7.5**

### Property 21: Results Rendering in CloudScape Table

*For any* non-empty result set received by the Frontend_UI, the results SHALL be rendered in an AWS CloudScape table component with all required columns visible.

**Validates: Requirements 8.6**

### Property 22: Error Display in Alert Component

*For any* error that occurs during a scan operation, the Frontend_UI SHALL display an error message using the AWS CloudScape alert component.

**Validates: Requirements 8.7**

### Property 23: API Error Logging

*For any* API error that occurs, the Stock_Scanner SHALL create a log entry containing the error message and timestamp.

**Validates: Requirements 10.1**

### Property 24: Stock Exclusion Logging

*For any* stock excluded due to insufficient data, the Stock_Scanner SHALL create a log entry containing the ticker symbol and exclusion reason.

**Validates: Requirements 10.2**

### Property 25: Request Logging Completeness

*For any* incoming HTTP request to the Backend_API, a log entry SHALL be created containing the request method, path, and query parameters.

**Validates: Requirements 10.3**

### Property 26: Response Logging Completeness

*For any* HTTP response sent by the Backend_API, a log entry SHALL be created containing the response status code and processing time.

**Validates: Requirements 10.4**

### Property 27: Critical Error Response

*For any* critical error that prevents a scan from completing, the Backend_API SHALL return an HTTP 500 status code with an error description in the response body.

**Validates: Requirements 10.5**


## Security Considerations

### API Token Management
- Store Polygon.io API token in environment variables, never in code
- Add .env files to .gitignore to prevent accidental commits
- Use environment-specific tokens for development vs production

### Input Validation
- Validate all query parameters using Pydantic models
- Enforce positive values for numeric inputs
- Set maximum limits to prevent resource exhaustion (e.g., top_n <= 100)

### CORS Configuration
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Frontend dev server
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)
```

### Rate Limiting
- Implement rate limiting to protect Polygon.io API quota
- Consider adding endpoint rate limiting for production deployment

### File System Security
- Restrict cache directory permissions
- Validate cache file paths to prevent directory traversal
- Limit cache directory size to prevent disk exhaustion

## Future Enhancements

### Phase 2 Improvements

1. **Additional Technical Indicators**:
   - RSI (Relative Strength Index)
   - MACD (Moving Average Convergence Divergence)
   - Volume trend analysis

2. **Database Integration**:
   - Replace file cache with Redis or PostgreSQL
   - Store historical scan results
   - Enable result comparison over time

3. **Asynchronous Processing**:
   - Use `asyncio` for concurrent API calls
   - Implement task queue for background scans
   - WebSocket support for real-time updates

4. **Enhanced Filtering**:
   - Sector and industry filters
   - Custom scoring weights
   - Save and reuse filter presets


5. **Visualization**:
   - Price and SMA charts using Chart.js or Recharts
   - Historical score trends
   - Comparison views

6. **User Features**:
   - Watchlists and favorites
   - Email/SMS alerts for high-scoring stocks
   - Export results to CSV/Excel

7. **Performance Optimization**:
   - Incremental updates (only fetch new data)
   - Intelligent caching strategies
   - CDN for frontend assets

### Production Readiness Checklist

- [ ] Comprehensive error handling for all edge cases
- [ ] Production-grade logging with log rotation
- [ ] Monitoring and alerting (e.g., Sentry for error tracking)
- [ ] API rate limiting and quota management
- [ ] Database connection pooling
- [ ] Load testing and performance benchmarking
- [ ] Security audit (OWASP Top 10)
- [ ] CI/CD pipeline setup
- [ ] Docker containerization
- [ ] Kubernetes deployment configuration
- [ ] Backup and disaster recovery procedures
- [ ] API documentation (OpenAPI/Swagger)
- [ ] User documentation and help guides

## Implementation Timeline (2-Hour Constraint)

### Hour 1: Backend Core (60 minutes)

1. **Minutes 0-15**: Project setup
   - Create directory structure
   - Initialize Python virtual environment
   - Install dependencies
   - Create .env file with API token

2. **Minutes 15-30**: Core components
   - Implement CacheManager
   - Implement PolygonClient
   - Test API connectivity with cache

3. **Minutes 30-45**: Business logic
   - Implement SMACalculator
   - Implement ScoringEngine
   - Implement UniverseFilter and ResultRanker

4. **Minutes 45-60**: API endpoint
   - Create FastAPI application
   - Implement /api/scan endpoint
   - Wire up all components in scan workflow
   - Manual testing with Postman/curl


### Hour 2: Frontend (60 minutes)

1. **Minutes 60-75**: Project setup
   - Initialize React project with Vite
   - Install CloudScape components
   - Create basic project structure
   - Set up TypeScript interfaces

2. **Minutes 75-90**: Components
   - Create ScanForm component with input fields
   - Create ResultsTable component with CloudScape table
   - Create LoadingState component

3. **Minutes 90-105**: Integration
   - Create API service module
   - Wire up App component with state management
   - Connect form submission to API
   - Handle loading and error states

4. **Minutes 105-120**: Testing and polish
   - End-to-end testing of complete flow
   - Fix any bugs
   - Basic styling adjustments
   - Verify all requirements are met

### Time-Saving Strategies

1. **Use Defaults**: Don't spend time on configuration—use sensible defaults
2. **Skip Tests Initially**: Focus on working code; add tests after MVP validation
3. **Minimal Styling**: Use CloudScape defaults; no custom CSS
4. **Copy-Paste Friendly**: Use code snippets from this design document
5. **Cache Early**: Pre-cache ticker list and sample price data before demo
6. **Limit Universe**: Test with 20-50 stocks, not 1000s
7. **Mock When Needed**: Use mock data if API calls are slow
8. **Skip Edge Cases**: Handle happy path thoroughly; minimal error handling

## Conclusion

This design provides a complete blueprint for implementing the Bullish Stock Scanner MVP within the 2-hour constraint. The architecture prioritizes simplicity through file-based caching, synchronous processing, and minimal dependencies. All components are clearly defined with interfaces, algorithms, and implementation notes.

The correctness properties map directly to the acceptance criteria, providing a clear testing strategy. The frontend uses AWS CloudScape components for rapid UI development, while the FastAPI backend provides a clean REST interface.

By following the hour-by-hour implementation timeline and leveraging the provided code snippets, a developer can build a working MVP that satisfies all functional requirements while staying within the tight time constraint.
