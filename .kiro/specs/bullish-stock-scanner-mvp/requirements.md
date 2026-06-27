# Requirements Document

## Introduction

The Bullish Stock Scanner MVP is a web application that identifies and ranks bullish stock opportunities from a filtered universe of stocks. The system integrates with the Polygon.io REST API to retrieve market data, applies technical analysis using Simple Moving Averages (SMAs), scores stocks based on bullish criteria, and presents the top-ranked results. The MVP prioritizes speed and simplicity, utilizing file-based caching to optimize API usage and targeting a 2-hour implementation constraint.

## Glossary

- **Stock_Scanner**: The complete web application system including backend and frontend
- **Backend_API**: The FastAPI server that processes stock data and exposes endpoints
- **Frontend_UI**: The React application using AWS CloudScape components for user interface
- **Polygon_Client**: The component responsible for communicating with Polygon.io REST API
- **Cache_Manager**: The component that manages file-based caching of API responses
- **Universe_Filter**: The component that filters stocks based on basic criteria (price, volume, market cap)
- **SMA_Calculator**: The component that calculates Simple Moving Averages for stock prices
- **Scoring_Engine**: The component that assigns bullish scores to stocks based on technical criteria
- **Result_Ranker**: The component that sorts and selects the top N stocks by score
- **Polygon_Token**: The API authentication token for Polygon.io

## Requirements

### Requirement 1: API Integration and Data Retrieval

**User Story:** As a trader, I want the system to retrieve real-time stock data from Polygon.io, so that I can analyze current market conditions.

#### Acceptance Criteria

1. THE Polygon_Client SHALL authenticate requests using the Polygon_Token
2. WHEN stock data is requested, THE Polygon_Client SHALL retrieve ticker lists from the Polygon.io REST API
3. WHEN stock data is requested, THE Polygon_Client SHALL retrieve price history for specified tickers from the Polygon.io REST API
4. IF the Polygon.io API returns an error, THEN THE Polygon_Client SHALL log the error and return an error response to the caller
5. THE Polygon_Client SHALL include rate limiting logic to prevent exceeding API quota limits

### Requirement 2: File-Based Caching

**User Story:** As a system operator, I want API responses to be cached locally, so that the system minimizes redundant API calls and improves performance.

#### Acceptance Criteria

1. WHEN the Polygon_Client retrieves data from Polygon.io, THE Cache_Manager SHALL store the response in a local file
2. WHEN data is requested, THE Cache_Manager SHALL check if valid cached data exists before making an API call
3. THE Cache_Manager SHALL include timestamps in cached files to track data freshness
4. THE Cache_Manager SHALL use cache data if it is less than 24 hours old
5. IF cached data is older than 24 hours, THEN THE Cache_Manager SHALL retrieve fresh data from the API

### Requirement 3: Universe Filtering

**User Story:** As a trader, I want to filter the stock universe based on basic criteria, so that I focus only on liquid and tradable stocks.

#### Acceptance Criteria

1. THE Universe_Filter SHALL filter stocks by minimum price threshold
2. THE Universe_Filter SHALL filter stocks by minimum average daily volume
3. THE Universe_Filter SHALL filter stocks by minimum market capitalization
4. WHERE a filter parameter is not specified, THE Universe_Filter SHALL use default values (price > $5, volume > 100K shares, market cap > $100M)
5. WHEN filtering is complete, THE Universe_Filter SHALL return a list of ticker symbols that meet all criteria

### Requirement 4: Simple Moving Average Calculation

**User Story:** As a trader, I want the system to calculate Simple Moving Averages for stocks, so that I can identify trend signals.

#### Acceptance Criteria

1. THE SMA_Calculator SHALL calculate the 20-day Simple Moving Average for each stock
2. THE SMA_Calculator SHALL calculate the 50-day Simple Moving Average for each stock
3. WHEN calculating SMAs, THE SMA_Calculator SHALL use closing prices from the price history
4. IF insufficient price history is available for a calculation, THEN THE SMA_Calculator SHALL exclude that stock from results
5. THE SMA_Calculator SHALL return SMA values with two decimal precision

### Requirement 5: Bullish Scoring

**User Story:** As a trader, I want stocks to be scored based on bullish technical indicators, so that I can identify the most promising opportunities.

#### Acceptance Criteria

1. THE Scoring_Engine SHALL assign positive points when the current price is above the 20-day SMA
2. THE Scoring_Engine SHALL assign positive points when the current price is above the 50-day SMA
3. THE Scoring_Engine SHALL assign positive points when the 20-day SMA is above the 50-day SMA (golden cross condition)
4. THE Scoring_Engine SHALL calculate a total score for each stock by summing individual criteria scores
5. THE Scoring_Engine SHALL normalize scores to a 0-100 scale

### Requirement 6: Result Ranking and Selection

**User Story:** As a trader, I want to see the top-ranked bullish stocks, so that I can focus on the best opportunities.

#### Acceptance Criteria

1. THE Result_Ranker SHALL sort stocks by score in descending order
2. THE Result_Ranker SHALL select the top N stocks from the sorted list
3. WHERE N is not specified, THE Result_Ranker SHALL default to returning the top 10 stocks
4. THE Result_Ranker SHALL include ticker symbol, current price, SMAs, and score in each result
5. WHEN no stocks meet the criteria, THE Result_Ranker SHALL return an empty list with an informational message

### Requirement 7: Backend API Endpoints

**User Story:** As a frontend developer, I want well-defined API endpoints, so that I can retrieve and display stock data.

#### Acceptance Criteria

1. THE Backend_API SHALL provide a GET endpoint at /api/scan that returns bullish stock results
2. THE Backend_API SHALL accept optional query parameters for universe filters (min_price, min_volume, min_market_cap)
3. THE Backend_API SHALL accept an optional query parameter for the number of top results (top_n)
4. WHEN the /api/scan endpoint is called, THE Backend_API SHALL return JSON-formatted results
5. IF an error occurs during processing, THEN THE Backend_API SHALL return an appropriate HTTP error code and error message

### Requirement 8: Frontend User Interface

**User Story:** As a trader, I want a clean and intuitive interface to view scan results, so that I can quickly assess bullish opportunities.

#### Acceptance Criteria

1. THE Frontend_UI SHALL display a table showing the top-ranked stocks with columns for ticker, price, 20-day SMA, 50-day SMA, and score
2. THE Frontend_UI SHALL provide input fields for universe filter parameters
3. THE Frontend_UI SHALL provide a button to trigger the stock scan
4. WHEN the scan button is clicked, THE Frontend_UI SHALL call the Backend_API /api/scan endpoint
5. WHILE the scan is processing, THE Frontend_UI SHALL display a loading indicator
6. WHEN results are received, THE Frontend_UI SHALL render the results table using AWS CloudScape table component
7. IF an error occurs, THEN THE Frontend_UI SHALL display an error message using AWS CloudScape alert component

### Requirement 9: Performance and Implementation Constraints

**User Story:** As a developer, I want the MVP to be implementable within 2 hours, so that we can validate the concept quickly.

#### Acceptance Criteria

1. THE Stock_Scanner SHALL complete a full scan of up to 100 stocks within 30 seconds
2. THE Backend_API SHALL use file-based caching to minimize API calls during development and testing
3. THE Stock_Scanner SHALL use simplified data models and avoid complex database schemas
4. THE Stock_Scanner SHALL prioritize working functionality over comprehensive error handling and edge cases
5. THE Stock_Scanner SHALL use environment variables for configuration (Polygon_Token, cache directory, default filters)

### Requirement 10: Error Handling and Logging

**User Story:** As a developer, I want basic error handling and logging, so that I can troubleshoot issues during development.

#### Acceptance Criteria

1. WHEN an API error occurs, THE Stock_Scanner SHALL log the error message with timestamp
2. WHEN a stock is excluded due to insufficient data, THE Stock_Scanner SHALL log the ticker symbol and reason
3. THE Backend_API SHALL log incoming requests with method, path, and parameters
4. THE Backend_API SHALL log response status codes and processing time
5. IF a critical error prevents the scan from completing, THEN THE Backend_API SHALL return a 500 status code with an error description
