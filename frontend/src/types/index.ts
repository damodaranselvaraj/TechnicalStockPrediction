/**
 * TypeScript type definitions for Bullish Stock Scanner
 * 
 * These interfaces define the data structures used throughout the application
 * and ensure type safety when communicating with the backend API.
 */

/**
 * Represents the analysis result for a single stock
 */
export interface StockAnalysis {
  /** Stock ticker symbol (e.g., "AAPL") */
  ticker: string;
  
  /** Current closing price of the stock */
  current_price: number;
  
  /** 20-day Simple Moving Average */
  sma_20: number;
  
  /** 50-day Simple Moving Average */
  sma_50: number;
  
  /** Bullish score on a 0-100 scale */
  score: number;
}

/**
 * Response structure from the /api/scan endpoint
 */
export interface ScanResponse {
  /** Array of stock analysis results, sorted by score (descending) */
  results: StockAnalysis[];
  
  /** ISO timestamp of when the scan was executed */
  scan_time: string;
  
  /** Total number of stocks that were analyzed */
  stocks_analyzed: number;
  
  /** Optional informational message (e.g., "No stocks met the specified criteria") */
  message?: string;
}

/**
 * Filter parameters for the stock scan
 * These correspond to query parameters sent to the backend API
 */
export interface ScanFilters {
  /** Minimum stock price threshold (default: $5.00) */
  min_price: number;
  
  /** Minimum average daily trading volume (default: 100,000 shares) */
  min_volume: number;
  
  /** Minimum market capitalization in dollars (default: $100,000,000) */
  min_market_cap: number;
  
  /** Number of top-ranked stocks to return (default: 10) */
  top_n: number;
  
  /** Maximum number of stocks to scan (default: 100, max: 5000) - limits scan time */
  max_stocks: number;
}
