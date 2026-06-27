# Implementation Plan: Bullish Stock Scanner MVP

## Overview

This plan breaks down the implementation into discrete 2-hour tasks, with Hour 1 focused on backend development (FastAPI server, Polygon.io integration, caching, and analysis logic) and Hour 2 focused on frontend development (React app with CloudScape components). The implementation prioritizes working functionality using file-based caching to minimize API calls and enable rapid iteration.

## Tasks

### Hour 1: Backend Development

- [x] 1. Set up backend project structure and dependencies
  - Create `backend/` directory with subdirectories: `api/`, `services/`, `utils/`, `cache/`
  - Create `requirements.txt` with dependencies: `fastapi`, `uvicorn`, `requests`, `pydantic`, `python-dotenv`
  - Create `.env.example` file with required environment variables
  - Create `backend/config.py` for environment variable loading using Pydantic BaseSettings
  - Create `backend/models.py` with data models: `StockPrice`, `StockAnalysis`, `ScanRequest`, `ScanResponse`, `CacheEntry`
  - _Requirements: 9.3, 9.5_

- [x] 2. Implement core utility components
  - [x] 2.1 Implement Cache Manager with file-based caching
    - Create `backend/services/cache_manager.py` with `CacheManager` class
    - Implement `get(key)` method to retrieve cached data with timestamp validation
    - Implement `set(key, data)` method to store data with current timestamp
    - Implement `_is_valid(cache_entry)` method to check 24-hour TTL
    - Use SHA256 hash of cache key as filename
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  
  - [x] 2.2 Implement Rate Limiter
    - Create `backend/utils/rate_limiter.py` with `RateLimiter` class
    - Track timestamps of API calls
    - Implement sleep/wait logic to enforce rate limits (5 requests/minute)
    - _Requirements: 1.5_
  
  - [x] 2.3 Configure logging
    - Create `backend/utils/logging_config.py`
    - Configure logging with timestamp, level, and message formatting
    - Set up file and console handlers
    - _Requirements: 10.1, 10.2, 10.3, 10.4_

- [x] 3. Implement Polygon.io API client
  - [x] 3.1 Create Polygon Client with authentication and error handling
    - Create `backend/services/polygon_client.py` with `PolygonClient` class
    - Implement `__init__` with API token and rate limiter initialization
    - Implement `_make_request(url, params)` with authentication, error handling, and retry logic
    - Implement `get_tickers(market)` to retrieve ticker list from Polygon.io
    - Implement `get_price_history(ticker, days)` to retrieve price history
    - Handle API errors with logging and appropriate error responses
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

- [x] 4. Implement business logic components
  - [x] 4.1 Implement Universe Filter
    - Create `backend/services/universe_filter.py` with `UniverseFilter` class
    - Implement `filter(stocks, min_price, min_volume, min_market_cap)` method
    - Apply filters sequentially and return list of qualifying tickers
    - Log count of stocks excluded by each filter
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_
  
  - [x] 4.2 Implement SMA Calculator
    - Create `backend/services/sma_calculator.py` with `SMACalculator` class
    - Implement `calculate_sma(prices, period)` to calculate Simple Moving Average
    - Implement `calculate_stock_smas(price_history)` to calculate both 20-day and 50-day SMAs
    - Return None if insufficient data (less than 50 days)
    - Round results to 2 decimal places
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_
  
  - [x] 4.3 Implement Scoring Engine
    - Create `backend/services/scoring_engine.py` with `ScoringEngine` class
    - Implement `calculate_score(current_price, sma_20, sma_50)` method
    - Assign points for: price > 20-day SMA, price > 50-day SMA, 20-day SMA > 50-day SMA
    - Normalize score to 0-100 scale
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_
  
  - [x] 4.4 Implement Result Ranker
    - Create `backend/services/result_ranker.py` with `ResultRanker` class
    - Implement `rank_and_select(analyses, top_n)` method
    - Sort stocks by score in descending order
    - Return top N results
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 5. Implement scan workflow orchestration
  - [x] 5.1 Create scan workflow function
    - Create `backend/api/routes.py`
    - Implement `execute_scan(min_price, min_volume, min_market_cap, top_n)` function
    - Orchestrate: get ticker list (with caching), apply filters, analyze stocks (with caching), rank results
    - Handle stock exclusions due to insufficient data
    - Log progress at each step
    - _Requirements: 1.2, 1.3, 2.1, 2.2, 3.5, 4.4, 5.4, 6.4_

- [x] 6. Implement FastAPI endpoints and server
  - [x] 6.1 Create API endpoint for stock scanning
    - Create `backend/main.py` with FastAPI app initialization
    - Implement `GET /api/scan` endpoint with query parameters
    - Validate query parameters using FastAPI Query
    - Call `execute_scan` workflow function
    - Return `ScanResponse` with results, scan_time, stocks_analyzed, and message
    - Handle errors and return appropriate HTTP status codes (400, 500)
    - Log requests and responses with timing information
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 10.3, 10.4, 10.5_

- [x] 7. Checkpoint - Test backend with sample request
  - Start FastAPI server with `uvicorn backend.main:app --reload`
  - Test `/api/scan` endpoint using browser or curl
  - Verify caching behavior (check cache directory for files)
  - Verify logging output
  - Ensure all tests pass, ask the user if questions arise.

### Hour 2: Frontend Development

- [x] 8. Set up frontend project structure and dependencies
  - Create `frontend/` directory
  - Initialize React project with Vite: `npm create vite@latest frontend -- --template react-ts`
  - Install CloudScape dependencies: `@cloudscape-design/components`, `@cloudscape-design/global-styles`
  - Create `.env.example` with `VITE_API_URL` variable
  - Create `frontend/src/types/index.ts` with TypeScript interfaces: `StockAnalysis`, `ScanResponse`, `ScanFilters`
  - _Requirements: 8.1, 8.2, 8.3, 9.3_

- [x] 9. Implement API service layer
  - [x] 9.1 Create API client
    - Create `frontend/src/services/api.ts`
    - Implement `scanStocks(filters: ScanFilters)` function using fetch API
    - Build query parameters from filters
    - Handle HTTP errors and parse error responses
    - Return typed `ScanResponse`
    - _Requirements: 7.1, 8.4_

- [x] 10. Implement UI components
  - [x] 10.1 Create Scan Form component
    - Create `frontend/src/components/ScanForm.tsx`
    - Implement form with CloudScape components: Form, FormField, Input, Button
    - Add input fields for: min_price, min_volume, min_market_cap, top_n
    - Set default values matching backend defaults
    - Handle form submission and validation
    - Disable inputs when loading
    - _Requirements: 8.2, 8.3_
  
  - [x] 10.2 Create Results Table component
    - Create `frontend/src/components/ResultsTable.tsx`
    - Implement table with CloudScape Table component
    - Define columns: ticker, current_price, sma_20, sma_50, score
    - Format prices with 2 decimal places
    - Display scan metadata: scan_time, stocks_analyzed, message
    - Handle empty results state
    - _Requirements: 8.1, 8.6_
  
  - [x] 10.3 Create Loading State component
    - Create `frontend/src/components/LoadingState.tsx`
    - Implement loading indicator using CloudScape Spinner
    - Display loading message
    - _Requirements: 8.5_

- [x] 11. Implement main application component
  - [x] 11.1 Create App component with state management
    - Create `frontend/src/App.tsx`
    - Set up state for: loading, results, error
    - Implement `handleScan` function to call API service
    - Use CloudScape AppLayout and ContentLayout for structure
    - Integrate ScanForm, LoadingState, ResultsTable, and Alert components
    - Handle loading, error, and success states
    - _Requirements: 8.2, 8.3, 8.4, 8.5, 8.6, 8.7_
  
  - [x] 11.2 Configure main entry point
    - Update `frontend/src/main.tsx` to import CloudScape global styles
    - Render App component
    - _Requirements: 8.1_

- [x] 12. Integration and final testing
  - [x] 12.1 Configure CORS in backend
    - Add CORS middleware to FastAPI app in `backend/main.py`
    - Allow requests from frontend origin (http://localhost:5173 for Vite)
    - _Requirements: 7.4, 8.4_
  
  - [x] 12.2 Test end-to-end workflow
    - Start backend server: `uvicorn backend.main:app --reload`
    - Start frontend dev server: `npm run dev`
    - Test complete workflow: enter filters, click scan, view results
    - Test error handling: invalid inputs, API errors
    - Test loading states
    - Verify caching improves subsequent scan performance
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5, 8.6, 8.7, 9.1, 9.2_

- [x] 13. Final checkpoint - Verify MVP functionality
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- This is a rapid MVP implementation focused on core functionality
- File-based caching minimizes API calls during development and testing
- Error handling is simplified but sufficient for MVP validation
- Tasks are sequenced for incremental validation: backend first, then frontend
- Each major component is tested before moving to the next
- The 2-hour constraint is aggressive but achievable with focused execution
- Backend uses Python/FastAPI with synchronous processing for simplicity
- Frontend uses React with TypeScript and CloudScape for professional UI
- No property-based tests are included as the design focuses on data processing and UI rendering rather than algorithmic correctness

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1"] },
    { "id": 1, "tasks": ["2.1", "2.2", "2.3"] },
    { "id": 2, "tasks": ["3.1"] },
    { "id": 3, "tasks": ["4.1", "4.2", "4.3", "4.4"] },
    { "id": 4, "tasks": ["5.1"] },
    { "id": 5, "tasks": ["6.1"] },
    { "id": 6, "tasks": ["8"] },
    { "id": 7, "tasks": ["9.1"] },
    { "id": 8, "tasks": ["10.1", "10.2", "10.3"] },
    { "id": 9, "tasks": ["11.1"] },
    { "id": 10, "tasks": ["11.2"] },
    { "id": 11, "tasks": ["12.1"] },
    { "id": 12, "tasks": ["12.2"] }
  ]
}
```
