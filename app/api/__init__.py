"""
API router module for BC Assessment API.

This module consolidates all API routes and provides a single router
for the main application to include.
"""

from fastapi import APIRouter

from .assessments import router as assessments_router


# Create main API router
router = APIRouter()

# Include all sub-routers
router.include_router(assessments_router, tags=["assessments"])


# Export the main router
__all__ = ["router"]