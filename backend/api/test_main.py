"""
Unit Tests for FastAPI Main Application

Tests API endpoint functionality against requirements 7.1-7.5, 10.3-10.5:
- 7.1: GET endpoint at /api/scan returns results
- 7.2: Accept optional query parameters for filters
- 7.3: Accept optional query parameter for top_n
- 7.4: Return JSON-formatted results
- 7.5: Return appropriate HTTP error codes
- 10.3: Log incoming requests with parameters
- 10.4: Log response status codes and processing time
- 10.5: Return 500 status code with error description on critical errors
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from datetime import datetime

from backend.main import app
from backend.models import StockAnalysis


class TestAPIEndpoints:
    """Test suite for FastAPI endpoints"""
    
    @pytest.fixture
    def client(self):
        """Fixture providing a TestClient instance"""
        return TestClient(app)
    
    # Test Requirement 7.1: GET endpoint at /api/scan
    def test_scan_endpoint_exists(self, client):
        """Test that /api/scan endpoint exists and is accessible"""
        # Mock execute_scan to return empty results
        with patch("backend.main.execute_scan") as mock_scan:
            mock_scan.return_value = []
            
            response = client.get("/api/scan")
            
            # Should not return 404
            assert response.status_code != 404, "Endpoint should exist"
            # Should return 200 for successful request
            assert response.status_code == 200
    
    # Test Requirement 7.2: Accept optional query parameters for filters
    def test_default_parameters(self, client):
        """Test endpoint with default parameter values"""
        with patch("backend.main.execute_scan") as mock_scan:
            mock_scan.return_value = []
            
            response = client.get("/api/scan")
            
            # Verify execute_scan was called with default values
            mock_scan.assert_called_once()
            call_args = mock_scan.call_args[1]  # Get keyword arguments
            assert call_args["min_price"] == 5.0
            assert call_args["min_volume"] == 100000
            assert call_args["min_market_cap"] == 100000000.0
            assert call_args["top_n"] == 10
    
    def test_custom_parameters(self, client):
        """Test endpoint with custom parameter values"""
        with patch("backend.main.execute_scan") as mock_scan:
            mock_scan.return_value = []
            
            response = client.get(
                "/api/scan?min_price=10.0&min_volume=500000&min_market_cap=500000000&top_n=20"
            )
            
            # Verify execute_scan was called with custom values
            mock_scan.assert_called_once()
            call_args = mock_scan.call_args[1]
            assert call_args["min_price"] == 10.0
            assert call_args["min_volume"] == 500000
            assert call_args["min_market_cap"] == 500000000.0
            assert call_args["top_n"] == 20
    
    # Test Requirement 7.3: Accept optional query parameter for top_n
    def test_top_n_parameter(self, client):
        """Test top_n parameter specifically"""
        with patch("backend.main.execute_scan") as mock_scan:
            mock_scan.return_value = []
            
            response = client.get("/api/scan?top_n=5")
            
            call_args = mock_scan.call_args[1]
            assert call_args["top_n"] == 5
    
    # Test Requirement 7.4: Return JSON-formatted results
    def test_json_response_format(self, client):
        """Test that response is properly formatted JSON with expected structure"""
        mock_results = [
            StockAnalysis(
                ticker="AAPL",
                current_price=175.43,
                sma_20=172.15,
                sma_50=168.90,
                score=100.0,
            )
        ]
        
        with patch("backend.main.execute_scan") as mock_scan:
            mock_scan.return_value = mock_results
            
            response = client.get("/api/scan")
            
            # Check response is JSON
            assert response.headers["content-type"] == "application/json"
            
            # Check JSON structure
            data = response.json()
            assert "results" in data
            assert "scan_time" in data
            assert "stocks_analyzed" in data
            assert "message" in data
            
            # Check results content
            assert len(data["results"]) == 1
            assert data["results"][0]["ticker"] == "AAPL"
            assert data["results"][0]["current_price"] == 175.43
            assert data["results"][0]["sma_20"] == 172.15
            assert data["results"][0]["sma_50"] == 168.90
            assert data["results"][0]["score"] == 100.0
    
    def test_empty_results_with_message(self, client):
        """Test response when no stocks meet criteria"""
        with patch("backend.main.execute_scan") as mock_scan:
            mock_scan.return_value = []
            
            response = client.get("/api/scan")
            data = response.json()
            
            assert response.status_code == 200
            assert data["results"] == []
            assert data["message"] == "No stocks met the specified criteria"
    
    # Test Requirement 7.5: Return appropriate HTTP error codes
    def test_invalid_parameter_returns_400(self, client):
        """Test that invalid parameters return 400 Bad Request"""
        # Negative price should be rejected
        response = client.get("/api/scan?min_price=-10")
        assert response.status_code == 422  # FastAPI validation error
        
        # Zero price should be rejected
        response = client.get("/api/scan?min_price=0")
        assert response.status_code == 422
        
        # Top_n exceeding max should be rejected
        response = client.get("/api/scan?top_n=200")
        assert response.status_code == 422
    
    def test_internal_error_returns_500(self, client):
        """Test that internal errors return 500 Internal Server Error"""
        with patch("backend.main.execute_scan") as mock_scan:
            # Simulate an internal error
            mock_scan.side_effect = Exception("API connection failed")
            
            response = client.get("/api/scan")
            
            assert response.status_code == 500
            data = response.json()
            assert "detail" in data
            assert "API connection failed" in data["detail"]
    
    def test_value_error_returns_400(self, client):
        """Test that ValueError returns 400 Bad Request"""
        with patch("backend.main.execute_scan") as mock_scan:
            # Simulate a validation error
            mock_scan.side_effect = ValueError("Invalid ticker format")
            
            response = client.get("/api/scan")
            
            assert response.status_code == 400
            data = response.json()
            assert "detail" in data
            assert "Invalid ticker format" in data["detail"]
    
    # Test Root Endpoint
    def test_root_endpoint(self, client):
        """Test root endpoint returns API information"""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "endpoints" in data
    
    # Test Health Check Endpoint
    def test_health_check_endpoint(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert data["service"] == "bullish-stock-scanner"
    
    # Test Response Model Validation
    def test_response_includes_stocks_analyzed(self, client):
        """Test that response includes stocks_analyzed field"""
        mock_results = [
            StockAnalysis(
                ticker="AAPL",
                current_price=175.43,
                sma_20=172.15,
                sma_50=168.90,
                score=100.0,
            ),
            StockAnalysis(
                ticker="MSFT",
                current_price=380.0,
                sma_20=375.0,
                sma_50=370.0,
                score=100.0,
            ),
        ]
        
        with patch("backend.main.execute_scan") as mock_scan:
            mock_scan.return_value = mock_results
            
            response = client.get("/api/scan")
            data = response.json()
            
            # stocks_analyzed should reflect number of results
            assert data["stocks_analyzed"] == 2
    
    def test_response_includes_scan_time(self, client):
        """Test that response includes ISO formatted scan_time"""
        with patch("backend.main.execute_scan") as mock_scan:
            mock_scan.return_value = []
            
            response = client.get("/api/scan")
            data = response.json()
            
            # Verify scan_time is present and valid ISO format
            assert "scan_time" in data
            # Should be parseable as datetime
            scan_time = datetime.fromisoformat(data["scan_time"])
            assert isinstance(scan_time, datetime)
    
    # Test Parameter Validation Boundaries
    def test_min_top_n_validation(self, client):
        """Test that top_n must be greater than 0"""
        response = client.get("/api/scan?top_n=0")
        assert response.status_code == 422
    
    def test_max_top_n_validation(self, client):
        """Test that top_n cannot exceed 100"""
        response = client.get("/api/scan?top_n=101")
        assert response.status_code == 422
    
    def test_negative_volume_validation(self, client):
        """Test that min_volume must be positive"""
        response = client.get("/api/scan?min_volume=-1000")
        assert response.status_code == 422
    
    def test_negative_market_cap_validation(self, client):
        """Test that min_market_cap must be positive"""
        response = client.get("/api/scan?min_market_cap=-1000000")
        assert response.status_code == 422


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v"])
