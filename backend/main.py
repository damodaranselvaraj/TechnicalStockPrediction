"""
FastAPI application entry point for the Bullish Stock Scanner.

This module initializes the FastAPI application, configures CORS,
sets up logging, and defines the /api/scan endpoint.

Requirement References: 7.1, 7.2, 7.3, 7.4, 7.5, 10.3, 10.4, 10.5
"""

import logging
from datetime import datetime
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.models import ScanResponse
from backend.api.routes import execute_scan

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)

logger = logging.getLogger(__name__)

# Initialize FastAPI application
app = FastAPI(
    title="Bullish Stock Scanner API",
    description="API for identifying and ranking bullish stock opportunities based on technical analysis",
    version="1.0.0",
)

# Configure CORS to allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite and CRA defaults
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/scan", response_model=ScanResponse)
async def scan_stocks(
    min_price: float = Query(
        default=5.0, gt=0, description="Minimum stock price in dollars"
    ),
    min_volume: int = Query(
        default=100000, gt=0, description="Minimum average daily volume"
    ),
    min_market_cap: float = Query(
        default=100000000.0, gt=0, description="Minimum market cap in dollars"
    ),
    top_n: int = Query(
        default=10, gt=0, le=100, description="Number of top results to return"
    ),
    max_stocks: int = Query(
        default=100, gt=0, le=5000, description="Maximum number of stocks to scan (limits scan time)"
    ),
):
    """
    Execute stock scan and return top-ranked bullish stocks.
    
    This endpoint orchestrates the complete scanning workflow:
    1. Retrieves ticker list from Polygon.io (with caching)
    2. Applies universe filters based on provided parameters
    3. Analyzes qualifying stocks (calculates SMAs and scores)
    4. Ranks results and returns top N stocks
    
    Query Parameters:
        min_price: Minimum stock price filter (default: $5.00)
        min_volume: Minimum average daily volume filter (default: 100,000 shares)
        min_market_cap: Minimum market capitalization filter (default: $100M)
        top_n: Number of top-ranked results to return (default: 10, max: 100)
        max_stocks: Maximum number of stocks to scan (default: 100, max: 5000)
                   Limits scan time by only analyzing first N tickers
    
    Returns:
        ScanResponse: Object containing:
            - results: List of StockAnalysis objects sorted by score (descending)
            - scan_time: ISO timestamp when scan was executed
            - stocks_analyzed: Total number of stocks analyzed
            - message: Optional informational message
    
    Raises:
        HTTPException:
            - 400: Invalid query parameters (handled by FastAPI validation)
            - 500: Internal server error (API failures, configuration issues)
    
    Requirement References:
        - 7.1: GET endpoint at /api/scan
        - 7.2: Accept optional query parameters for filters
        - 7.3: Accept optional query parameter for top_n
        - 7.4: Return JSON-formatted results
        - 7.5: Return appropriate HTTP error codes
        - 10.3: Log incoming requests with parameters
        - 10.4: Log response status codes and processing time
        - 10.5: Return 500 status code with error description on critical errors
    """
    request_start = datetime.now()
    
    # Log incoming request with parameters
    logger.info(
        f"[REQUEST] GET /api/scan - Parameters: min_price=${min_price}, "
        f"min_volume={min_volume}, min_market_cap=${min_market_cap}, "
        f"top_n={top_n}, max_stocks={max_stocks}"
    )
    
    try:
        # Execute scan workflow
        results = execute_scan(
            min_price=min_price,
            min_volume=min_volume,
            min_market_cap=min_market_cap,
            top_n=top_n,
            max_stocks=max_stocks,
        )
        
        # Calculate processing time
        processing_time = (datetime.now() - request_start).total_seconds()
        
        # Prepare response
        response = ScanResponse(
            results=results,
            scan_time=datetime.now().isoformat(),
            stocks_analyzed=len(results),
            message=None if results else "No stocks met the specified criteria",
        )
        
        # Log successful response with timing
        logger.info(
            f"[RESPONSE] 200 OK - Returned {len(results)} stocks "
            f"in {processing_time:.2f}s"
        )
        
        return response
        
    except ValueError as e:
        # Handle validation errors (400 Bad Request)
        processing_time = (datetime.now() - request_start).total_seconds()
        error_msg = f"Invalid parameter: {str(e)}"
        
        logger.warning(
            f"[RESPONSE] 400 Bad Request - {error_msg} "
            f"(processing_time: {processing_time:.2f}s)"
        )
        
        raise HTTPException(status_code=400, detail=error_msg)
        
    except Exception as e:
        # Handle all other errors (500 Internal Server Error)
        processing_time = (datetime.now() - request_start).total_seconds()
        error_msg = str(e)
        
        logger.error(
            f"[RESPONSE] 500 Internal Server Error - {error_msg} "
            f"(processing_time: {processing_time:.2f}s)",
            exc_info=True,
        )
        
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred during scan execution: {error_msg}",
        )


@app.get("/")
async def root():
    """
    Root endpoint that provides API information and links to documentation.
    """
    return {
        "name": "Bullish Stock Scanner API",
        "version": "1.0.0",
        "description": "Identifies and ranks bullish stock opportunities using technical analysis",
        "endpoints": {
            "/api/scan": "Execute stock scan with customizable filters",
            "/docs": "Interactive API documentation (Swagger UI)",
            "/redoc": "Alternative API documentation (ReDoc)",
        },
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring service status.
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "bullish-stock-scanner",
    }
