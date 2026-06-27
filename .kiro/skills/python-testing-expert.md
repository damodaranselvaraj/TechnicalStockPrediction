# Python Testing Expert Skill

You are an expert in Python testing with pytest, mocking, and test-driven development practices.

## Core Expertise

### Pytest Fundamentals

#### Basic Test Structure
```python
# tests/test_sma_calculator.py
import pytest
from backend.services.sma_calculator import SMACalculator

def test_calculate_sma_with_sufficient_data():
    """Test SMA calculation with enough price history."""
    calculator = SMACalculator()
    prices = [100, 102, 101, 103, 102, 104, 103, 105, 104, 106]
    
    result = calculator.calculate_sma(prices, period=5)
    
    # Last 5 prices: 102, 104, 103, 105, 104
    # Average: 103.6
    assert result == pytest.approx(103.6, rel=0.01)

def test_calculate_sma_insufficient_data():
    """Test SMA returns None with insufficient data."""
    calculator = SMACalculator()
    prices = [100, 102, 101]
    
    result = calculator.calculate_sma(prices, period=5)
    
    assert result is None
```

#### Test Fixtures
```python
@pytest.fixture
def sample_prices():
    """Fixture providing sample price data."""
    return [100.0, 102.0, 101.0, 103.0, 102.0, 104.0, 103.0, 105.0]

@pytest.fixture
def cache_manager(tmp_path):
    """Fixture providing CacheManager with temporary directory."""
    from backend.services.cache_manager import CacheManager
    return CacheManager(cache_dir=str(tmp_path), ttl_hours=24)

def test_with_fixture(sample_prices):
    """Test using fixture data."""
    assert len(sample_prices) == 8
```

### Mocking External Dependencies

#### Mock API Calls
```python
from unittest.mock import Mock, patch
import pytest

@patch('backend.services.polygon_client.requests.get')
def test_get_price_history_success(mock_get):
    """Test successful API call."""
    # Setup mock response
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        'status': 'OK',
        'results': [
            {'c': 150.0, 'v': 1000000, 'o': 149.0, 'h': 151.0, 'l': 148.0}
        ]
    }
    mock_get.return_value = mock_response
    
    # Execute
    client = PolygonClient(api_token='test_token')
    result = client.get_price_history('AAPL', days=60)
    
    # Assert
    assert len(result) == 1
    assert result[0].close == 150.0
    mock_get.assert_called_once()

@patch('backend.services.polygon_client.requests.get')
def test_get_price_history_rate_limit(mock_get):
    """Test rate limit error handling."""
    mock_response = Mock()
    mock_response.status_code = 429
    mock_get.return_value = mock_response
    
    client = PolygonClient(api_token='test_token')
    
    with pytest.raises(RateLimitError):
        client.get_price_history('AAPL', days=60)
```

#### Mock File System
```python
@patch('backend.services.cache_manager.open', create=True)
@patch('backend.services.cache_manager.Path.exists')
def test_cache_get(mock_exists, mock_open, tmp_path):
    """Test cache retrieval."""
    mock_exists.return_value = True
    mock_open.return_value.__enter__.return_value.read.return_value = json.dumps({
        'timestamp': datetime.now().isoformat(),
        'data': {'key': 'value'}
    })
    
    cache = CacheManager(cache_dir=str(tmp_path))
    result = cache.get('test_key')
    
    assert result == {'key': 'value'}
```

### Parametrized Tests

#### Multiple Test Cases
```python
@pytest.mark.parametrize('prices,period,expected', [
    ([100, 102, 104, 106, 108], 3, 106.0),  # Last 3: 104, 106, 108
    ([100, 100, 100, 100, 100], 5, 100.0),  # All same
    ([110, 105, 100, 95, 90], 3, 95.0),     # Declining
])
def test_sma_various_inputs(prices, period, expected):
    """Test SMA with various input combinations."""
    calculator = SMACalculator()
    result = calculator.calculate_sma(prices, period)
    assert result == pytest.approx(expected, rel=0.01)

@pytest.mark.parametrize('prices,period', [
    ([], 5),           # Empty list
    ([100], 5),        # Too few prices
    ([100, 102], 5),   # Still insufficient
])
def test_sma_insufficient_data_cases(prices, period):
    """Test SMA returns None for various insufficient data cases."""
    calculator = SMACalculator()
    result = calculator.calculate_sma(prices, period)
    assert result is None
```

### FastAPI Testing

#### Test Client
```python
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_scan_endpoint_success():
    """Test successful scan endpoint call."""
    response = client.get(
        '/api/scan',
        params={
            'min_price': 10.0,
            'min_volume': 100000,
            'top_n': 5
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert 'results' in data
    assert 'scan_time' in data
    assert len(data['results']) <= 5

def test_scan_endpoint_invalid_params():
    """Test scan endpoint with invalid parameters."""
    response = client.get(
        '/api/scan',
        params={'min_price': -10.0}  # Invalid negative price
    )
    
    assert response.status_code == 422  # Validation error
```

#### Mock Dependencies
```python
from unittest.mock import patch

@patch('backend.api.routes.PolygonClient')
def test_scan_with_mocked_api(mock_client_class):
    """Test scan endpoint with mocked Polygon client."""
    # Setup mock
    mock_client = Mock()
    mock_client.get_tickers.return_value = [
        {'ticker': 'AAPL', 'price': 150.0, 'volume': 10000000}
    ]
    mock_client_class.return_value = mock_client
    
    # Execute
    response = client.get('/api/scan')
    
    # Assert
    assert response.status_code == 200
    mock_client.get_tickers.assert_called_once()
```

### Testing Strategies

#### Unit Tests
- Test individual functions/methods in isolation
- Mock all external dependencies
- Fast execution (milliseconds)
- High code coverage

```python
def test_universe_filter_by_price():
    """Unit test for price filtering logic."""
    filter = UniverseFilter()
    stocks = [
        {'ticker': 'A', 'price': 15.0},
        {'ticker': 'B', 'price': 5.0},
        {'ticker': 'C', 'price': 25.0},
    ]
    
    result = filter.filter(stocks, min_price=10.0)
    
    assert len(result) == 2
    assert 'A' in result
    assert 'C' in result
    assert 'B' not in result
```

#### Integration Tests
- Test multiple components together
- Use real implementations where possible
- Mock only external systems (APIs, databases)
- Slower execution (seconds)

```python
def test_full_scan_workflow(tmp_path):
    """Integration test for complete scan workflow."""
    # Setup with real components
    cache = CacheManager(cache_dir=str(tmp_path))
    calculator = SMACalculator()
    scorer = ScoringEngine()
    ranker = ResultRanker()
    
    # Mock only external API
    with patch('backend.services.polygon_client.requests.get') as mock_get:
        mock_get.return_value.json.return_value = {...}
        
        # Execute workflow
        result = execute_scan(
            min_price=10.0,
            min_volume=100000,
            min_market_cap=100000000.0,
            top_n=10
        )
        
        # Assert
        assert len(result) <= 10
        assert all(stock.score >= 0 for stock in result)
```

### Test Organization

#### Directory Structure
```
backend/
├── tests/
│   ├── conftest.py              # Shared fixtures
│   ├── test_services/
│   │   ├── test_cache_manager.py
│   │   ├── test_sma_calculator.py
│   │   ├── test_scoring_engine.py
│   │   └── test_polygon_client.py
│   ├── test_api/
│   │   └── test_routes.py
│   └── test_integration/
│       └── test_scan_workflow.py
```

#### Shared Fixtures (conftest.py)
```python
# tests/conftest.py
import pytest
from pathlib import Path

@pytest.fixture(scope='session')
def test_data_dir():
    """Fixture providing test data directory."""
    return Path(__file__).parent / 'test_data'

@pytest.fixture
def sample_stock_data():
    """Fixture providing sample stock data."""
    return [
        {
            'ticker': 'AAPL',
            'price': 150.0,
            'volume': 50000000,
            'market_cap': 2500000000000
        },
        # More test data...
    ]
```

### Coverage and Quality

#### Run Tests with Coverage
```bash
# Install coverage
pip install pytest-cov

# Run with coverage
pytest --cov=backend --cov-report=html --cov-report=term

# View coverage report
open htmlcov/index.html
```

#### Coverage Targets
- **Unit tests**: Aim for 80%+ coverage
- **Critical paths**: 100% coverage for core business logic
- **Edge cases**: Test error handling and boundary conditions
- **Integration**: Test happy paths and key error scenarios

### Test-Driven Development (TDD)

#### Red-Green-Refactor Cycle
```python
# 1. RED: Write failing test first
def test_calculate_bullish_score():
    """Test bullish score calculation."""
    scorer = ScoringEngine()
    score = scorer.calculate_score(
        current_price=105.0,
        sma_20=102.0,
        sma_50=100.0
    )
    assert score == 100.0  # Test fails - function doesn't exist yet

# 2. GREEN: Write minimal code to pass
def calculate_score(self, current_price, sma_20, sma_50):
    return 100.0  # Hardcoded to pass test

# 3. REFACTOR: Improve implementation
def calculate_score(self, current_price, sma_20, sma_50):
    raw_score = 0
    if current_price > sma_20:
        raw_score += 1
    if current_price > sma_50:
        raw_score += 1
    if sma_20 > sma_50:
        raw_score += 1
    return (raw_score / 3) * 100
```

## Project-Specific Guidelines

### For This Stock Scanner
1. **Mock Polygon.io API** in all tests (avoid real API calls)
2. **Use tmp_path** fixture for file-based cache tests
3. **Test validation logic** thoroughly (price, volume, market cap filters)
4. **Test edge cases**: insufficient data, empty results, API errors
5. **Integration tests** for complete scan workflow
6. **FastAPI TestClient** for endpoint testing

### Performance Testing
```python
import time

def test_scan_performance(benchmark):
    """Test scan completes within time limit."""
    def run_scan():
        return execute_scan(10.0, 100000, 100000000.0, 10)
    
    result = benchmark(run_scan)
    assert result is not None
    # pytest-benchmark will report timing
```

## When to Use This Skill

Activate this skill when:
- Writing unit tests for Python components
- Creating integration tests for workflows
- Mocking external dependencies (APIs, file system)
- Testing FastAPI endpoints
- Implementing test fixtures and parametrized tests
- Debugging test failures
- Improving test coverage
- Setting up CI/CD test pipelines
