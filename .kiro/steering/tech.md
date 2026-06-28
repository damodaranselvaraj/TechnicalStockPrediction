# Technology Stack

## MVP Status: ✅ COMPLETE - Ready for Use

**Implementation Date**: January 2025
**Status**: All 31 tasks completed successfully. The Bullish Stock Scanner MVP is fully implemented and ready to run.

**Recent Updates**: Post-MVP runtime fixes and performance optimization (January 2025)
- Fixed cache validation for mixed API response types (dict/list)
- Fixed universe filtering workflow to handle Polygon.io API structure
- Added volume type conversion for API float values
- Added performance optimization: `max_stocks` parameter to control scan time
- **Enabled market cap filtering with ticker details API integration**

## Quick Start

1. **Set up backend environment**:
   ```bash
   cd backend
   cp .env.example .env
   # Edit .env and add your POLYGON_TOKEN
   ```

2. **Run backend** (IMPORTANT: must run from `backend/` directory):
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn main:app --reload --port 8000
   ```

3. **Run frontend** (in new terminal, from `frontend/` directory):
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. **Access application**: Open browser to http://localhost:5173

## Common Setup Issues

### Issue: "polygon_token Field required" error
- **Cause**: Running uvicorn from wrong directory (project root instead of `backend/`)
- **Solution**: Always run `cd backend` before starting uvicorn
- **Why**: The `.env` file with `POLYGON_TOKEN` is in `backend/` and config.py looks for `.env` in the current working directory

## Current Status
Technology stack has been finalized and fully implemented for the Bullish Stock Scanner MVP. The project uses a full-stack architecture with FastAPI backend and React frontend.

## Confirmed Stack

### Backend (Python)
- **Framework**: FastAPI (web framework with automatic API documentation)
- **Server**: uvicorn (ASGI server)
- **HTTP Client**: requests (for Polygon.io/Massive REST API)
- **Data Validation**: Pydantic (data models and validation)
- **Configuration**: python-dotenv (environment variable management)
- **Code Formatting**: black (automated code formatting)
- **Testing**: pytest with pytest-asyncio (unit and integration testing)
- **Language**: Python 3.10+

### Frontend (JavaScript/TypeScript)
- **Framework**: React 18
- **UI Library**: AWS CloudScape Design System (professional, lightweight components)
- **Build Tool**: Vite (fast development and build)
- **Language**: TypeScript
- **HTTP Client**: fetch API
- **Linting**: ESLint with TypeScript and React plugins

### Data Source
- **API**: Massive REST API (https://api.massive.com) - formerly Polygon.io
- **Authentication**: Bearer token via `POLYGON_TOKEN` environment variable
- **Data**: Daily OHLCV bars, ticker lists, adjusted for splits/dividends

### Infrastructure
- **Caching**: Local filesystem with JSON files (24-hour TTL)
- **Configuration**: Environment variables (.env files)
- **Deployment**: Local development (production deployment deferred)

## Build System

### Backend
- Package management: pip with requirements.txt
- Virtual environment: venv or conda
- Dependencies installed via: `pip install -r requirements.txt`

### Frontend
- Package management: npm
- Dependencies installed via: `npm install`
- Build tool: Vite

## Common Commands

### Backend
```bash
# Navigate to backend directory
cd backend

# Create virtual environment (optional, recommended)
python -m venv venv

# Activate virtual environment (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run development server
uvicorn main:app --reload --port 8000

# Run tests
pytest

# Run tests with coverage
pytest --cov=. --cov-report=html

# View API documentation
# Open browser to http://localhost:8000/docs
```

### Frontend
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev

# Lint code
npm run lint

# Build for production
npm run build

# Preview production build
npm run preview
```

## Configuration Files

### Backend Configuration
- **backend/.env.example**: Template for environment variables
  - POLYGON_TOKEN: API authentication token
  - CACHE_DIR: Cache storage location (default: ./cache)
  - CACHE_TTL_HOURS: Cache expiration time (default: 24)
  - LOG_LEVEL: Logging verbosity (default: INFO)
  - DEFAULT_MIN_PRICE, DEFAULT_MIN_VOLUME, DEFAULT_MIN_MARKET_CAP, DEFAULT_TOP_N
  - RATE_LIMIT_PER_MINUTE: API rate limiting (default: 5)
- **backend/.env**: Copy from .env.example and add your actual POLYGON_TOKEN (gitignored)

### Frontend Configuration
- **frontend/.env.example**: Template for environment variables
  - VITE_API_URL: Backend API URL (default: http://localhost:8000)
- **frontend/.env**: Copy from .env.example (gitignored)

### Version Control
- **.gitignore**: Prevents committing sensitive files (.env, cache/, node_modules/, venv/, etc.)

## Dependencies

### Backend (requirements.txt)
```
# Web Framework
fastapi==0.104.1
uvicorn==0.24.0

# Data Validation
pydantic==2.5.0
pydantic-settings==2.1.0

# HTTP Client
requests==2.31.0

# Configuration
python-dotenv==1.0.0

# Code Formatting (for format-python-on-save hook)
black==23.12.1

# Testing (for test-backend-on-change hook)
pytest==7.4.3
pytest-asyncio==0.21.1
```

### Frontend (package.json)
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "@cloudscape-design/components": "^3.0.0",
    "@cloudscape-design/global-styles": "^1.0.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.43",
    "@types/react-dom": "^18.2.17",
    "@typescript-eslint/eslint-plugin": "^6.14.0",
    "@typescript-eslint/parser": "^6.14.0",
    "@vitejs/plugin-react": "^4.2.1",
    "eslint": "^8.55.0",
    "eslint-plugin-react-hooks": "^4.6.0",
    "eslint-plugin-react-refresh": "^0.4.5",
    "typescript": "^5.2.2",
    "vite": "^5.0.8"
  }
}
```

## Architecture Notes
- **Synchronous Processing**: Backend uses synchronous request handling for simplicity in MVP
- **File-Based Caching**: Minimizes API costs during development; cache files stored in `backend/cache/`
- **Rate Limiting**: Configurable (5 requests/minute for paid plans, 1 for free tier)
- **CORS**: Configured to allow frontend origin (http://localhost:5173)
- **No Database**: MVP uses file-based caching only; database deferred to Phase 2

## Important Implementation Details

### Pydantic Model Validators
The project uses Pydantic field validators to handle API data quirks:

**Volume Float to Int Conversion** (`backend/models.py`):
```python
@field_validator('volume', mode='before')
@classmethod
def convert_volume_to_int(cls, v):
    """Convert float volumes to integers (handles weighted averages from API)."""
    if isinstance(v, float):
        return int(v)
    return v
```
- Polygon.io API returns volume as float (e.g., 313063.533408) due to weighted averages/adjustments
- Validator automatically converts to int before validation

**Flexible Cache Entry Data Type** (`backend/models.py`):
```python
class CacheEntry(BaseModel):
    timestamp: float
    data: Union[Dict[str, Any], List[Any]]  # Supports both dict and list responses
```
- Polygon.io API returns different response types: `/v3/reference/tickers` returns list, price endpoints return dict
- Union type allows caching both formats

### Market Cap Integration

**Ticker Details Fetching** (`backend/services/polygon_client.py`):
```python
def get_ticker_details(self, ticker: str) -> Optional[Dict[str, Any]]:
    """Retrieve detailed information for a specific ticker including market cap."""
    url = f"{self.base_url}/v3/reference/tickers/{ticker}"
    # Returns: market_cap, shares outstanding, description, industry, sector, etc.
```

**Implementation Notes**:
- Uses `/v3/reference/tickers/{ticker}` endpoint (1 API call per ticker)
- Returns full ticker details including market cap, shares outstanding, company info
- Handles 404 errors gracefully (returns None if ticker not found)
- Cached separately with key `details:{ticker}` (24-hour TTL)
- Only invoked if `min_market_cap > 0` to avoid unnecessary API calls

**Performance Optimization**:
- Intelligent caching reduces API calls dramatically on subsequent scans
- Market cap filter can be disabled by setting `min_market_cap = 0`
- Cold cache: ~2x API calls per stock (price + details)
- Warm cache: 0 additional API calls (all served from cache)

### Universe Filtering Workflow

**IMPORTANT**: Polygon.io `/v3/reference/tickers` endpoint does NOT return price, volume, or market cap data - only ticker metadata.

**Filtering Strategy** (`backend/api/routes.py`):
1. **Step 2**: Get all common stocks (filter only by `type='CS'`), apply `max_stocks` limit
2. **Step 3**: For each stock:
   - Fetch price history (apply price/volume filters)
   - Fetch ticker details for market cap (apply market cap filter)
   - Calculate SMAs (apply sufficient history filter)
3. Both price history and ticker details are cached (24-hour TTL)

**Market Cap Filtering** (enabled as of January 2025):
- Uses `/v3/reference/tickers/{ticker}` endpoint to fetch market cap
- Cached separately from price data (cache key: `details:{ticker}`)
- Only fetched if `min_market_cap > 0` (optimization)
- Stocks with null/missing market cap are excluded
- Adds 1 API call per stock (mitigated by caching)

This approach ensures filters work correctly with API limitations while maintaining reasonable performance.

## Development Automation (Hooks)

The project uses Kiro agent hooks to automate development workflows:

### Active Hooks

1. **format-python-on-save**
   - **Trigger**: When Python files in `backend/` are edited
   - **Action**: Automatically format code using black
   - **Purpose**: Maintain consistent Python code formatting

2. **lint-frontend-on-save**
   - **Trigger**: When TypeScript/React files in `frontend/src/` are edited
   - **Action**: Run ESLint to catch issues
   - **Purpose**: Ensure code quality and catch TypeScript/React errors early

3. **test-backend-on-change**
   - **Trigger**: When service or API files are modified
   - **Action**: Run pytest test suite
   - **Purpose**: Automatically verify functionality and catch regressions

4. **review-requirements-on-service**
   - **Trigger**: When new service files are created in `backend/services/`
   - **Action**: Prompt agent to review requirements document
   - **Purpose**: Ensure new implementations align with spec requirements

5. **validate-env-on-config-change**
   - **Trigger**: When `.env` or `config.py` files are modified
   - **Action**: Prompt agent to verify environment variables
   - **Purpose**: Prevent runtime errors from missing configuration

6. **update-steering-regularly**
   - **Trigger**: After agent interactions
   - **Action**: Review and update steering files if meaningful changes occurred
   - **Purpose**: Keep tech stack, structure, and product docs synchronized

### Managing Hooks

View and manage hooks through:
- **Command Palette**: Search for "Kiro Hook" commands
- **Explorer View**: "Agent Hooks" section in sidebar
- **Hook Files**: Located in `.kiro/hooks/` directory

### Adding Development Tools

When adding linting, formatting, or testing tools:
1. Install the tool as a dev dependency
2. Configure in project settings
3. Create or modify hooks to integrate with workflow
4. Document the tool and hook in this section
