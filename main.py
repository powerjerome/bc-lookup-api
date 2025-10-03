"""
Main entry point for BC Assessment API.

This module provides the entry point for running the FastAPI application
in different environments (development, production, etc.).
"""

import sys
import uvicorn
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.main import app
from app.core.config import settings


def run_development_server():
    """Run the development server with hot reload."""
    uvicorn.run(
        "app.main:app",
        host=settings.api.host,
        port=settings.api.port,
        reload=True,
        reload_dirs=[str(project_root / "app")],
        log_level=settings.logging.level.lower()
    )


def run_production_server():
    """Run the production server."""
    uvicorn.run(
        app,
        host=settings.api.host,
        port=settings.api.port,
        workers=settings.api.workers,
        log_level=settings.logging.level.lower(),
        access_log=True
    )


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="BC Assessment API Server")
    parser.add_argument(
        "--mode",
        choices=["dev", "prod"],
        default="dev" if settings.is_development else "prod",
        help="Server mode (development or production)"
    )
    parser.add_argument(
        "--host",
        default=settings.api.host,
        help="Host to bind to"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=settings.api.port,
        help="Port to bind to"
    )
    
    args = parser.parse_args()
    
    # Override settings with command line arguments
    settings.api.host = args.host
    settings.api.port = args.port
    
    if args.mode == "dev":
        print(f"🚀 Starting BC Assessment API in DEVELOPMENT mode")
        print(f"🌐 Server will be available at http://{args.host}:{args.port}")
        print(f"📚 API documentation at http://{args.host}:{args.port}/docs")
        print(f"💚 Health check at http://{args.host}:{args.port}/health")
        print()
        run_development_server()
    else:
        print(f"🚀 Starting BC Assessment API in PRODUCTION mode")
        print(f"🌐 Server will be available at http://{args.host}:{args.port}")
        print()
        run_production_server()