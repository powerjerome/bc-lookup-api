"""
Logging configuration for BC Assessment API.

This module sets up structured logging with different formats for development
and production environments.
"""

import logging
import logging.config
import sys
from pathlib import Path
from typing import Dict, Any

import structlog
from structlog.processors import JSONRenderer

from .config import settings


def setup_logging() -> None:
    """Configure structured logging for the application."""
    
    # Configure standard library logging
    logging_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "format": settings.logging.format,
                "datefmt": "%Y-%m-%d %H:%M:%S"
            },
            "json": {
                "()": structlog.stdlib.ProcessorFormatter,
                "processor": JSONRenderer(),
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "level": settings.logging.level,
                "formatter": "json" if settings.logging.json_logs else "default",
                "stream": sys.stdout,
            },
        },
        "loggers": {
            "bc_assessment": {
                "level": settings.logging.level,
                "handlers": ["console"],
                "propagate": False,
            },
            "uvicorn": {
                "level": "INFO",
                "handlers": ["console"],
                "propagate": False,
            },
            "uvicorn.error": {
                "level": "INFO",
                "handlers": ["console"],
                "propagate": False,
            },
            "uvicorn.access": {
                "level": "INFO",
                "handlers": ["console"],
                "propagate": False,
            },
        },
        "root": {
            "level": settings.logging.level,
            "handlers": ["console"],
        },
    }
    
    logging.config.dictConfig(logging_config)
    
    # Configure structlog
    processors = [
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]
    
    if settings.logging.json_logs or settings.is_production:
        processors.append(JSONRenderer())
    else:
        processors.extend([
            structlog.dev.ConsoleRenderer(colors=True),
        ])
    
    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def get_logger(name: str = None) -> structlog.BoundLogger:
    """Get a configured logger instance."""
    logger_name = name or "bc_assessment"
    return structlog.get_logger(logger_name)


class LoggerMixin:
    """Mixin class to add structured logging to any class."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.logger = get_logger(self.__class__.__name__)
    
    def log_info(self, message: str, **kwargs) -> None:
        """Log info message with context."""
        self.logger.info(message, **kwargs)
    
    def log_error(self, message: str, error: Exception = None, **kwargs) -> None:
        """Log error message with context."""
        if error:
            kwargs["error"] = str(error)
            kwargs["error_type"] = error.__class__.__name__
        self.logger.error(message, **kwargs)
    
    def log_warning(self, message: str, **kwargs) -> None:
        """Log warning message with context."""
        self.logger.warning(message, **kwargs)
    
    def log_debug(self, message: str, **kwargs) -> None:
        """Log debug message with context."""
        self.logger.debug(message, **kwargs)


# Request logging utilities
def log_request_start(request_id: str, method: str, path: str, **kwargs) -> None:
    """Log the start of a request."""
    logger = get_logger("request")
    logger.info(
        "Request started",
        request_id=request_id,
        method=method,
        path=path,
        **kwargs
    )


def log_request_end(
    request_id: str,
    method: str,
    path: str,
    status_code: int,
    duration_ms: float,
    **kwargs
) -> None:
    """Log the end of a request."""
    logger = get_logger("request")
    logger.info(
        "Request completed",
        request_id=request_id,
        method=method,
        path=path,
        status_code=status_code,
        duration_ms=duration_ms,
        **kwargs
    )


def log_request_error(
    request_id: str,
    method: str,
    path: str,
    error: Exception,
    **kwargs
) -> None:
    """Log a request error."""
    logger = get_logger("request")
    logger.error(
        "Request failed",
        request_id=request_id,
        method=method,
        path=path,
        error=str(error),
        error_type=error.__class__.__name__,
        **kwargs
    )


# Business logic logging
def log_assessment_lookup(
    address: str,
    found: bool,
    value: float = None,
    execution_time_ms: float = None,
    **kwargs
) -> None:
    """Log assessment lookup operations."""
    logger = get_logger("assessment")
    logger.info(
        "Assessment lookup performed",
        address=address,
        found=found,
        assessment_value=value,
        execution_time_ms=execution_time_ms,
        **kwargs
    )


def log_data_source_operation(
    operation: str,
    source: str,
    success: bool,
    records_count: int = None,
    execution_time_ms: float = None,
    error: Exception = None,
    **kwargs
) -> None:
    """Log data source operations."""
    logger = get_logger("data_source")
    
    log_data = {
        "operation": operation,
        "source": source,
        "success": success,
        **kwargs
    }
    
    if records_count is not None:
        log_data["records_count"] = records_count
    if execution_time_ms is not None:
        log_data["execution_time_ms"] = execution_time_ms
    if error:
        log_data["error"] = str(error)
        log_data["error_type"] = error.__class__.__name__
    
    if success:
        logger.info("Data source operation completed", **log_data)
    else:
        logger.error("Data source operation failed", **log_data)


# Initialize logging when module is imported
setup_logging()

# Export main components
__all__ = [
    "setup_logging",
    "get_logger", 
    "LoggerMixin",
    "log_request_start",
    "log_request_end",
    "log_request_error",
    "log_assessment_lookup",
    "log_data_source_operation"
]