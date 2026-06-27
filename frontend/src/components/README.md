# Frontend Components

This directory contains reusable React components for the Bullish Stock Scanner frontend.

## Components

### LoadingState

**File**: `LoadingState.tsx`

**Purpose**: Display a loading indicator with message while the stock scan is in progress.

**Requirements**: Implements Requirement 8.5 (display loading indicator while scan is processing)

**Usage**:
```tsx
import LoadingState from './components/LoadingState';

function App() {
  const [loading, setLoading] = useState(false);
  
  return (
    <div>
      {loading && <LoadingState />}
    </div>
  );
}
```

**Features**:
- Uses CloudScape Spinner component (large size)
- Centered layout with vertical padding
- Displays "Scanning stocks..." message
- No props required (stateless component)

**Design**:
- Follows AWS CloudScape design patterns
- Responsive and accessible
- Consistent with application theme

---

## Component Guidelines

1. **Keep components small and focused**: Each component should have a single responsibility
2. **Use CloudScape components**: Leverage AWS CloudScape Design System for consistent UI
3. **Type all props**: Use TypeScript interfaces for component props
4. **No business logic**: Components should be presentational; keep logic in parent or services
5. **Accessibility**: Ensure components work with screen readers and keyboard navigation

## Future Components

- `ScanForm.tsx`: Filter input form for scan parameters
- `ResultsTable.tsx`: Display scan results in a table format
- `ErrorAlert.tsx`: Display error messages to users
