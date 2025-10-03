"""
BC Assessment API application package.

A professional, production-ready FastAPI application for BC Assessment
value lookups with comprehensive error handling, logging, and monitoring.
"""

__version__ = "2.0.0"
__author__ = "BC Assessment API Team"
__description__ = "Professional API for BC Assessment value lookups"

from .main import app

__all__ = ["app"]