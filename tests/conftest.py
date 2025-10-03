"""
Test configuration and global fixtures for BC Assessment API tests.

This module provides shared test configuration, fixtures, and utilities
used across all test modules.
"""

import asyncio
import os
import sys
import tempfile
from pathlib import Path
from typing import AsyncGenerator, Generator
from unittest.mock import Mock

import pandas as pd
import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.main import app
from app.core.config import settings
from app.services.assessment import AssessmentService


# Configure test environment
os.environ["ENVIRONMENT"] = "testing"
os.environ["LOG_LEVEL"] = "DEBUG"
os.environ["CACHE_ENABLED"] = "false"


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def test_csv_data() -> pd.DataFrame:
    """Create test assessment data."""
    return pd.DataFrame({
        'address': [
            '1366 Kings Avenue, West Vancouver',
            '1234 Example Street, Vancouver', 
            '5678 Demo Road, Burnaby',
            '789 Maple Street, Richmond',
            '321 Oak Avenue, Surrey',
            '654 Pine Street, Coquitlam',
            '987 Cedar Road, North Vancouver',
            '456 Elm Street, New Westminster',
            '123 Birch Avenue, Langley',
            '890 Fir Street, Delta'
        ],
        'assessment_value': [
            2000000, 1500000, 1200000, 1800000, 950000,
            1100000, 2200000, 800000, 750000, 1050000
        ]
    })


@pytest.fixture
def test_csv_file(test_csv_data: pd.DataFrame) -> Generator[Path, None, None]:
    """Create a temporary CSV file with test data."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        test_csv_data.to_csv(f.name, index=False)
        csv_path = Path(f.name)
    
    yield csv_path
    
    # Cleanup
    if csv_path.exists():
        csv_path.unlink()


@pytest.fixture
def mock_csv_file(test_csv_file: Path) -> Path:
    """Alias for test_csv_file fixture - for compatibility with performance tests."""
    return test_csv_file


@pytest.fixture
def mock_settings(test_csv_file: Path, monkeypatch):
    """Mock settings for testing."""
    # Patch the CSV file path to use our test file
    monkeypatch.setattr(settings.data, "csv_file_path", str(test_csv_file))
    monkeypatch.setattr(settings.data, "cache_enabled", False)
    monkeypatch.setattr(settings.data, "cache_ttl_seconds", 0)
    
    return settings


@pytest.fixture
def assessment_service(mock_settings) -> AssessmentService:
    """Create an assessment service instance with test data."""
    service = AssessmentService()
    return service


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """Create a test client for the FastAPI application."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture  
def test_client() -> Generator[TestClient, None, None]:
    """Alias for client fixture - for compatibility with performance tests."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Create an async test client for the FastAPI application."""
    from httpx import ASGITransport
    async with AsyncClient(
        transport=ASGITransport(app=app), 
        base_url="http://test"
    ) as ac:
        yield ac


@pytest.fixture
def mock_assessment_service() -> Mock:
    """Create a mock assessment service for testing."""
    mock_service = Mock(spec=AssessmentService)
    
    # Configure default return values
    mock_service.lookup_exact.return_value = None
    mock_service.lookup_fuzzy.return_value = []
    mock_service.lookup_bulk.return_value = ([], [])
    mock_service.get_statistics.return_value = {
        "total_records": 10,
        "value_statistics": {
            "min": 750000,
            "max": 2200000,
            "mean": 1345000,
            "median": 1125000
        },
        "data_loaded_at": 1698825600
    }
    mock_service.health_check.return_value = {
        "status": "healthy",
        "records_count": 10,
        "data_age_seconds": 3600,
        "cache_size": 0
    }
    
    return mock_service


# Test data constants
VALID_ADDRESSES = [
    "1366 Kings Avenue, West Vancouver",
    "1234 Example Street, Vancouver",
    "5678 Demo Road, Burnaby"
]

INVALID_ADDRESSES = [
    "",
    "   ",
    "123",
    "Invalid Address",
    "9999 Nonexistent Street, Nowhere"
]

ASSESSMENT_VALUES = [
    2000000, 1500000, 1200000, 1800000, 950000,
    1100000, 2200000, 800000, 750000, 1050000
]


class TestDataFactory:
    """Factory class for creating test data objects."""
    
    @staticmethod
    def create_assessment_value(
        address: str = "123 Test Street, TestCity",
        value: float = 1000000.0,
        confidence: float = 1.0
    ):
        """Create an AssessmentValue object for testing."""
        from app.models.schemas import AssessmentValue
        
        return AssessmentValue(
            address=address,
            assessment_value=value,
            confidence_score=confidence
        )
    
    @staticmethod
    def create_assessment_record(
        STREET_NAME: str = "TEST STREET",
        PROPERTY_POSTAL_CODE: str = "V6A 1A1",
        **kwargs
    ):
        """Create a test assessment record (dict format for CSV data)."""
        return {
            "address": f"123 {STREET_NAME}, TestCity",
            "assessment_value": kwargs.get("assessment_value", 1500000.0),
            "STREET_NAME": STREET_NAME,
            "PROPERTY_POSTAL_CODE": PROPERTY_POSTAL_CODE,
            "ROLL_NUM": kwargs.get("ROLL_NUM", "0123456789"),
        }
    
    @staticmethod
    def create_lookup_request(
        address: str = "123 Test Street, TestCity",
        fuzzy_search: bool = False,
        limit: int = 10
    ):
        """Create an AssessmentLookupRequest object for testing."""
        from app.models.schemas import AssessmentLookupRequest
        
        return AssessmentLookupRequest(
            address=address,
            fuzzy_search=fuzzy_search,
            limit=limit
        )
    
    @staticmethod
    def create_bulk_lookup_request(
        addresses: list = None,
        fuzzy_search: bool = False
    ):
        """Create a BulkAssessmentLookupRequest object for testing."""
        from app.models.schemas import BulkAssessmentLookupRequest
        
        if addresses is None:
            addresses = ["123 Test Street", "456 Demo Avenue"]
        
        return BulkAssessmentLookupRequest(
            addresses=addresses,
            fuzzy_search=fuzzy_search
        )


@pytest.fixture
def test_factory() -> TestDataFactory:
    """Provide test data factory."""
    return TestDataFactory()


# Utility functions for tests
def assert_valid_response_structure(response_data: dict):
    """Assert that a response has the expected basic structure."""
    assert "success" in response_data
    assert isinstance(response_data["success"], bool)
    
    if not response_data["success"]:
        assert "message" in response_data
        assert "error_type" in response_data


def assert_valid_assessment_value(assessment_value: dict):
    """Assert that an assessment value object has valid structure."""
    required_fields = ["address", "assessment_value"]
    
    for field in required_fields:
        assert field in assessment_value
    
    assert isinstance(assessment_value["assessment_value"], (int, float))
    assert assessment_value["assessment_value"] > 0
    assert isinstance(assessment_value["address"], str)
    assert len(assessment_value["address"]) > 0


def assert_valid_error_response(response_data: dict, expected_status: int = None):
    """Assert that an error response has valid structure."""
    assert response_data["success"] is False
    assert "message" in response_data
    assert "error_type" in response_data
    assert isinstance(response_data["message"], str)
    assert len(response_data["message"]) > 0


class PerformanceTimer:
    """Timer utility for performance testing."""
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
    
    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()
        return False
    
    def start(self):
        """Start the timer."""
        import time
        self.start_time = time.time()
    
    def stop(self):
        """Stop the timer and return elapsed time."""
        import time
        self.end_time = time.time()
        return self.elapsed_time()
    
    def elapsed_time(self):
        """Get elapsed time in seconds."""
        if self.start_time is None:
            return 0
        if self.end_time is None:
            import time
            return time.time() - self.start_time
        return self.end_time - self.start_time
    
    @property
    def elapsed(self):
        """Get elapsed time in seconds (property for convenience)."""
        return self.elapsed_time()
    



def create_large_dataset(size: int = 1000) -> pd.DataFrame:
    """Create a large dataset for performance testing."""
    import random
    
    addresses = []
    values = []
    
    streets = ["Main Street", "Oak Avenue", "Pine Road", "Cedar Lane", "Maple Drive"]
    cities = ["Vancouver", "Burnaby", "Richmond", "Surrey", "Coquitlam"]
    
    for i in range(size):
        number = random.randint(100, 9999)
        street = random.choice(streets)
        city = random.choice(cities)
        address = f"{number} {street}, {city}"
        value = random.randint(500000, 3000000)
        
        addresses.append(address)
        values.append(value)
    
    return pd.DataFrame({
        'address': addresses,
        'assessment_value': values
    })


# Pytest markers
pytestmark = pytest.mark.asyncio