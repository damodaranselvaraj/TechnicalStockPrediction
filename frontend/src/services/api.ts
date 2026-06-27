/**
 * API Client Service
 * 
 * Handles communication with the FastAPI backend for the Bullish Stock Scanner.
 * Implements type-safe requests using the fetch API and proper error handling.
 * 
 * Validates Requirements:
 * - 7.1: Backend API provides GET /api/scan endpoint with query parameters
 * - 8.4: Frontend calls Backend API /api/scan endpoint
 */

import { ScanFilters, ScanResponse } from '../types';

/**
 * Base URL for the backend API
 * Defaults to localhost:8000 if not specified in environment
 */
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Custom error class for API-related errors
 */
export class APIError extends Error {
  constructor(
    message: string,
    public statusCode?: number,
    public detail?: string
  ) {
    super(message);
    this.name = 'APIError';
  }
}

/**
 * Execute a stock scan with the specified filters
 * 
 * This function constructs query parameters from the filter object,
 * calls the backend /api/scan endpoint, and handles errors appropriately.
 * 
 * @param filters - Scan filter parameters (price, volume, market cap, top_n)
 * @returns Promise resolving to ScanResponse with ranked stock results
 * @throws APIError if the request fails or returns an error response
 * 
 * @example
 * ```typescript
 * const filters = {
 *   min_price: 10.0,
 *   min_volume: 100000,
 *   min_market_cap: 100000000,
 *   top_n: 10
 * };
 * const results = await scanStocks(filters);
 * console.log(`Found ${results.results.length} bullish stocks`);
 * ```
 */
export async function scanStocks(filters: ScanFilters): Promise<ScanResponse> {
  // Build query parameters from filters
  const params = new URLSearchParams({
    min_price: filters.min_price.toString(),
    min_volume: filters.min_volume.toString(),
    min_market_cap: filters.min_market_cap.toString(),
    top_n: filters.top_n.toString(),
    max_stocks: filters.max_stocks.toString()
  });

  // Construct full URL with query parameters
  const url = `${API_BASE_URL}/api/scan?${params.toString()}`;

  try {
    // Execute HTTP GET request
    const response = await fetch(url, {
      method: 'GET',
      headers: {
        'Accept': 'application/json',
      },
    });

    // Handle HTTP error responses
    if (!response.ok) {
      // Try to parse error details from response body
      let errorDetail = `HTTP ${response.status}: ${response.statusText}`;
      
      try {
        const errorData = await response.json();
        if (errorData.detail) {
          errorDetail = errorData.detail;
        }
      } catch {
        // If error response is not JSON, use status text
      }

      throw new APIError(
        `Scan request failed: ${errorDetail}`,
        response.status,
        errorDetail
      );
    }

    // Parse successful response
    const data: ScanResponse = await response.json();

    // Validate response structure
    if (!data.results || !Array.isArray(data.results)) {
      throw new APIError(
        'Invalid response format: missing or invalid results array',
        response.status
      );
    }

    if (!data.scan_time || typeof data.scan_time !== 'string') {
      throw new APIError(
        'Invalid response format: missing or invalid scan_time',
        response.status
      );
    }

    if (typeof data.stocks_analyzed !== 'number') {
      throw new APIError(
        'Invalid response format: missing or invalid stocks_analyzed',
        response.status
      );
    }

    return data;

  } catch (error) {
    // Re-throw APIError instances
    if (error instanceof APIError) {
      throw error;
    }

    // Handle network errors or other exceptions
    if (error instanceof TypeError) {
      // Network error (e.g., connection refused, DNS failure)
      throw new APIError(
        `Network error: Unable to connect to backend API at ${API_BASE_URL}. ` +
        'Please ensure the backend server is running.',
        undefined,
        'Network connection failed'
      );
    }

    // Handle unexpected errors
    throw new APIError(
      `Unexpected error during scan: ${error instanceof Error ? error.message : String(error)}`,
      undefined,
      'Unknown error'
    );
  }
}
