"""
API routes for BC Assessment API.

This module defines all API endpoints with proper request/response handling,
validation, and documentation.
"""

import time
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse

from ..core.exceptions import AddressNotFoundError, ValidationError, DataSourceError
from ..models.schemas import (
    AssessmentLookupRequest,
    AssessmentLookupResponse,
    BulkAssessmentLookupRequest,
    BulkAssessmentLookupResponse,
    FuzzySearchResult,
    AssessmentStatistics,
    ErrorResponse
)
from ..services.assessment import get_assessment_service, AssessmentService


# Create router
router = APIRouter()


# Dependency to get assessment service
def get_service() -> AssessmentService:
    """Dependency to get assessment service instance."""
    return get_assessment_service()


@router.get(
    "/assessments/lookup",
    response_model=AssessmentLookupResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Address not found"},
        422: {"model": ErrorResponse, "description": "Validation error"},
        503: {"model": ErrorResponse, "description": "Service unavailable"}
    },
    tags=["assessments"],
    summary="Lookup assessment value by address",
    description="""
    Lookup the BC Assessment value for a specific address.
    
    This endpoint performs an exact match search against the assessment database.
    For partial or fuzzy matching, use the fuzzy-search endpoint.
    
    **Example Usage:**
    ```
    GET /api/v1/assessments/lookup?address=1366%20Kings%20Avenue,%20West%20Vancouver
    ```
    """
)
async def lookup_assessment(
    address: str = Query(
        ...,
        description="Full address to search for",
        example="1366 Kings Avenue, West Vancouver",
        min_length=1,
        max_length=200
    ),
    service: AssessmentService = Depends(get_service)
) -> AssessmentLookupResponse:
    """Lookup assessment value for a single address."""
    
    start_time = time.time()
    
    try:
        # Perform lookup
        result = await service.lookup_exact(address)
        
        execution_time = (time.time() - start_time) * 1000
        
        if result:
            return AssessmentLookupResponse(
                success=True,
                result=result,
                message="Address found successfully",
                search_query=address,
                execution_time_ms=execution_time
            )
        else:
            raise AddressNotFoundError(address)
    
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except AddressNotFoundError:
        # Let the custom exception handler deal with this
        raise
    except DataSourceError:
        # Let the custom exception handler deal with this
        raise


@router.post(
    "/assessments/bulk-lookup",
    response_model=BulkAssessmentLookupResponse,
    responses={
        422: {"model": ErrorResponse, "description": "Validation error"},
        503: {"model": ErrorResponse, "description": "Service unavailable"}
    },
    tags=["assessments"],
    summary="Bulk lookup assessment values",
    description="""
    Lookup BC Assessment values for multiple addresses in a single request.
    
    This endpoint accepts up to 50 addresses and returns results for all found
    addresses along with a list of addresses that were not found.
    
    **Features:**
    - Processes up to 50 addresses per request
    - Optional fuzzy matching for not-found addresses
    - Returns both found and not-found addresses separately
    - Includes execution time metrics
    """
)
async def bulk_lookup_assessments(
    request: BulkAssessmentLookupRequest,
    service: AssessmentService = Depends(get_service)
) -> BulkAssessmentLookupResponse:
    """Bulk lookup assessment values for multiple addresses."""
    
    start_time = time.time()
    
    try:
        found_results, not_found = await service.lookup_bulk(
            request.addresses,
            request.fuzzy_search
        )
        
        execution_time = (time.time() - start_time) * 1000
        
        return BulkAssessmentLookupResponse(
            success=True,
            results=found_results,
            not_found=not_found,
            total_requested=len(request.addresses),
            total_found=len(found_results),
            execution_time_ms=execution_time
        )
    
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except DataSourceError as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get(
    "/assessments/fuzzy-search",
    response_model=FuzzySearchResult,
    responses={
        422: {"model": ErrorResponse, "description": "Validation error"},
        503: {"model": ErrorResponse, "description": "Service unavailable"}
    },
    tags=["assessments"],
    summary="Fuzzy search for assessment values",
    description="""
    Perform fuzzy/partial matching search for assessment values.
    
    This endpoint is useful when you have incomplete or slightly incorrect
    address information. It returns multiple potential matches ordered by
    confidence score.
    
    **Parameters:**
    - **address**: Partial or full address to search for
    - **limit**: Maximum number of results (default: 10, max: 50)
    - **min_score**: Minimum similarity score (default: 0.6, range: 0.1-1.0)
    
    **Example Usage:**
    ```
    GET /api/v1/assessments/fuzzy-search?address=Kings%20Avenue&limit=5&min_score=0.7
    ```
    """
)
async def fuzzy_search_assessments(
    address: str = Query(
        ...,
        description="Address or partial address to search for",
        example="Kings Avenue",
        min_length=3,
        max_length=200
    ),
    limit: int = Query(
        10,
        description="Maximum number of results to return",
        ge=1,
        le=50
    ),
    min_score: float = Query(
        0.6,
        description="Minimum similarity score (0.1 to 1.0)",
        ge=0.1,
        le=1.0
    ),
    service: AssessmentService = Depends(get_service)
) -> FuzzySearchResult:
    """Perform fuzzy search for assessment values."""
    
    try:
        matches = await service.lookup_fuzzy(
            address=address,
            limit=limit,
            min_score=min_score
        )
        
        return FuzzySearchResult(
            query=address,
            matches=matches,
            total_matches=len(matches)
        )
    
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except DataSourceError as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get(
    "/assessments/statistics",
    response_model=AssessmentStatistics,
    responses={
        503: {"model": ErrorResponse, "description": "Service unavailable"}
    },
    tags=["assessments"],
    summary="Get assessment dataset statistics",
    description="""
    Get statistical information about the assessment dataset.
    
    This endpoint provides insights into the dataset including:
    - Total number of records
    - Value statistics (min, max, mean, median)
    - Data freshness information
    - Available municipalities (if applicable)
    """
)
async def get_assessment_statistics(
    service: AssessmentService = Depends(get_service)
) -> AssessmentStatistics:
    """Get statistics about the assessment dataset."""
    
    try:
        stats = await service.get_statistics()
        
        return AssessmentStatistics(
            total_records=stats["total_records"],
            value_statistics=stats["value_statistics"],
            data_freshness=stats.get("data_loaded_at")
        )
    
    except DataSourceError as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get(
    "/assessments/health",
    tags=["assessments", "health"],
    summary="Assessment service health check",
    description="""
    Check the health status of the assessment service.
    
    This endpoint provides detailed information about:
    - Service status (healthy/degraded/unhealthy)
    - Data availability and freshness
    - Cache status
    - Performance metrics
    """
)
async def assessment_service_health(
    service: AssessmentService = Depends(get_service)
) -> dict:
    """Get assessment service health information."""
    
    return service.health_check()


# Export router
__all__ = ["router"]