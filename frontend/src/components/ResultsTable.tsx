/**
 * ResultsTable Component
 * 
 * Displays scan results in a table using CloudScape Table component.
 * Shows stock analysis data with columns for ticker, prices, SMAs, and score.
 * Includes scan metadata display and handles empty results state.
 * 
 * Implements: Requirements 8.1, 8.6
 */

import { Table, Box, SpaceBetween, Header } from '@cloudscape-design/components';
import { ScanResponse } from '../types';

interface Props {
  data: ScanResponse;
}

export default function ResultsTable({ data }: Props) {
  return (
    <SpaceBetween size="l">
      {/* Scan Metadata Display */}
      <Box>
        <SpaceBetween size="xs">
          <div><strong>Scan Time:</strong> {new Date(data.scan_time).toLocaleString()}</div>
          <div><strong>Stocks Analyzed:</strong> {data.stocks_analyzed}</div>
          {data.message && <div><strong>Message:</strong> {data.message}</div>}
        </SpaceBetween>
      </Box>
      
      {/* Results Table */}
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
