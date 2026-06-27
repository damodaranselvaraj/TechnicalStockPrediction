/**
 * ScanForm Component
 * 
 * Provides input fields for stock scan filter parameters using AWS CloudScape components.
 * Implements Requirements 8.2 (input fields for filters) and 8.3 (scan trigger button).
 * 
 * Default values match backend API defaults:
 * - min_price: $5.00
 * - min_volume: 100,000 shares
 * - min_market_cap: $100,000,000
 * - top_n: 10 results
 * - max_stocks: 100 stocks (limits scan time)
 */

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
  const [maxStocks, setMaxStocks] = useState('100');
  
  const handleSubmit = () => {
    onSubmit({
      min_price: parseFloat(minPrice),
      min_volume: parseInt(minVolume),
      min_market_cap: parseFloat(minMarketCap),
      top_n: parseInt(topN),
      max_stocks: parseInt(maxStocks)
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
        
        <FormField 
          label="Max Stocks to Scan"
          description="Limit scan to first N stocks (higher = slower scan, default: 100, max: 5000)"
        >
          <Input
            value={maxStocks}
            onChange={({ detail }) => setMaxStocks(detail.value)}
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
