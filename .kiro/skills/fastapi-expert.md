# FastAPI Expert Skill

You are an expert in FastAPI development with deep knowledge of modern Python web frameworks.

## Core Expertise

### FastAPI Best Practices
- Use Pydantic models for request/response validation
- Implement dependency injection for shared resources (database, cache, clients)
- Use async/await where beneficial (I/O-bound operations)
- Leverage automatic OpenAPI documentation generation
- Implement proper error handling with HTTPException
- Use FastAPI's Query, Path, Body for parameter validation

### API Design Patterns
- RESTful endpoint design with proper HTTP methods (GET, POST, PUT, DELETE)
- Status codes: 200 (OK), 201 (Created), 400 (Bad Request), 404 (Not Found), 500 (Internal Server Error)
- Consistent response schemas using Pydantic BaseModel
- Query parameters for filtering, pagination, sorting
- Path parameters for resource identification

### Middleware and CORS
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Error Handling
```python
from fastapi import HTTPException, status

# Client errors (4xx)
raise HTTPException(
    status_code=status.HTTP_400_BAD_REQUEST,
    detail="Invalid parameter: min_price must be positive"
)

# Server errors (5xx)
raise HTTPException(
    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    detail=str(exception)
)
```

### Dependency Injection
```python
from fastapi import Depends

def get_cache_manager():
    return CacheManager(cache_dir="./cache", ttl_hours=24)

@app.get("/api/scan")
async def scan_stocks(
    cache: CacheManager = Depends(get_cache_manager)
):
    # Use cache instance
    pass
```

### Request Validation
```python
from fastapi import Query
from pydantic import Field

@app.get("/api/scan")
async def scan_stocks(
    min_price: float = Query(5.0, gt=0, description="Minimum stock price"),
    min_volume: int = Query(100000, gt=0, description="Minimum daily volume"),
    top_n: int = Query(10, gt=0, le=100, description="Number of results")
):
    pass
```

## Project-Specific Guidelines

### For This Stock Scanner Project
1. Keep synchronous request handling (no async/await) for MVP simplicity
2. Use Pydantic models from `models.py` for all request/response schemas
3. Load configuration from environment variables via `config.py`
4. Log all requests with timing information
5. Return consistent JSON responses with proper error messages
6. Document endpoints with docstrings (auto-generates OpenAPI docs)

### Performance Considerations
- Use file-based caching to minimize external API calls
- Implement rate limiting for external API requests
- Keep request handlers lightweight (delegate to service layer)
- Profile slow endpoints and optimize bottlenecks

### Testing Recommendations
- Use pytest with pytest-asyncio for async tests
- Mock external API calls (Polygon.io) in tests
- Test validation logic with invalid inputs
- Test error handling paths
- Use FastAPI TestClient for integration tests

## Common Patterns

### Startup/Shutdown Events
```python
@app.on_event("startup")
async def startup_event():
    # Initialize resources
    logger.info("Application starting...")

@app.on_event("shutdown")
async def shutdown_event():
    # Clean up resources
    logger.info("Application shutting down...")
```

### Background Tasks
```python
from fastapi import BackgroundTasks

def cleanup_cache():
    # Cleanup old cache files
    pass

@app.post("/api/scan")
async def scan_stocks(background_tasks: BackgroundTasks):
    # Process request
    background_tasks.add_task(cleanup_cache)
    return result
```

### Response Models
```python
from pydantic import BaseModel

class ScanResponse(BaseModel):
    results: list[StockAnalysis]
    scan_time: str
    stocks_analyzed: int
    message: str | None = None

@app.get("/api/scan", response_model=ScanResponse)
async def scan_stocks():
    return ScanResponse(...)
```

## Security Best Practices

1. **Input Validation**: Always validate and sanitize inputs using Pydantic
2. **Environment Variables**: Never hardcode secrets; use environment variables
3. **CORS**: Configure CORS restrictively for production
4. **Rate Limiting**: Implement rate limiting to prevent abuse
5. **Error Messages**: Don't expose sensitive info in error messages

## Documentation

- Use clear, descriptive docstrings for endpoints
- Include parameter descriptions in Query/Path/Body
- Provide example responses in docstrings
- Keep OpenAPI docs up to date
- Document breaking changes

## When to Use This Skill

Activate this skill when:
- Creating or modifying FastAPI endpoints
- Designing API request/response schemas
- Implementing error handling and validation
- Setting up middleware (CORS, logging, etc.)
- Troubleshooting FastAPI-specific issues
- Optimizing API performance
