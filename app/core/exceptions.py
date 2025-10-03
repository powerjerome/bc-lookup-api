"""
Custom exceptions for BC Assessment API.

This module defines all custom exceptions used throughout the application
with proper HTTP status codes and error messages.
"""

from typing import Any, Dict, Optional, Union
from fastapi import HTTPException, status


class BCAssessmentAPIException(Exception):
    """Base exception for all BC Assessment API errors."""
    
    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class ValidationError(BCAssessmentAPIException):
    """Raised when input validation fails."""
    
    def __init__(
        self,
        message: str = "Validation error",
        field: Optional[str] = None,
        value: Optional[Any] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        details = details or {}
        if field:
            details["field"] = field
        if value is not None:
            details["value"] = str(value)
        
        super().__init__(
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details
        )


class AddressNotFoundError(BCAssessmentAPIException):
    """Raised when an address is not found in the dataset."""
    
    def __init__(
        self,
        address: str,
        message: Optional[str] = None,
        suggestions: Optional[list] = None
    ):
        message = message or f"Address '{address}' not found in assessment dataset"
        details = {
            "searched_address": address,
            "error_type": "address_not_found"
        }
        if suggestions:
            details["suggestions"] = suggestions
            
        super().__init__(
            message=message,
            status_code=status.HTTP_404_NOT_FOUND,
            details=details
        )


class DataSourceError(BCAssessmentAPIException):
    """Raised when there are issues with data sources."""
    
    def __init__(
        self,
        message: str = "Data source error",
        source: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        details = details or {}
        if source:
            details["data_source"] = source
        # Only set error_type if it's not already set by subclass
        if "error_type" not in details:
            details["error_type"] = "data_source_error"
        
        super().__init__(
            message=message,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            details=details
        )


class CSVFileError(DataSourceError):
    """Raised when there are issues with CSV file operations."""
    
    def __init__(
        self,
        filepath: str,
        message: Optional[str] = None,
        original_error: Optional[Exception] = None
    ):
        message = message or f"Error reading CSV file: {filepath}"
        details = {
            "file_path": filepath,
            "error_type": "csv_file_error"
        }
        if original_error:
            details["original_error"] = str(original_error)
            details["error_class"] = original_error.__class__.__name__
        
        super().__init__(message=message, source="csv_file", details=details)


class DatabaseError(DataSourceError):
    """Raised when there are database-related errors."""
    
    def __init__(
        self,
        message: str = "Database error occurred",
        operation: Optional[str] = None,
        original_error: Optional[Exception] = None
    ):
        details = {
            "error_type": "database_error"
        }
        if operation:
            details["operation"] = operation
        if original_error:
            details["original_error"] = str(original_error)
            details["error_class"] = original_error.__class__.__name__
        
        super().__init__(message=message, source="database", details=details)


class ConfigurationError(BCAssessmentAPIException):
    """Raised when there are configuration-related errors."""
    
    def __init__(
        self,
        message: str = "Configuration error",
        config_key: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        details = details or {}
        details["error_type"] = "configuration_error"
        if config_key:
            details["config_key"] = config_key
        
        super().__init__(
            message=message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=details
        )


class RateLimitError(BCAssessmentAPIException):
    """Raised when rate limiting is exceeded."""
    
    def __init__(
        self,
        message: str = "Rate limit exceeded",
        retry_after: Optional[int] = None,
        limit: Optional[int] = None,
        window: Optional[int] = None
    ):
        details = {
            "error_type": "rate_limit_exceeded"
        }
        if retry_after:
            details["retry_after_seconds"] = retry_after
        if limit:
            details["request_limit"] = limit
        if window:
            details["time_window_seconds"] = window
        
        super().__init__(
            message=message,
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            details=details
        )


class AuthenticationError(BCAssessmentAPIException):
    """Raised when authentication fails."""
    
    def __init__(
        self,
        message: str = "Authentication failed",
        details: Optional[Dict[str, Any]] = None
    ):
        details = details or {}
        details["error_type"] = "authentication_error"
        
        super().__init__(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            details=details
        )


class AuthorizationError(BCAssessmentAPIException):
    """Raised when authorization fails."""
    
    def __init__(
        self,
        message: str = "Insufficient permissions",
        required_permission: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        details = details or {}
        details["error_type"] = "authorization_error"
        if required_permission:
            details["required_permission"] = required_permission
        
        super().__init__(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
            details=details
        )


class ExternalServiceError(BCAssessmentAPIException):
    """Raised when external service calls fail."""
    
    def __init__(
        self,
        service_name: str,
        message: Optional[str] = None,
        status_code: Optional[int] = None,
        response_body: Optional[str] = None
    ):
        message = message or f"External service '{service_name}' error"
        details = {
            "service_name": service_name,
            "error_type": "external_service_error"
        }
        if status_code:
            details["external_status_code"] = status_code
        if response_body:
            details["external_response"] = response_body
        
        super().__init__(
            message=message,
            status_code=status.HTTP_502_BAD_GATEWAY,
            details=details
        )


# Utility functions for converting exceptions to HTTP responses
def exception_to_http_exception(exc: BCAssessmentAPIException) -> HTTPException:
    """Convert a BC Assessment API exception to FastAPI HTTPException."""
    return HTTPException(
        status_code=exc.status_code,
        detail={
            "message": exc.message,
            "details": exc.details,
            "type": exc.__class__.__name__
        }
    )


def handle_unexpected_error(
    error: Exception,
    message: str = "An unexpected error occurred"
) -> BCAssessmentAPIException:
    """Handle unexpected errors by wrapping them in a BC Assessment API exception."""
    return BCAssessmentAPIException(
        message=message,
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        details={
            "error_type": "unexpected_error",
            "original_error": str(error),
            "error_class": error.__class__.__name__
        }
    )


# Export all exceptions
__all__ = [
    "BCAssessmentAPIException",
    "ValidationError",
    "AddressNotFoundError", 
    "DataSourceError",
    "CSVFileError",
    "DatabaseError",
    "ConfigurationError",
    "RateLimitError",
    "AuthenticationError",
    "AuthorizationError",
    "ExternalServiceError",
    "exception_to_http_exception",
    "handle_unexpected_error"
]