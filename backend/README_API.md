# Backend API Documentation

## Overview

The Bullish Stock Scanner backend provides a REST API for identifying and ranking bullish stock opportunities based on technical analysis.

## Running the Server

### Prerequisites

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
# Copy the example file
copy .env.example .env

# Edit .env and add your actual POLYGON_TOKEN
```

### Start the Development Server

```bash
# From the backend directory
uvicorn main:app --reload --port 8000

# Or from the project root
uvicorn backend.main:app --reload --port 8000
```

The API will be available at:
- **API Base**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc (ReDoc)

## API Endpoints

### GET /api/scan

Execute stock scan and return top-ranked bullish stocks.

**Query Parameters:**
- `min_price` (float, optional): Minimum stock price in dollars (default: 5.0)
- `min_volume` (int, optional): Minimum average daily volume (default: 100,000)
- `min_market_cap` (float, optional): Minimum market cap in dollars (default: $100M)
- `top_n` (int, optional): Number of top results to return (default: 10, max: 100)

**Example Request:**
```bash
curl "http://localhost:8000/api/scan?min_price=10&min_volume=500000&top_n=5"
```

**Example Response (200 OK):**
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
  "scan_time": "2024-01-15T10:30:00.123456",
  "stocks_analyzed": 1,
  "message": null
}
```

**Error Responses:**
- `400 Bad Request`: Invalid query parameters
- `422 Unprocessable Entity`: Parameter validation failed
- `500 Internal Server Error`: Server error (API failures, configuration issues)

### GET /

Root endpoint providing API information and links to documentation.

**Example Response:**
```json
{
  "name": "Bullish Stock Scanner API",
  "version": "1.0.0",
  "description": "Identifies and ranks bullish stock opportunities using technical analysis",
  "endpoints": {
    "/api/scan": "Execute stock scan with customizable filters",
    "/docs": "Interactive API documentation (Swagger UI)",
    "/redoc": "Alternative API documentation (ReDoc)"
  }
}
```

### GET /health

Health check endpoint for monitoring service status.

**Example Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.123456",
  "service": "bullish-stock-scanner"
}
```

## Logging

The API logs all requests, responses, and errors with timing information:

**Request Log Format:**
```
[REQUEST] GET /api/scan - Parameters: min_price=$5.0, min_volume=100000, min_market_cap=$100000000.0, top_n=10
```

**Response Log Format:**
```
[RESPONSE] 200 OK - Returned 10 stocks in 2.35s
```

**Error Log Format:**
```
[RESPONSE] 500 Internal Server Error - API connection failed (processing_time: 1.23s)
```

Logs are output to:
- Console (stdout)
- File: `scanner.log` (configured in `backend/utils/logging_config.py`)

## CORS Configuration

The API is configured to allow requests from:
- http://localhost:5173 (Vite default)
- http://localhost:3000 (Create React App default)

To add additional origins, modify the `allow_origins` list in `backend/main.py`.

## Testing

### Manual Testing

Use the interactive Swagger UI at http://localhost:8000/docs to test endpoints directly in your browser.

### Automated Testing

Run the test suite:
```bash
# Ensure POLYGON_TOKEN is set in environment
set POLYGON_TOKEN=your_token_here

# Run all tests
pytest backend/api/test_main.py -v

# Run specific test
pytest backend/api/test_main.py::TestAPIEndpoints::test_scan_endpoint_exists -v
```

## Requirements Coverage

This implementation satisfies the following requirements:

- **7.1**: GET endpoint at /api/scan returns bullish stock results
- **7.2**: Accepts optional query parameters for universe filters (min_price, min_volume, min_market_cap)
- **7.3**: Accepts optional query parameter for number of top results (top_n)
- **7.4**: Returns JSON-formatted results with ScanResponse schema
- **7.5**: Returns appropriate HTTP error codes (400 for validation, 500 for server errors)
- **10.3**: Logs incoming requests with method, path, and parameters
- **10.4**: Logs response status codes and processing time
- **10.5**: Returns 500 status code with error description on critical errors

## Architecture

The API follows a layered architecture:

1. **FastAPI Application** (`main.py`): Entry point, endpoint definitions, middleware
2. **Workflow Orchestration** (`api/routes.py`): Coordinates service components
3. **Service Components** (`services/`): Business logic (caching, filtering, analysis, scoring)
4. **Data Models** (`models.py`): Pydantic schemas for requests/responses
5. **Configuration** (`config.py`): Environment variables and settings

## Next Steps

1. Ensure `.env` file exists with valid `POLYGON_TOKEN`
2. Start the server: `uvicorn backend.main:app --reload`
3. Test the endpoint via Swagger UI: http://localhost:8000/docs
4. Integrate with the frontend (see `frontend/` directory)
