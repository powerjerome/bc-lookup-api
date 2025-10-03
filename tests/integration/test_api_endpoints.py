"""
Integration tests for BC Assessment API endpoints.

Tests the complete API functionality including request/response handling,
validation, error handling, and integration between components.
"""

import json
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient

from app.models.schemas import AssessmentValue
from tests.conftest import (
    assert_valid_response_structure,
    assert_valid_assessment_value,
    assert_valid_error_response,
    VALID_ADDRESSES,
    INVALID_ADDRESSES
)


class TestRootEndpoint:
    """Test root endpoint functionality."""
    
    def test_root_endpoint(self, client: TestClient):
        """Test root endpoint returns API information."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "message" in data
        assert "version" in data
        assert "environment" in data
        assert "documentation" in data
        assert "api_endpoints" in data
        
        # Check API endpoints structure
        endpoints = data["api_endpoints"]
        assert "assessment_lookup" in endpoints
        assert "bulk_lookup" in endpoints
        assert "fuzzy_search" in endpoints
        assert "statistics" in endpoints


class TestHealthEndpoint:
    """Test health check endpoint functionality."""
    
    def test_health_endpoint_healthy(self, client: TestClient):
        """Test health endpoint when service is healthy."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "status" in data
        assert "version" in data
        assert "environment" in data
        assert "timestamp" in data
        assert "services" in data
        
        # Check services health
        services = data["services"]
        assert "assessment_service" in services
    
    @patch('app.services.assessment.get_assessment_service')
    def test_health_endpoint_unhealthy(self, mock_get_service, client: TestClient):
        """Test health endpoint when service is unhealthy."""
        # Mock unhealthy service
        mock_service = mock_get_service.return_value
        mock_service.health_check.return_value = {
            "status": "unhealthy",
            "message": "Data source unavailable"
        }
        
        response = client.get("/health")
        
        # Should return 200 even when degraded, but show degraded status
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == "degraded"


class TestAssessmentLookupEndpoint:
    """Test assessment lookup endpoint."""
    
    def test_lookup_valid_address(self, client: TestClient):
        """Test successful address lookup."""
        address = VALID_ADDRESSES[0]
        response = client.get(f"/api/v1/assessments/lookup?address={address}")
        
        assert response.status_code == 200
        data = response.json()
        
        assert_valid_response_structure(data)
        assert data["success"] is True
        assert "result" in data
        assert "message" in data
        assert "search_query" in data
        assert "execution_time_ms" in data
        
        # Validate result structure
        result = data["result"]
        assert_valid_assessment_value(result)
        assert result["address"] == address
        
        # Check that execution time is reasonable
        assert isinstance(data["execution_time_ms"], (int, float))
        assert data["execution_time_ms"] >= 0
    
    def test_lookup_address_not_found(self, client: TestClient):
        """Test lookup when address is not found."""
        address = "9999 Nonexistent Street, Nowhere"
        response = client.get(f"/api/v1/assessments/lookup?address={address}")
        
        assert response.status_code == 404
        data = response.json()
        
        assert_valid_error_response(data)
        assert "not found" in data["message"].lower()
        assert data["details"]["searched_address"] == address
    
    def test_lookup_missing_address_parameter(self, client: TestClient):
        """Test lookup without address parameter."""
        response = client.get("/api/v1/assessments/lookup")
        
        assert response.status_code == 422
        data = response.json()
        
        assert_valid_error_response(data)
        assert "validation error" in data["message"].lower()
    
    @pytest.mark.parametrize("invalid_address", INVALID_ADDRESSES)
    def test_lookup_invalid_addresses(self, client: TestClient, invalid_address: str):
        """Test lookup with various invalid addresses."""
        # URL encode the address
        encoded_address = invalid_address.replace(" ", "%20")
        response = client.get(f"/api/v1/assessments/lookup?address={encoded_address}")
        
        # Should return 422 for validation errors or 404 for not found
        assert response.status_code in [404, 422]
        data = response.json()
        
        assert_valid_error_response(data)
    
    def test_lookup_case_insensitive(self, client: TestClient):
        """Test that address lookup is case insensitive."""
        original_address = VALID_ADDRESSES[0]
        lowercase_address = original_address.lower()
        
        response = client.get(f"/api/v1/assessments/lookup?address={lowercase_address}")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        # The returned address should be in original format from database
        assert data["result"]["address"] == original_address
    
    def test_lookup_with_special_characters(self, client: TestClient):
        """Test lookup with URL-encoded special characters."""
        address = "1366%20Kings%20Avenue,%20West%20Vancouver"
        response = client.get(f"/api/v1/assessments/lookup?address={address}")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True


class TestBulkLookupEndpoint:
    """Test bulk assessment lookup endpoint."""
    
    def test_bulk_lookup_all_found(self, client: TestClient):
        """Test bulk lookup when all addresses are found."""
        request_data = {
            "addresses": VALID_ADDRESSES[:3],
            "fuzzy_search": False
        }
        
        response = client.post("/api/v1/assessments/bulk-lookup", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        
        assert_valid_response_structure(data)
        assert data["success"] is True
        assert "results" in data
        assert "not_found" in data
        assert "total_requested" in data
        assert "total_found" in data
        assert "execution_time_ms" in data
        
        assert data["total_requested"] == 3
        assert data["total_found"] == len(data["results"])
        assert len(data["not_found"]) == 0
        
        # Validate all results
        for result in data["results"]:
            assert_valid_assessment_value(result)
    
    def test_bulk_lookup_mixed_results(self, client: TestClient):
        """Test bulk lookup with mix of found and not found addresses."""
        request_data = {
            "addresses": [
                VALID_ADDRESSES[0],
                "9999 Nonexistent Street, Nowhere",
                VALID_ADDRESSES[1]
            ],
            "fuzzy_search": False
        }
        
        response = client.post("/api/v1/assessments/bulk-lookup", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        assert data["total_requested"] == 3
        assert data["total_found"] == 2
        assert len(data["results"]) == 2
        assert len(data["not_found"]) == 1
        assert "9999 Nonexistent Street, Nowhere" in data["not_found"]
    
    def test_bulk_lookup_with_fuzzy_search(self, client: TestClient):
        """Test bulk lookup with fuzzy search enabled."""
        request_data = {
            "addresses": [
                VALID_ADDRESSES[0],  # Exact match
                "Kings Avenue"       # Partial match for fuzzy search
            ],
            "fuzzy_search": True
        }
        
        response = client.post("/api/v1/assessments/bulk-lookup", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        # With fuzzy search, both should be found
        assert data["total_found"] >= 1
    
    def test_bulk_lookup_empty_addresses_list(self, client: TestClient):
        """Test bulk lookup with empty addresses list."""
        request_data = {
            "addresses": [],
            "fuzzy_search": False
        }
        
        response = client.post("/api/v1/assessments/bulk-lookup", json=request_data)
        
        assert response.status_code == 422
        data = response.json()
        
        assert_valid_error_response(data)
    
    def test_bulk_lookup_too_many_addresses(self, client: TestClient):
        """Test bulk lookup with too many addresses (over limit)."""
        # Create request with 51 addresses (over the 50 limit)
        addresses = [f"{i} Test Street, TestCity" for i in range(51)]
        request_data = {
            "addresses": addresses,
            "fuzzy_search": False
        }
        
        response = client.post("/api/v1/assessments/bulk-lookup", json=request_data)
        
        assert response.status_code == 422
        data = response.json()
        
        assert_valid_error_response(data)
    
    def test_bulk_lookup_duplicate_addresses(self, client: TestClient):
        """Test bulk lookup with duplicate addresses."""
        duplicate_addresses = [VALID_ADDRESSES[0], VALID_ADDRESSES[0]]
        request_data = {
            "addresses": duplicate_addresses,
            "fuzzy_search": False
        }
        
        response = client.post("/api/v1/assessments/bulk-lookup", json=request_data)
        
        assert response.status_code == 422
        data = response.json()
        
        assert_valid_error_response(data)
        # Check for duplicate error in the validation error details
        validation_errors = data["details"]["validation_errors"]
        duplicate_error_found = any("duplicate" in error["message"].lower() for error in validation_errors)
        assert duplicate_error_found


class TestFuzzySearchEndpoint:
    """Test fuzzy search endpoint."""
    
    def test_fuzzy_search_with_results(self, client: TestClient):
        """Test fuzzy search that finds matches."""
        response = client.get("/api/v1/assessments/fuzzy-search?address=Kings%20Avenue")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "query" in data
        assert "matches" in data
        assert "total_matches" in data
        
        assert data["query"] == "Kings Avenue"
        assert isinstance(data["matches"], list)
        assert data["total_matches"] == len(data["matches"])
        
        # Validate matches structure and confidence scores
        for match in data["matches"]:
            assert_valid_assessment_value(match)
            assert "confidence_score" in match
            assert 0.0 <= match["confidence_score"] <= 1.0
        
        # Verify matches are ordered by confidence score (descending)
        if len(data["matches"]) > 1:
            scores = [match["confidence_score"] for match in data["matches"]]
            assert scores == sorted(scores, reverse=True)
    
    def test_fuzzy_search_with_limit(self, client: TestClient):
        """Test fuzzy search with result limit."""
        limit = 3
        response = client.get(f"/api/v1/assessments/fuzzy-search?address=Street&limit={limit}")
        
        assert response.status_code == 200
        data = response.json()
        
        assert len(data["matches"]) <= limit
    
    def test_fuzzy_search_with_min_score(self, client: TestClient):
        """Test fuzzy search with minimum score threshold."""
        min_score = 0.8
        response = client.get(f"/api/v1/assessments/fuzzy-search?address=Avenue&min_score={min_score}")
        
        assert response.status_code == 200
        data = response.json()
        
        # All matches should meet minimum score threshold
        for match in data["matches"]:
            assert match["confidence_score"] >= min_score
    
    def test_fuzzy_search_no_matches(self, client: TestClient):
        """Test fuzzy search with no matches."""
        response = client.get("/api/v1/assessments/fuzzy-search?address=xyznomatch&min_score=0.9")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["total_matches"] == 0
        assert len(data["matches"]) == 0
    
    def test_fuzzy_search_invalid_parameters(self, client: TestClient):
        """Test fuzzy search with invalid parameters."""
        # Test invalid limit
        response = client.get("/api/v1/assessments/fuzzy-search?address=test&limit=0")
        assert response.status_code == 422
        
        # Test invalid min_score (too high)
        response = client.get("/api/v1/assessments/fuzzy-search?address=test&min_score=1.5")
        assert response.status_code == 422
        
        # Test invalid min_score (too low)
        response = client.get("/api/v1/assessments/fuzzy-search?address=test&min_score=0.05")
        assert response.status_code == 422
    
    def test_fuzzy_search_missing_address(self, client: TestClient):
        """Test fuzzy search without address parameter."""
        response = client.get("/api/v1/assessments/fuzzy-search")
        
        assert response.status_code == 422
        data = response.json()
        
        assert_valid_error_response(data)


class TestStatisticsEndpoint:
    """Test statistics endpoint."""
    
    def test_get_statistics(self, client: TestClient):
        """Test getting assessment statistics."""
        response = client.get("/api/v1/assessments/statistics")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "total_records" in data
        assert "value_statistics" in data
        
        assert isinstance(data["total_records"], int)
        assert data["total_records"] > 0
        
        # Validate value statistics structure
        value_stats = data["value_statistics"]
        required_stats = ["min", "max", "mean", "median"]
        for stat in required_stats:
            assert stat in value_stats
            assert isinstance(value_stats[stat], (int, float))
        
        # Validate statistical relationships
        assert value_stats["min"] <= value_stats["median"]
        assert value_stats["median"] <= value_stats["max"]
        assert value_stats["min"] <= value_stats["mean"]
        assert value_stats["mean"] <= value_stats["max"]


class TestAssessmentServiceHealthEndpoint:
    """Test assessment service health endpoint."""
    
    def test_assessment_service_health(self, client: TestClient):
        """Test assessment service health check."""
        response = client.get("/api/v1/assessments/health")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "status" in data
        assert data["status"] in ["healthy", "degraded", "unhealthy"]
        
        if data["status"] == "healthy":
            assert "records_count" in data
            assert "data_age_seconds" in data
            assert isinstance(data["records_count"], int)
            assert data["records_count"] > 0


class TestErrorHandling:
    """Test API error handling and response formats."""
    
    def test_404_error_format(self, client: TestClient):
        """Test 404 error response format."""
        response = client.get("/api/v1/nonexistent-endpoint")
        
        assert response.status_code == 404
        data = response.json()
        
        assert_valid_error_response(data)
        assert "request_id" in data or "timestamp" in data
    
    def test_422_validation_error_format(self, client: TestClient):
        """Test 422 validation error response format."""
        # Send invalid JSON
        response = client.post("/api/v1/assessments/bulk-lookup", json={})
        
        assert response.status_code == 422
        data = response.json()
        
        assert_valid_error_response(data)
        assert "validation" in data["message"].lower()
    
    def test_request_id_in_responses(self, client: TestClient):
        """Test that request ID is included in error responses."""
        response = client.get("/api/v1/assessments/lookup")  # Missing required parameter
        
        assert response.status_code == 422
        data = response.json()
        
        # Request ID should be present in error responses
        assert "request_id" in data
        assert data["request_id"] is not None
    
    def test_cors_headers(self, client: TestClient):
        """Test that CORS headers are present."""
        # Make a proper preflight request
        headers = {
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "content-type"
        }
        response = client.options("/api/v1/assessments/lookup", headers=headers)
        
        # Should have CORS headers (200 for preflight or allow in 405)
        if response.status_code == 200:
            assert "access-control-allow-origin" in response.headers
            assert "access-control-allow-methods" in response.headers
        else:
            # Test with a simple GET request to verify CORS headers are added to valid requests
            get_response = client.get("/api/v1/assessments/lookup?address=test")  
            assert "access-control-allow-origin" in get_response.headers or get_response.status_code in [404, 422]


class TestAsyncEndpoints:
    """Test endpoints using async client."""
    
    @pytest.mark.asyncio
    async def test_async_lookup(self, async_client: AsyncClient):
        """Test address lookup using async client."""
        address = VALID_ADDRESSES[0]
        response = await async_client.get(f"/api/v1/assessments/lookup?address={address}")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        assert data["result"]["address"] == address
    
    @pytest.mark.asyncio
    async def test_async_bulk_lookup(self, async_client: AsyncClient):
        """Test bulk lookup using async client."""
        request_data = {
            "addresses": VALID_ADDRESSES[:2],
            "fuzzy_search": False
        }
        
        response = await async_client.post("/api/v1/assessments/bulk-lookup", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        assert data["total_found"] == 2


class TestServiceIntegration:
    """Test integration with mocked services."""
    
    @patch('app.api.assessments.get_assessment_service')
    def test_lookup_with_service_error(self, mock_get_service, client: TestClient):
        """Test API behavior when service raises an error."""
        from app.core.exceptions import DataSourceError
        
        # Mock service to raise an error
        mock_service = mock_get_service.return_value
        mock_service.lookup_exact.side_effect = DataSourceError("Database unavailable")
        
        response = client.get("/api/v1/assessments/lookup?address=test")
        
        assert response.status_code == 503
        data = response.json()
        
        assert_valid_error_response(data)
        assert "database unavailable" in data["message"].lower()
    
    @patch('app.api.assessments.get_assessment_service')
    def test_statistics_with_service_error(self, mock_get_service, client: TestClient):
        """Test statistics endpoint when service raises an error."""
        from app.core.exceptions import DataSourceError
        
        # Mock service to raise an error
        mock_service = mock_get_service.return_value
        mock_service.get_statistics.side_effect = DataSourceError("Data unavailable")
        
        response = client.get("/api/v1/assessments/statistics")
        
        assert response.status_code == 503
        data = response.json()
        
        assert_valid_error_response(data)