"""
Unit tests for the Polygon Client.

Tests authentication, error handling, retry logic, and data retrieval methods.
Uses mocking to avoid actual API calls during testing.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import requests
from datetime import datetime, timedelta

from backend.services.polygon_client import PolygonClient
from backend.models import StockPrice


class TestPolygonClientInit:
    """Tests for PolygonClient initialization."""
    
    def test_init_with_valid_token(self):
        """Test initialization with valid API token."""
        client = PolygonClient(api_token="test_token_123")
        
        assert client.api_token == "test_token_123"
        assert client.base_url == "https://api.massive.com"
        assert client.max_retries == 3
        assert client.retry_delay == 1.0
        assert client.rate_limiter is not None
    
    def test_init_with_custom_rate_limit(self):
        """Test initialization with custom rate limit."""
        client = PolygonClient(api_token="test_token", rate_limit_per_minute=10)
        
        assert client.rate_limiter.requests_per_minute == 10
    
    def test_init_with_custom_base_url(self):
        """Test initialization with custom base URL."""
        client = PolygonClient(
            api_token="test_token",
            base_url="https://custom.api.com/"
        )
        
        # Should strip trailing slash
        assert client.base_url == "https://custom.api.com"
    
    def test_init_with_empty_token(self):
        """Test initialization fails with empty token."""
        with pytest.raises(ValueError, match="API token is required"):
            PolygonClient(api_token="")
    
    def test_init_with_none_token(self):
        """Test initialization fails with None token."""
        with pytest.raises(ValueError, match="API token is required"):
            PolygonClient(api_token=None)


class TestPolygonClientMakeRequest:
    """Tests for _make_request method."""
    
    @patch('backend.services.polygon_client.requests.get')
    def test_make_request_success(self, mock_get):
        """Test successful API request."""
        # Setup mock
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "OK",
            "results": [{"ticker": "AAPL"}]
        }
        mock_get.return_value = mock_response
        
        # Make request
        client = PolygonClient(api_token="test_token")
        result = client._make_request("https://api.massive.com/test", params={})
        
        # Verify
        assert result["status"] == "OK"
        assert len(result["results"]) == 1
        mock_get.assert_called_once()
        
        # Verify API token was added
        call_args = mock_get.call_args
        assert call_args.kwargs["params"]["apiKey"] == "test_token"
    
    @patch('backend.services.polygon_client.requests.get')
    def test_make_request_adds_api_token(self, mock_get):
        """Test that API token is automatically added to params."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "OK"}
        mock_get.return_value = mock_response
        
        client = PolygonClient(api_token="my_token")
        client._make_request("https://api.massive.com/test", params={"limit": 100})
        
        # Check that both custom param and apiKey were included
        call_args = mock_get.call_args
        params = call_args.kwargs["params"]
        assert params["apiKey"] == "my_token"
        assert params["limit"] == 100
    
    @patch('backend.services.polygon_client.requests.get')
    @patch('backend.services.polygon_client.time.sleep')
    def test_make_request_retries_on_429(self, mock_sleep, mock_get):
        """Test retry logic for rate limit errors (429)."""
        # First call returns 429, second call succeeds
        mock_response_429 = Mock()
        mock_response_429.status_code = 429
        
        mock_response_ok = Mock()
        mock_response_ok.status_code = 200
        mock_response_ok.json.return_value = {"status": "OK"}
        
        mock_get.side_effect = [mock_response_429, mock_response_ok]
        
        client = PolygonClient(api_token="test_token")
        result = client._make_request("https://api.massive.com/test", params={})
        
        # Verify retry happened
        assert mock_get.call_count == 2
        assert mock_sleep.call_count == 1
        assert result["status"] == "OK"
    
    @patch('backend.services.polygon_client.requests.get')
    def test_make_request_fails_on_401(self, mock_get):
        """Test that 401 errors are not retried."""
        mock_response = Mock()
        mock_response.status_code = 401
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("401")
        mock_get.return_value = mock_response
        
        client = PolygonClient(api_token="invalid_token")
        
        with pytest.raises(requests.exceptions.HTTPError):
            client._make_request("https://api.massive.com/test", params={})
        
        # Should not retry on 401
        assert mock_get.call_count == 1
    
    @patch('backend.services.polygon_client.requests.get')
    def test_make_request_fails_on_404(self, mock_get):
        """Test that 404 errors are not retried."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("404")
        mock_get.return_value = mock_response
        
        client = PolygonClient(api_token="test_token")
        
        with pytest.raises(requests.exceptions.HTTPError):
            client._make_request("https://api.massive.com/notfound", params={})
        
        # Should not retry on 404
        assert mock_get.call_count == 1
    
    @patch('backend.services.polygon_client.requests.get')
    @patch('backend.services.polygon_client.time.sleep')
    def test_make_request_retries_on_500(self, mock_sleep, mock_get):
        """Test retry logic for server errors (500)."""
        mock_response_500 = Mock()
        mock_response_500.status_code = 500
        
        mock_response_ok = Mock()
        mock_response_ok.status_code = 200
        mock_response_ok.json.return_value = {"status": "OK"}
        
        mock_get.side_effect = [mock_response_500, mock_response_ok]
        
        client = PolygonClient(api_token="test_token")
        result = client._make_request("https://api.massive.com/test", params={})
        
        # Verify retry happened
        assert mock_get.call_count == 2
        assert mock_sleep.call_count == 1
        assert result["status"] == "OK"
    
    @patch('backend.services.polygon_client.requests.get')
    @patch('backend.services.polygon_client.time.sleep')
    def test_make_request_exhausts_retries(self, mock_sleep, mock_get):
        """Test that request fails after max retries."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response
        
        client = PolygonClient(api_token="test_token")
        
        with pytest.raises(requests.exceptions.RequestException, match="failed after 3 attempts"):
            client._make_request("https://api.massive.com/test", params={})
        
        # Should have tried 3 times
        assert mock_get.call_count == 3
    
    @patch('backend.services.polygon_client.requests.get')
    def test_make_request_handles_api_error_status(self, mock_get):
        """Test handling of API-level error status."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "ERROR",
            "error": "Invalid ticker symbol"
        }
        mock_get.return_value = mock_response
        
        client = PolygonClient(api_token="test_token")
        
        with pytest.raises(ValueError, match="API error: Invalid ticker symbol"):
            client._make_request("https://api.massive.com/test", params={})


class TestPolygonClientGetTickers:
    """Tests for get_tickers method."""
    
    @patch.object(PolygonClient, '_make_request')
    def test_get_tickers_success(self, mock_make_request):
        """Test successful ticker retrieval."""
        mock_make_request.return_value = {
            "status": "OK",
            "results": [
                {"ticker": "AAPL", "name": "Apple Inc."},
                {"ticker": "MSFT", "name": "Microsoft Corp."}
            ]
        }
        
        client = PolygonClient(api_token="test_token")
        tickers = client.get_tickers(market="stocks")
        
        assert len(tickers) == 2
        assert tickers[0]["ticker"] == "AAPL"
        assert tickers[1]["ticker"] == "MSFT"
    
    @patch.object(PolygonClient, '_make_request')
    def test_get_tickers_pagination(self, mock_make_request):
        """Test ticker retrieval with pagination."""
        # First page has next_url, second page doesn't
        mock_make_request.side_effect = [
            {
                "status": "OK",
                "results": [{"ticker": "AAPL"}, {"ticker": "MSFT"}],
                "next_url": "https://api.massive.com/next_page"
            },
            {
                "status": "OK",
                "results": [{"ticker": "GOOGL"}, {"ticker": "AMZN"}]
            }
        ]
        
        client = PolygonClient(api_token="test_token")
        tickers = client.get_tickers(market="stocks")
        
        # Should have combined results from both pages
        assert len(tickers) == 4
        assert mock_make_request.call_count == 2
    
    @patch.object(PolygonClient, '_make_request')
    def test_get_tickers_empty_results(self, mock_make_request):
        """Test handling of empty ticker results."""
        mock_make_request.return_value = {
            "status": "OK",
            "results": []
        }
        
        client = PolygonClient(api_token="test_token")
        tickers = client.get_tickers(market="crypto")
        
        assert tickers == []
    
    @patch.object(PolygonClient, '_make_request')
    def test_get_tickers_passes_parameters(self, mock_make_request):
        """Test that get_tickers passes correct parameters."""
        mock_make_request.return_value = {
            "status": "OK",
            "results": []
        }
        
        client = PolygonClient(api_token="test_token")
        client.get_tickers(market="stocks", active=False, limit=500)
        
        # Check the call arguments
        call_args = mock_make_request.call_args
        # Access positional args correctly
        url = call_args.args[0] if call_args.args else call_args.kwargs.get('url')
        params = call_args.args[1] if len(call_args.args) > 1 else call_args.kwargs.get('params', {})
        
        assert "/v3/reference/tickers" in url
        assert params["market"] == "stocks"
        assert params["active"] == "false"
        assert params["limit"] == 500


class TestPolygonClientGetPriceHistory:
    """Tests for get_price_history method."""
    
    @patch.object(PolygonClient, '_make_request')
    def test_get_price_history_success(self, mock_make_request):
        """Test successful price history retrieval."""
        mock_make_request.return_value = {
            "status": "OK",
            "results": [
                {
                    "t": 1609459200000,  # 2021-01-01 in milliseconds
                    "c": 132.69,
                    "v": 99116600
                },
                {
                    "t": 1609545600000,  # 2021-01-02
                    "c": 133.72,
                    "v": 99116700
                }
            ]
        }
        
        client = PolygonClient(api_token="test_token")
        prices = client.get_price_history(ticker="AAPL", days=60)
        
        assert len(prices) == 2
        assert isinstance(prices[0], StockPrice)
        assert prices[0].ticker == "AAPL"
        assert prices[0].close == 132.69
        assert prices[0].volume == 99116600
        assert prices[0].date == "2021-01-01"
    
    @patch.object(PolygonClient, '_make_request')
    def test_get_price_history_empty_results(self, mock_make_request):
        """Test handling of empty price history."""
        mock_make_request.return_value = {
            "status": "OK",
            "results": []
        }
        
        client = PolygonClient(api_token="test_token")
        prices = client.get_price_history(ticker="INVALID", days=60)
        
        assert prices == []
    
    def test_get_price_history_empty_ticker(self):
        """Test that empty ticker raises ValueError."""
        client = PolygonClient(api_token="test_token")
        
        with pytest.raises(ValueError, match="Ticker symbol is required"):
            client.get_price_history(ticker="", days=60)
    
    @patch.object(PolygonClient, '_make_request')
    def test_get_price_history_uppercase_ticker(self, mock_make_request):
        """Test that ticker is converted to uppercase."""
        mock_make_request.return_value = {
            "status": "OK",
            "results": [
                {"t": 1609459200000, "c": 100.0, "v": 1000000}
            ]
        }
        
        client = PolygonClient(api_token="test_token")
        prices = client.get_price_history(ticker="aapl", days=60)
        
        # Check URL contains uppercase ticker
        call_args = mock_make_request.call_args
        url = call_args[0][0]
        assert "/ticker/AAPL/" in url
        
        # Check StockPrice has uppercase ticker
        assert prices[0].ticker == "AAPL"
    
    @patch.object(PolygonClient, '_make_request')
    def test_get_price_history_date_range(self, mock_make_request):
        """Test that correct date range is requested."""
        mock_make_request.return_value = {
            "status": "OK",
            "results": []
        }
        
        client = PolygonClient(api_token="test_token")
        client.get_price_history(ticker="AAPL", days=30)
        
        # Check URL contains date range
        call_args = mock_make_request.call_args
        url = call_args[0][0]
        
        # Should contain dates in YYYY-MM-DD format
        assert "/range/1/day/" in url
        # URL should have two dates separated by /
        parts = url.split('/')
        date_parts = [p for p in parts if '-' in p and len(p) == 10]
        assert len(date_parts) == 2  # from_date and to_date
    
    @patch.object(PolygonClient, '_make_request')
    def test_get_price_history_skips_bars_without_timestamp(self, mock_make_request):
        """Test that bars without timestamp are skipped."""
        mock_make_request.return_value = {
            "status": "OK",
            "results": [
                {"t": 1609459200000, "c": 100.0, "v": 1000000},
                {"c": 101.0, "v": 1000001},  # Missing timestamp
                {"t": 1609545600000, "c": 102.0, "v": 1000002}
            ]
        }
        
        client = PolygonClient(api_token="test_token")
        prices = client.get_price_history(ticker="AAPL", days=60)
        
        # Should only have 2 prices (one without timestamp skipped)
        assert len(prices) == 2
        assert prices[0].close == 100.0
        assert prices[1].close == 102.0


class TestPolygonClientIntegration:
    """Integration-style tests for PolygonClient."""
    
    @patch('backend.services.polygon_client.requests.get')
    def test_rate_limiter_integration(self, mock_get):
        """Test that rate limiter is called before requests."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "OK", "results": []}
        mock_get.return_value = mock_response
        
        client = PolygonClient(api_token="test_token", rate_limit_per_minute=60)
        
        # Make multiple requests
        for _ in range(3):
            client._make_request("https://api.massive.com/test", params={})
        
        # All requests should succeed
        assert mock_get.call_count == 3
        
        # Rate limiter should have recorded the requests
        assert client.rate_limiter.get_current_usage() <= 60
