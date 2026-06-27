# Frontend API Services

## Overview

This directory contains API client services for communicating with the FastAPI backend.

## Files

### `api.ts`
The main API client for the Bullish Stock Scanner. Provides type-safe communication with the backend REST API.

**Key Features:**
- ✅ Type-safe requests and responses using TypeScript interfaces
- ✅ Automatic query parameter construction from filter objects
- ✅ Comprehensive error handling with custom `APIError` class
- ✅ Response validation to ensure data integrity
- ✅ Network error detection and user-friendly messages
- ✅ Environment-based API URL configuration

**Exported Functions:**
- `scanStocks(filters: ScanFilters): Promise<ScanResponse>` - Execute stock scan with filters

**Exported Classes:**
- `APIError` - Custom error class for API-related failures

### `api.test.example.ts`
Example usage patterns demonstrating how to use the API client. Includes:
- Basic scan with default parameters
- Custom filters for high-quality stocks
- Error handling patterns for network and server errors

## Usage

### Basic Example

```typescript
import { scanStocks } from './services/api';

const filters = {
  min_price: 10.0,
  min_volume: 100000,
  min_market_cap: 100000000,
  top_n: 10
};

try {
  const response = await scanStocks(filters);
  console.log(`Found ${response.results.length} bullish stocks`);
  response.results.forEach(stock => {
    console.log(`${stock.ticker}: Score ${stock.score}`);
  });
} catch (error) {
  if (error instanceof APIError) {
    console.error(`Scan failed: ${error.detail}`);
  }
}
```

### Error Handling

The API client throws `APIError` instances for all failures:

```typescript
try {
  const response = await scanStocks(filters);
  // Process results
} catch (error) {
  if (error instanceof APIError) {
    if (!error.statusCode) {
      // Network error - backend not reachable
      console.error('Cannot connect to backend');
    } else if (error.statusCode >= 500) {
      // Server error
      console.error('Backend error:', error.detail);
    } else if (error.statusCode >= 400) {
      // Client error - invalid parameters
      console.error('Invalid request:', error.detail);
    }
  }
}
```

## Configuration

The API base URL is configured via environment variable:

**`.env` or `.env.local`:**
```
VITE_API_URL=http://localhost:8000
```

If not set, defaults to `http://localhost:8000`.

## Requirements Mapping

This implementation satisfies the following requirements:

- **Requirement 7.1**: Backend API provides GET endpoint at /api/scan with query parameters
  - ✅ Client constructs proper query parameters for min_price, min_volume, min_market_cap, top_n
  
- **Requirement 8.4**: Frontend calls Backend API /api/scan endpoint
  - ✅ `scanStocks()` function implements the HTTP request to /api/scan
  - ✅ Handles responses and errors according to specification

## Type Safety

All requests and responses use TypeScript interfaces defined in `../types/index.ts`:

- `ScanFilters` - Request parameters
- `ScanResponse` - Response structure
- `StockAnalysis` - Individual stock result

This ensures compile-time type checking and prevents runtime type errors.

## Testing

To manually test the API client:

1. Start the backend server: `cd backend && uvicorn main:app --reload`
2. Verify backend is accessible at http://localhost:8000/docs
3. Use the example functions in `api.test.example.ts` as reference
4. Or integrate with React components to test in browser

## Future Enhancements

Potential improvements for Phase 2:
- Request cancellation with AbortController
- Retry logic with exponential backoff
- Response caching on client side
- Request debouncing for rapid filter changes
- Progress callbacks for long-running scans
- WebSocket support for real-time updates
