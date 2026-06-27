/**
 * App Component - Main Application Container
 * 
 * Serves as the root component for the Bullish Stock Scanner application.
 * Manages application state (loading, results, errors) and orchestrates
 * communication between child components and the backend API.
 * 
 * Uses AWS CloudScape AppLayout and ContentLayout for professional structure.
 * 
 * Implements Requirements:
 * - 8.1: Display results table with stock data
 * - 8.2: Provide input fields for filter parameters
 * - 8.3: Provide scan trigger button
 * - 8.4: Call Backend API /api/scan endpoint
 * - 8.5: Display loading indicator during scan
 * - 8.6: Render results using CloudScape table
 * - 8.7: Display errors using CloudScape alert
 */

import { useState } from 'react';
import { AppLayout, ContentLayout, Alert } from '@cloudscape-design/components';
import ScanForm from './components/ScanForm';
import ResultsTable from './components/ResultsTable';
import LoadingState from './components/LoadingState';
import { scanStocks } from './services/api';
import { ScanFilters, ScanResponse } from './types';

function App() {
  // State management
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<ScanResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  /**
   * Handle scan form submission
   * 
   * Executes the stock scan by calling the backend API with user-provided filters.
   * Manages loading state, error handling, and result display.
   * 
   * @param filters - User-specified scan filter parameters
   */
  const handleScan = async (filters: ScanFilters) => {
    // Reset previous state
    setLoading(true);
    setError(null);
    setResults(null);

    try {
      // Call API service
      const response = await scanStocks(filters);
      
      // Update state with results
      setResults(response);
    } catch (err) {
      // Handle errors with user-friendly message
      const errorMessage = err instanceof Error ? err.message : 'An unexpected error occurred';
      setError(errorMessage);
      console.error('Scan error:', err);
    } finally {
      // Clear loading state
      setLoading(false);
    }
  };

  return (
    <AppLayout
      content={
        <ContentLayout
          header={
            <div style={{ padding: '20px 0' }}>
              <h1 style={{ margin: 0, fontSize: '28px', fontWeight: '400' }}>
                Bullish Stock Scanner
              </h1>
              <p style={{ margin: '8px 0 0 0', color: '#666', fontSize: '14px' }}>
                Identify and rank bullish stock opportunities using technical analysis
              </p>
            </div>
          }
        >
          {/* Scan Filter Form */}
          <div style={{ marginBottom: '20px' }}>
            <ScanForm onSubmit={handleScan} disabled={loading} />
          </div>

          {/* Loading Indicator */}
          {loading && <LoadingState />}

          {/* Error Display */}
          {error && (
            <div style={{ marginBottom: '20px' }}>
              <Alert
                type="error"
                dismissible
                onDismiss={() => setError(null)}
                header="Scan Failed"
              >
                {error}
              </Alert>
            </div>
          )}

          {/* Results Table */}
          {results && !loading && (
            <div>
              <ResultsTable data={results} />
            </div>
          )}

          {/* Empty State - No scan executed yet */}
          {!loading && !error && !results && (
            <div style={{ 
              textAlign: 'center', 
              padding: '60px 20px',
              color: '#666'
            }}>
              <p style={{ fontSize: '16px', margin: 0 }}>
                Configure your scan filters and click "Scan Stocks" to begin
              </p>
            </div>
          )}
        </ContentLayout>
      }
      navigationHide
      toolsHide
    />
  );
}

export default App;
