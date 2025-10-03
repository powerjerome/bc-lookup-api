"""
Main FastAPI application for BC Assessment API.

This module creates and configures the FastAPI application with all
middlewares, error handlers, and route registrations.
"""

import time
import uuid
from contextlib import asynccontextmanager
from typing import Any, Dict

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from .core.config import settings
from .core.exceptions import (
    BCAssessmentAPIException,
    exception_to_http_exception,
    handle_unexpected_error
)
from .core.logging import get_logger, log_request_start, log_request_end, log_request_error
from .api import router as api_router


# Application startup and shutdown handlers
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    logger = get_logger("app")
    
    # Startup
    logger.info("Starting BC Assessment API", version=settings.api.version)
    
    # Initialize services here if needed
    # await initialize_services()
    
    yield
    
    # Shutdown
    logger.info("Shutting down BC Assessment API")
    
    # Cleanup resources here if needed
    # await cleanup_services()


# Create FastAPI application
app = FastAPI(
    title=settings.api.title,
    description=settings.api.description,
    version=settings.api.version,
    debug=settings.api.debug,
    lifespan=lifespan,
    openapi_tags=[
        {
            "name": "assessments",
            "description": "Assessment value lookup operations"
        },
        {
            "name": "health",
            "description": "Health check and monitoring endpoints"
        },
        {
            "name": "info",
            "description": "API information and metadata"
        }
    ]
)


# Middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.api.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)


# Request ID and logging middleware
@app.middleware("http")
async def add_request_id_and_logging(request: Request, call_next):
    """Add request ID and request/response logging."""
    
    # Generate unique request ID
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    
    start_time = time.time()
    
    # Log request start
    log_request_start(
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        query_params=dict(request.query_params),
        user_agent=request.headers.get("user-agent"),
        client_ip=request.client.host if request.client else None
    )
    
    try:
        # Process request
        response = await call_next(request)
        
        # Calculate duration
        duration_ms = (time.time() - start_time) * 1000
        
        # Add request ID to response headers
        response.headers["X-Request-ID"] = request_id
        
        # Log successful request
        log_request_end(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=duration_ms
        )
        
        return response
        
    except Exception as e:
        # Calculate duration
        duration_ms = (time.time() - start_time) * 1000
        
        # Log error
        log_request_error(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            error=e,
            duration_ms=duration_ms
        )
        
        raise


# Exception handlers
@app.exception_handler(BCAssessmentAPIException)
async def bc_assessment_exception_handler(request: Request, exc: BCAssessmentAPIException):
    """Handle BC Assessment API exceptions."""
    
    request_id = getattr(request.state, 'request_id', None)
    
    error_response = {
        "success": False,
        "message": exc.message,
        "error_type": exc.__class__.__name__,
        "details": exc.details,
        "request_id": request_id,
        "timestamp": time.time()
    }
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle Pydantic validation errors."""
    
    request_id = getattr(request.state, 'request_id', None)
    
    # Format validation errors
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(x) for x in error["loc"]) if error["loc"] else None,
            "message": error["msg"],
            "type": error["type"]
        })
    
    error_response = {
        "success": False,
        "message": "Validation error",
        "error_type": "ValidationError",
        "details": {
            "validation_errors": errors
        },
        "request_id": request_id,
        "timestamp": time.time()
    }
    
    return JSONResponse(
        status_code=422,
        content=error_response
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handle HTTP exceptions."""
    
    request_id = getattr(request.state, 'request_id', None)
    
    error_response = {
        "success": False,
        "message": exc.detail,
        "error_type": "HTTPException",
        "details": {
            "status_code": exc.status_code
        },
        "request_id": request_id,
        "timestamp": time.time()
    }
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions."""
    
    request_id = getattr(request.state, 'request_id', None)
    logger = get_logger("exception_handler")
    
    # Log the unexpected error
    logger.error(
        "Unexpected error occurred",
        error=str(exc),
        error_type=exc.__class__.__name__,
        request_id=request_id,
        path=request.url.path,
        method=request.method
    )
    
    # Convert to BC Assessment API exception
    wrapped_exception = handle_unexpected_error(exc)
    
    error_response = {
        "success": False,
        "message": wrapped_exception.message,
        "error_type": wrapped_exception.__class__.__name__,
        "details": wrapped_exception.details,
        "request_id": request_id,
        "timestamp": time.time()
    }
    
    return JSONResponse(
        status_code=wrapped_exception.status_code,
        content=error_response
    )


# Health check endpoint (separate from main API routes)
@app.get("/health", tags=["health"])
async def health_check():
    """Basic health check endpoint."""
    from .services.assessment import get_assessment_service
    
    try:
        # Check assessment service health
        service_health = get_assessment_service().health_check()
        
        overall_status = "healthy" if service_health["status"] == "healthy" else "degraded"
        
        return {
            "status": overall_status,
            "version": settings.api.version,
            "environment": settings.environment,
            "timestamp": time.time(),
            "services": {
                "assessment_service": service_health
            }
        }
        
    except Exception as e:
        logger = get_logger("health_check")
        logger.error("Health check failed", error=str(e))
        
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "version": settings.api.version,
                "environment": settings.environment,
                "timestamp": time.time(),
                "error": str(e)
            }
        )


# Include API routes
app.include_router(api_router, prefix="/api/v1")


# Root endpoint
@app.get("/", tags=["info"])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to BC Assessment Value Lookup API",
        "version": settings.api.version,
        "environment": settings.environment,
        "documentation": "/docs",
        "health_check": "/health",
        "api_endpoints": {
            "assessment_lookup": "/api/v1/assessments/lookup",
            "bulk_lookup": "/api/v1/assessments/bulk-lookup", 
            "fuzzy_search": "/api/v1/assessments/fuzzy-search",
            "statistics": "/api/v1/assessments/statistics"
        }
    }


# Export the app
__all__ = ["app"]