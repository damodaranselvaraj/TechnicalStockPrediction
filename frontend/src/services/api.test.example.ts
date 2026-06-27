/**
 * Example usage of the API client
 * 
 * This file demonstrates how to use the scanStocks function.
 * To run this manually, ensure the backend server is running at http://localhost:8000
 */

import { scanStocks, APIError } from './api';
import { ScanFilters } from '../types';

/**
 * Example 1: Basic scan with default-like parameters
 */
async function exampleBasicScan() {
  const filters: ScanFilters = {
    min_price: 5.0,
    min_volume: 100000,
    min_market_cap: 100000000,
    top_n: 10
  };

  try {
    const response = await scanStocks(filters);
    console.log(`Scan completed at: ${response.scan_time}`);
    console.log(`Stocks analyzed: ${response.stocks_analyzed}`);
    console.log(`Top results: ${response.results.length}`);
    
    response.results.forEach((stock, index) => {
      console.log(
        `${index + 1}. ${stock.ticker}: $${stock.current_price.toFixed(2)} ` +
        `(Score: ${stock.score.toFixed(2)})`
      );
    });
  } catch (error) {
    if (error instanceof APIError) {
      console.error(`API Error: ${error.message}`);
      console.error(`Status Code: ${error.statusCode}`);
      console.error(`Detail: ${error.detail}`);
    } else {
      console.error(`Unexpected error: ${error}`);
    }
  }
}

/**
 * Example 2: Scan with custom filters for higher-quality stocks
 */
async function exampleHighQualityScan() {
  const filters: ScanFilters = {
    min_price: 20.0,
    min_volume: 500000,
    min_market_cap: 1000000000, // $1B
    top_n: 5
  };

  try {
    const response = await scanStocks(filters);
    
    if (response.results.length === 0) {
      console.log(response.message || 'No stocks found matching criteria');
    } else {
      console.log('High-quality bullish stocks:');
      response.results.forEach(stock => {
        console.log(
          `${stock.ticker}: Price=$${stock.current_price}, ` +
          `SMA20=$${stock.sma_20}, SMA50=$${stock.sma_50}, ` +
          `Score=${stock.score}`
        );
      });
    }
  } catch (error) {
    console.error('Scan failed:', error);
  }
}

/**
 * Example 3: Handling network errors gracefully
 */
async function exampleErrorHandling() {
  const filters: ScanFilters = {
    min_price: 10,
    min_volume: 100000,
    min_market_cap: 100000000,
    top_n: 10
  };

  try {
    // This will fail if backend is not running
    await scanStocks(filters);
    console.log('Scan successful!');
  } catch (error) {
    if (error instanceof APIError) {
      if (!error.statusCode) {
        // Network error
        console.error('Cannot connect to backend. Please start the server.');
      } else if (error.statusCode >= 500) {
        // Server error
        console.error('Server error occurred. Please try again later.');
      } else if (error.statusCode >= 400) {
        // Client error
        console.error('Invalid request parameters.');
      }
    }
  }
}

// Export examples for potential use in documentation or testing
export { exampleBasicScan, exampleHighQualityScan, exampleErrorHandling };
