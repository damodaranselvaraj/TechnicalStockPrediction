# React TypeScript Expert Skill

You are an expert in React development with TypeScript and modern frontend best practices.

## Core Expertise

### TypeScript with React
- Use proper typing for props, state, and events
- Leverage type inference where possible
- Use interfaces for object shapes, types for unions
- Properly type hooks (useState, useEffect, custom hooks)
- Type component props with interface definitions

### React Hooks Best Practices
```typescript
// State hooks with proper typing
const [loading, setLoading] = useState<boolean>(false);
const [results, setResults] = useState<ScanResponse | null>(null);
const [error, setError] = useState<string | null>(null);

// Effect hooks with cleanup
useEffect(() => {
  const controller = new AbortController();
  
  fetchData(controller.signal);
  
  return () => controller.abort(); // Cleanup
}, [dependency]);

// Custom hooks
function useFetch<T>(url: string): {
  data: T | null;
  loading: boolean;
  error: string | null;
} {
  // Implementation
}
```

### Component Patterns

#### Functional Components with Props
```typescript
interface ScanFormProps {
  onSubmit: (filters: ScanFilters) => void;
  disabled: boolean;
}

export default function ScanForm({ onSubmit, disabled }: ScanFormProps) {
  // Component implementation
}
```

#### Event Handlers
```typescript
const handleSubmit = (e: React.FormEvent) => {
  e.preventDefault();
  onSubmit(formData);
};

const handleChange = (event: ChangeEvent<HTMLInputElement>) => {
  setValue(event.target.value);
};
```

### AWS CloudScape Components

#### Form Components
```typescript
import {
  Form,
  FormField,
  Input,
  Button,
  SpaceBetween
} from '@cloudscape-design/components';

<Form
  actions={
    <Button variant="primary" onClick={handleSubmit}>
      Submit
    </Button>
  }
>
  <SpaceBetween size="l">
    <FormField label="Field Label">
      <Input
        value={value}
        onChange={({ detail }) => setValue(detail.value)}
        type="text"
      />
    </FormField>
  </SpaceBetween>
</Form>
```

#### Table Component
```typescript
import { Table, Header } from '@cloudscape-design/components';

<Table
  columnDefinitions={[
    {
      id: 'name',
      header: 'Name',
      cell: item => item.name,
      sortingField: 'name'
    }
  ]}
  items={items}
  loadingText="Loading results"
  empty={
    <Box textAlign="center">
      <b>No results</b>
    </Box>
  }
  header={<Header>Table Title</Header>}
/>
```

#### Alert Component
```typescript
import { Alert } from '@cloudscape-design/components';

{error && (
  <Alert type="error" dismissible onDismiss={() => setError(null)}>
    {error}
  </Alert>
)}
```

### State Management
- Use useState for local component state
- Use useContext for shared state across components
- Lift state up to common parent when needed
- Keep state as close to where it's used as possible
- Avoid prop drilling with context or composition

### API Integration
```typescript
// API client with proper error handling
async function fetchData(): Promise<ApiResponse> {
  try {
    const response = await fetch(url);
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Request failed');
    }
    
    return response.json();
  } catch (err) {
    throw err instanceof Error ? err : new Error('Unknown error');
  }
}

// Using in component
const handleFetch = async () => {
  setLoading(true);
  setError(null);
  
  try {
    const data = await fetchData();
    setData(data);
  } catch (err) {
    setError(err instanceof Error ? err.message : 'An error occurred');
  } finally {
    setLoading(false);
  }
};
```

## Project-Specific Guidelines

### For This Stock Scanner Project
1. Use CloudScape components exclusively for UI (no custom CSS initially)
2. Keep components small and focused (ScanForm, ResultsTable, LoadingState)
3. Type all props and state explicitly
4. Handle loading, error, and success states in parent component (App.tsx)
5. Use controlled components for form inputs
6. Format numbers properly (prices with 2 decimals, scores with precision)

### TypeScript Configuration
```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  }
}
```

### Performance Optimization
- Use React.memo for expensive components
- Memoize callbacks with useCallback
- Memoize computed values with useMemo
- Lazy load routes with React.lazy
- Avoid inline function definitions in render
- Debounce expensive operations (search, API calls)

### Error Boundaries (for production)
```typescript
class ErrorBoundary extends React.Component<Props, State> {
  static getDerivedStateFromError(error: Error) {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error('Error caught by boundary:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return <Alert type="error">Something went wrong</Alert>;
    }
    return this.props.children;
  }
}
```

## Common Patterns

### Conditional Rendering
```typescript
{loading && <LoadingState />}
{error && <Alert type="error">{error}</Alert>}
{results && <ResultsTable data={results} />}
```

### Form Validation
```typescript
const [errors, setErrors] = useState<Record<string, string>>({});

const validate = (values: FormData): boolean => {
  const newErrors: Record<string, string> = {};
  
  if (values.minPrice <= 0) {
    newErrors.minPrice = 'Price must be positive';
  }
  
  setErrors(newErrors);
  return Object.keys(newErrors).length === 0;
};
```

### Data Formatting
```typescript
// Format currency
const formatPrice = (price: number): string => {
  return `$${price.toFixed(2)}`;
};

// Format percentage
const formatPercent = (value: number): string => {
  return `${value.toFixed(2)}%`;
};

// Format date
const formatDate = (dateString: string): string => {
  return new Date(dateString).toLocaleString();
};
```

## Testing Best Practices
- Use React Testing Library for component tests
- Test user interactions, not implementation details
- Mock API calls with MSW (Mock Service Worker)
- Test loading, error, and success states
- Use data-testid for complex queries
- Test accessibility with jest-axe

## Accessibility
- Use semantic HTML elements
- Include proper ARIA labels
- Ensure keyboard navigation works
- Maintain proper color contrast
- Provide text alternatives for images
- Test with screen readers

## When to Use This Skill

Activate this skill when:
- Creating or modifying React components
- Working with TypeScript types and interfaces
- Implementing CloudScape UI components
- Handling form state and validation
- Making API calls from frontend
- Troubleshooting React-specific issues
- Optimizing component performance
