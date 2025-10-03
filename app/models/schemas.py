"""
Pydantic models for BC Assessment API.

This module defines all request/response models and data schemas used
throughout the API with comprehensive validation.
"""

from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, validator, root_validator
from pydantic import PositiveFloat, PositiveInt, constr


# Base Models
class BaseAPIModel(BaseModel):
    """Base model for all API models with common configuration."""
    
    class Config:
        # Enable JSON encoding for complex types
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            Decimal: lambda v: float(v),
            UUID: lambda v: str(v)
        }
        # Allow population by field name or alias
        allow_population_by_field_name = True
        # Validate assignment
        validate_assignment = True
        # Use enum values instead of names
        use_enum_values = True


class TimestampMixin(BaseModel):
    """Mixin for models that need timestamp fields."""
    
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp when the record was created"
    )
    updated_at: Optional[datetime] = Field(
        default=None,
        description="Timestamp when the record was last updated"
    )


# Request Models
class AssessmentLookupRequest(BaseAPIModel):
    """Request model for assessment value lookup."""
    
    address: str = Field(
        ...,
        description="Full address to search for assessment value",
        example="1366 Kings Avenue, West Vancouver"
    )
    
    fuzzy_search: bool = Field(
        default=False,
        description="Enable fuzzy/partial matching for address search"
    )
    
    limit: PositiveInt = Field(
        default=10,
        le=100,
        description="Maximum number of results to return for fuzzy search"
    )
    
    @validator("address")
    def validate_address(cls, v):
        """Validate address format and content."""
        if not v or v.isspace():
            raise ValueError("Address cannot be empty or whitespace only")
        
        # Basic validation - should contain at least some letters and numbers
        has_letter = any(c.isalpha() for c in v)
        has_number = any(c.isdigit() for c in v)
        
        if not (has_letter and has_number):
            raise ValueError("Address should contain both letters and numbers")
        
        return v


class BulkAssessmentLookupRequest(BaseAPIModel):
    """Request model for bulk assessment value lookup."""
    
    addresses: List[str] = Field(
        ...,
        min_items=1,
        max_items=50,
        description="List of addresses to lookup"
    )
    
    fuzzy_search: bool = Field(
        default=False,
        description="Enable fuzzy/partial matching for all addresses"
    )
    
    @validator("addresses")
    def validate_addresses(cls, v):
        """Validate all addresses in the list."""
        if len(set(v)) != len(v):
            raise ValueError("Duplicate addresses are not allowed")
        return v


# Response Models
class AssessmentValue(BaseAPIModel):
    """Model representing an assessment value record."""
    
    address: str = Field(
        ...,
        description="Full address as stored in the system"
    )
    
    assessment_value: PositiveFloat = Field(
        ...,
        description="Property assessment value in CAD"
    )
    
    assessment_year: Optional[int] = Field(
        default=2023,
        ge=2000,
        le=2030,
        description="Year of the assessment"
    )
    
    property_type: Optional[str] = Field(
        default="Residential",
        description="Type of property (Residential, Commercial, etc.)"
    )
    
    municipality: Optional[str] = Field(
        default=None,
        description="Municipality or city"
    )
    
    postal_code: Optional[str] = Field(
        default=None,
        description="Postal code"
    )
    
    confidence_score: Optional[float] = Field(
        default=1.0,
        ge=0.0,
        le=1.0,
        description="Confidence score for fuzzy matches (1.0 = exact match)"
    )


class AssessmentLookupResponse(BaseAPIModel):
    """Response model for single assessment lookup."""
    
    success: bool = Field(
        ...,
        description="Whether the lookup was successful"
    )
    
    result: Optional[AssessmentValue] = Field(
        default=None,
        description="Assessment value result if found"
    )
    
    message: str = Field(
        ...,
        description="Response message"
    )
    
    search_query: str = Field(
        ...,
        description="Original search query"
    )
    
    execution_time_ms: Optional[float] = Field(
        default=None,
        description="Query execution time in milliseconds"
    )


class BulkAssessmentLookupResponse(BaseAPIModel):
    """Response model for bulk assessment lookup."""
    
    success: bool = Field(
        ...,
        description="Whether the bulk lookup was successful"
    )
    
    results: List[AssessmentValue] = Field(
        default_factory=list,
        description="List of found assessment values"
    )
    
    not_found: List[str] = Field(
        default_factory=list,
        description="List of addresses that were not found"
    )
    
    total_requested: int = Field(
        ...,
        description="Total number of addresses requested"
    )
    
    total_found: int = Field(
        ...,
        description="Total number of addresses found"
    )
    
    execution_time_ms: Optional[float] = Field(
        default=None,
        description="Total execution time in milliseconds"
    )


class FuzzySearchResult(BaseAPIModel):
    """Model for fuzzy search results with multiple matches."""
    
    query: str = Field(
        ...,
        description="Original search query"
    )
    
    matches: List[AssessmentValue] = Field(
        ...,
        description="List of potential matches ordered by confidence"
    )
    
    total_matches: int = Field(
        ...,
        description="Total number of matches found"
    )


# Error Response Models
class ErrorDetail(BaseAPIModel):
    """Model for error details."""
    
    field: Optional[str] = Field(
        default=None,
        description="Field name that caused the error"
    )
    
    message: str = Field(
        ...,
        description="Error message"
    )
    
    code: Optional[str] = Field(
        default=None,
        description="Error code for programmatic handling"
    )


class ErrorResponse(BaseAPIModel):
    """Standardized error response model."""
    
    success: bool = Field(
        default=False,
        description="Always false for error responses"
    )
    
    message: str = Field(
        ...,
        description="Human-readable error message"
    )
    
    error_type: str = Field(
        ...,
        description="Type of error that occurred"
    )
    
    details: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional error details"
    )
    
    errors: List[ErrorDetail] = Field(
        default_factory=list,
        description="List of specific validation errors"
    )
    
    request_id: Optional[str] = Field(
        default=None,
        description="Request ID for tracking"
    )
    
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp when the error occurred"
    )


# Health Check Models
class HealthCheckResponse(BaseAPIModel):
    """Health check response model."""
    
    status: str = Field(
        ...,
        description="Overall health status (healthy, degraded, unhealthy)"
    )
    
    version: str = Field(
        ...,
        description="API version"
    )
    
    environment: str = Field(
        ...,
        description="Environment (development, production, etc.)"
    )
    
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp of the health check"
    )
    
    uptime_seconds: Optional[float] = Field(
        default=None,
        description="Application uptime in seconds"
    )
    
    data_source: Dict[str, Any] = Field(
        default_factory=dict,
        description="Data source health information"
    )
    
    dependencies: Dict[str, str] = Field(
        default_factory=dict,
        description="Status of external dependencies"
    )


# Statistics Models
class AssessmentStatistics(BaseAPIModel):
    """Assessment data statistics model."""
    
    total_records: int = Field(
        ...,
        description="Total number of assessment records"
    )
    
    municipalities: List[str] = Field(
        default_factory=list,
        description="List of municipalities in the dataset"
    )
    
    value_statistics: Dict[str, float] = Field(
        default_factory=dict,
        description="Statistical information about assessment values"
    )
    
    data_freshness: Optional[datetime] = Field(
        default=None,
        description="When the data was last updated"
    )


# API Information Models
class APIInfo(BaseAPIModel):
    """API information model."""
    
    title: str = Field(..., description="API title")
    description: str = Field(..., description="API description")
    version: str = Field(..., description="API version")
    environment: str = Field(..., description="Environment")
    
    endpoints: Dict[str, str] = Field(
        default_factory=dict,
        description="Available API endpoints"
    )
    
    documentation_url: Optional[str] = Field(
        default=None,
        description="URL to API documentation"
    )
    
    contact: Optional[Dict[str, str]] = Field(
        default=None,
        description="Contact information"
    )


# Export all models
__all__ = [
    # Base models
    "BaseAPIModel",
    "TimestampMixin",
    
    # Request models
    "AssessmentLookupRequest",
    "BulkAssessmentLookupRequest",
    
    # Response models
    "AssessmentValue",
    "AssessmentLookupResponse",
    "BulkAssessmentLookupResponse",
    "FuzzySearchResult",
    
    # Error models
    "ErrorDetail",
    "ErrorResponse",
    
    # Utility models
    "HealthCheckResponse",
    "AssessmentStatistics",
    "APIInfo"
]