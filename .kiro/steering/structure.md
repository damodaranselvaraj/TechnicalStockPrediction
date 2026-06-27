# Project Structure

## MVP Status: ✅ COMPLETE - All Components Implemented

**Implementation Date**: January 2025
**Status**: All 31 tasks completed. Backend services, frontend components, and full integration are operational.

## Quick Start

To run the completed MVP:

1. **Backend**: `cd backend && pip install -r requirements.txt && uvicorn main:app --reload`
2. **Frontend**: `cd frontend && npm install && npm run dev`
3. **Access**: http://localhost:5173

Ensure `POLYGON_TOKEN` is set in `backend/.env` before running.

## Current Organization

The project follows a full-stack architecture with separate backend and frontend directories:

```
TechnicalStockPrediction/
├── .git/                          # Git version control
├── .kiro/                         # Kiro AI assistant configuration
│   ├── specs/                     # Specification documents
│   │   └── bullish-stock-scanner-mvp/
│   │       ├── .config.kiro       # Spec configuration
│   │       ├── requirements.md    # Feature requirements
│   │       ├── design.md          # Technical design
│   │       └── tasks.md           # Implementation tasks
│   ├── hooks/                     # Agent automation hooks
│   │   ├── format-python-on-save.kiro.hook
│   │   ├── lint-frontend-on-save.kiro.hook
│   │   ├── test-backend-on-change.kiro.hook
│   │   ├── review-requirements-on-service.kiro.hook
│   │   ├── validate-env-on-config-change.kiro.hook
│   │   └── update-steering-regularly.kiro.hook
│   ├── skills/                    # Reusable AI expertise modules
│   │   ├── README.md              # Skills directory overview
│   │   ├── fastapi-expert.md      # FastAPI development expertise
│   │   ├── react-typescript-expert.md  # React + TypeScript expertise
│   │   ├── financial-api-expert.md     # Financial data API expertise
│   │   ├── python-testing-expert.md    # Testing with pytest
│   │   └── technical-analysis-expert.md # Stock trading technical analysis
│   ├── agents/                    # Custom agent definitions
│   │   ├── project-health-checker.md       # Project audit and health check agent
│   │   ├── api-integration-tester.md       # API integration validation agent
│   │   ├── technical-indicator-validator.md # Technical calculation validator
│   │   └── TECHNICAL_INDICATOR_VALIDATOR_USAGE.md # Validator usage guide
│   └── steering/                  # AI guidance documents
│       ├── tech.md                # Technology stack
│       ├── structure.md           # Project structure (this file)
│       └── product.md             # Product overview
├── backend/                       # FastAPI backend service
│   ├── api/                       # API endpoint definitions
│   │   ├── routes.py              # /api/scan workflow orchestration
│   │   ├── test_main.py           # FastAPI app tests
│   │   ├── test_routes.py         # Routes unit tests
│   │   ├── test_routes_integration.py  # End-to-end integration tests
│   │   └── __init__.py            # Package initialization
│   ├── services/                  # Business logic components
│   │   ├── polygon_client.py      # Polygon.io/Massive API integration
│   │   ├── cache_manager.py       # File-based caching system
│   │   ├── universe_filter.py     # Stock filtering by criteria
│   │   ├── sma_calculator.py      # Simple Moving Average calculations
│   │   ├── scoring_engine.py      # Bullish scoring algorithm
│   │   ├── result_ranker.py       # Ranking and top N selection
│   │   ├── test_polygon_client.py # PolygonClient tests
│   │   ├── test_cache_manager.py  # CacheManager tests
│   │   ├── test_universe_filter.py # UniverseFilter tests
│   │   ├── test_sma_calculator.py # SMACalculator tests
│   │   ├── test_scoring_engine.py # ScoringEngine tests
│   │   ├── test_result_ranker.py  # ResultRanker tests
│   │   ├── POLYGON_CLIENT_IMPLEMENTATION.md  # Client documentation
│   │   ├── SMA_CALCULATOR_USAGE.md          # Calculator usage guide
│   │   ├── UNIVERSE_FILTER_IMPLEMENTATION.md # Filter documentation
│   │   ├── TASK_4.3_COMPLETION.md           # ScoringEngine completion
│   │   ├── TASK_4.4_COMPLETION.md           # ResultRanker completion
│   │   ├── scoring_engine_demo.py           # Demo script
│   │   ├── result_ranker_example.py         # Usage example
│   │   ├── universe_filter_demo.py          # Demo script
│   │   └── __init__.py            # Package initialization
│   ├── utils/                     # Utility functions
│   │   ├── rate_limiter.py        # API rate limiting
│   │   ├── logging_config.py      # Logging configuration
│   │   ├── test_rate_limiter.py   # RateLimiter tests
│   │   ├── rate_limiter_demo.py   # Demo script
│   │   ├── rate_limiter_example.py # Usage example
│   │   ├── README.md              # Utils documentation
│   │   ├── TASK_2.2_COMPLETION.md # RateLimiter completion
│   │   └── __init__.py            # Package initialization
│   ├── cache/                     # Cache file storage (gitignored)
│   │   └── .gitkeep               # Preserve directory
│   ├── main.py                    # FastAPI application entry point
│   ├── config.py                  # Configuration and environment variables
│   ├── models.py                  # Pydantic data models
│   ├── conftest.py                # Pytest configuration and fixtures
│   ├── requirements.txt           # Python dependencies
│   ├── validate_api.py            # API validation script
│   ├── README_API.md              # API documentation
│   ├── .env                       # Environment variables (gitignored)
│   ├── .env.example               # Example environment configuration
│   └── __init__.py                # Package initialization
├── frontend/                      # React frontend application
│   ├── src/
│   │   ├── components/            # React components
│   │   │   ├── ScanForm.tsx       # Filter input form with CloudScape
│   │   │   ├── ResultsTable.tsx   # Results table with CloudScape
│   │   │   └── LoadingState.tsx   # Loading indicator
│   │   ├── services/              # API communication layer
│   │   │   └── api.ts             # Backend API client
│   │   ├── types/                 # TypeScript interfaces
│   │   │   └── index.ts           # Shared type definitions
│   │   ├── App.tsx                # Main application component
│   │   └── main.tsx               # Application entry point
│   ├── public/                    # Static assets
│   ├── package.json               # Node dependencies and scripts
│   ├── vite.config.ts             # Vite build configuration
│   ├── tsconfig.json              # TypeScript configuration
│   ├── tsconfig.node.json         # TypeScript config for Node
│   ├── eslint.config.js           # ESLint configuration
│   ├── index.html                 # HTML entry point
│   ├── .env                       # Environment variables (gitignored)
│   └── .env.example               # Example frontend configuration
└── README.md                      # Project documentation
```

## Directory Responsibilities

### Backend (`backend/`)
- **api/**: REST endpoint definitions and request handling
- **services/**: Core business logic (filtering, analysis, scoring)
- **utils/**: Shared utilities (rate limiting, logging)
- **cache/**: Local file storage for API response caching
- **Root files**: Application entry point, configuration, data models

### Frontend (`frontend/`)
- **components/**: Reusable React UI components using CloudScape
- **services/**: Backend API communication layer
- **types/**: TypeScript type definitions and interfaces
- **styles/**: Global CSS styles
- **Root files**: Application setup, build configuration

### Spec Files (`.kiro/specs/bullish-stock-scanner-mvp/`)
- **requirements.md**: Functional requirements in EARS format
- **design.md**: Technical design with architecture, algorithms, and interfaces
- **tasks.md**: Implementation task breakdown with dependency graph
- **.config.kiro**: Spec metadata (workflow type, spec type)

### Hooks (`.kiro/hooks/`)
Agent automation hooks that trigger actions based on IDE events:
- **format-python-on-save**: Auto-format Python code with black when files are saved
- **lint-frontend-on-save**: Run ESLint on TypeScript/React files when saved
- **test-backend-on-change**: Run pytest when service or API files are modified
- **review-requirements-on-service**: Prompt to review requirements when creating new services
- **validate-env-on-config-change**: Verify environment variables when config files change
- **update-steering-regularly**: Auto-update steering files after major changes

Hooks provide automated quality checks, formatting, and testing throughout development.

### Skills (`.kiro/skills/`)
Reusable AI expertise modules that provide specialized knowledge:
- **fastapi-expert.md**: FastAPI development, API design, middleware, error handling
- **react-typescript-expert.md**: React with TypeScript, CloudScape components, hooks
- **financial-api-expert.md**: Polygon.io/Massive API integration, technical indicators, caching
- **python-testing-expert.md**: pytest, mocking, test-driven development, FastAPI testing
- **technical-analysis-expert.md**: Stock trading indicators, patterns, stage analysis, strategies

Skills automatically activate based on context or can be manually referenced with `#skill-name`.

### Agents (`.kiro/agents/`)
Custom specialized agents for specific project tasks:
- **project-health-checker.md**: Comprehensive project audit agent that reviews file structure, configurations, documentation, code alignment, and implementation readiness. Generates structured reports with healthy items, warnings, critical issues, and prioritized next steps.
- **api-integration-tester.md**: Validates Polygon.io/Massive REST API integration including authentication, endpoint testing, data quality, rate limiting, error handling, and caching. Critical for ensuring external API dependency works correctly.
- **technical-indicator-validator.md**: Validates mathematical correctness of all technical analysis calculations (SMA, volume analysis, scoring algorithms, stage classification, entry/stop/target calculations). Compares against reference implementations and tests edge cases.
- **TECHNICAL_INDICATOR_VALIDATOR_USAGE.md**: Usage guide and best practices for the technical indicator validator.

Custom agents can be invoked via the invoke_sub_agent tool for specialized workflows.

## Key Conventions

### Code Organization
- Backend uses service-oriented architecture with clear separation of concerns
- Frontend follows component-based architecture with unidirectional data flow
- Each service/component has a single, well-defined responsibility

### File Naming
- Python: snake_case for files and functions
- TypeScript/React: PascalCase for component files, camelCase for functions
- Configuration files: lowercase with appropriate extensions

### Data Flow
1. Frontend form → API client → Backend endpoint
2. Backend endpoint → Workflow orchestration → Services (filter, calculate, score, rank)
3. Services → Polygon.io API (with caching layer)
4. Results flow back: Services → Endpoint → API client → Frontend table

### Gitignore Patterns
- `backend/cache/` - cached API responses
- `backend/.env` - API tokens and secrets
- `frontend/.env` - frontend configuration
- `node_modules/` - npm dependencies
- `venv/` or `backend/venv/` - Python virtual environment
- `__pycache__/` - Python bytecode

### Environment Variables
- Backend: `POLYGON_TOKEN`, `CACHE_DIR`, `CACHE_TTL_HOURS`, `LOG_LEVEL`
- Frontend: `VITE_API_URL` (points to backend, default http://localhost:8000)

## Development Workflow

1. **Backend Development**: Implement services → Wire up workflow → Create endpoints → Test with curl/Postman
2. **Frontend Development**: Build components → Integrate with API → Test in browser
3. **Integration**: Configure CORS → Test end-to-end flow → Verify caching behavior

### Automated Development Support

The project uses hooks and skills to automate workflows and provide expert guidance:

#### Development Hooks (Active)
- Files auto-format on save (Python with black, frontend with ESLint)
- Tests run automatically when service files change
- Requirements reviewed when creating new services
- Environment variables validated on config changes
- Steering docs updated after significant changes

#### AI Skills (Available)
Skills provide context-aware expertise and activate automatically:
- **Backend**: FastAPI patterns, Python testing, financial API integration
- **Frontend**: React + TypeScript, CloudScape components
- **Domain**: Technical analysis, trading indicators, scoring algorithms

View hooks in `.kiro/hooks/` and skills in `.kiro/skills/`.

#### Custom Agents (Available)
Specialized agents for project-wide tasks:
- **project-health-checker**: Run comprehensive project audits anytime to check completeness, identify issues, verify consistency, and get prioritized next steps
- **api-integration-tester**: Validate Polygon.io/Massive REST API integration including authentication, endpoints, data quality, rate limiting, error handling, and caching
- **technical-indicator-validator**: Validate mathematical correctness of all technical analysis calculations (SMA, scoring, stage classification, etc.) with reference comparisons and edge case testing

Invoke agents for specific workflows requiring deep analysis or multi-file coordination.

## Future Structure Enhancements (Phase 2)
- `backend/db/`: Database models and migrations when moving beyond file cache
- `docs/`: API documentation, architecture diagrams, deployment guides
- `scripts/`: Automation scripts for deployment, data seeding, backups
- `frontend/tests/`: Frontend unit and integration tests
- Docker and container configuration files

**Note**: Unit tests are already implemented for all backend services in the `services/` and `utils/` directories. Integration tests exist in `backend/api/test_routes_integration.py`.
