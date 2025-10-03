"""
Core configuration management for BC Assessment API.

This module handles all configuration settings including:
- Environment variables
- Database configuration  
- API settings
- Logging configuration
- Security settings
"""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from pydantic import Field, validator
from pydantic_settings import BaseSettings


class LoggingConfig(BaseSettings):
    """Logging configuration settings."""
    
    level: str = Field(default="INFO", env="LOG_LEVEL")
    format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        env="LOG_FORMAT"
    )
    json_logs: bool = Field(default=False, env="JSON_LOGS")
    
    class Config:
        env_prefix = "LOG_"


class DatabaseConfig(BaseSettings):
    """Database configuration settings."""
    
    url: str = Field(default="sqlite:///./bc_assessment.db", env="DATABASE_URL")
    echo: bool = Field(default=False, env="DB_ECHO")
    pool_size: int = Field(default=5, env="DB_POOL_SIZE")
    max_overflow: int = Field(default=10, env="DB_MAX_OVERFLOW")
    
    class Config:
        env_prefix = "DB_"


class APIConfig(BaseSettings):
    """API configuration settings."""
    
    title: str = Field(default="BC Assessment Value Lookup API", env="API_TITLE")
    description: str = Field(
        default="Professional API for BC Assessment value lookups with advanced error handling and monitoring",
        env="API_DESCRIPTION"
    )
    version: str = Field(default="2.0.0", env="API_VERSION")
    debug: bool = Field(default=False, env="DEBUG")
    
    # Server settings
    host: str = Field(default="127.0.0.1", env="HOST")
    port: int = Field(default=8000, env="PORT")
    workers: int = Field(default=1, env="WORKERS")
    
    # Security
    allowed_hosts: List[str] = Field(default=["*"])
    cors_origins: List[str] = Field(default=["*"])
    
    @validator("allowed_hosts", "cors_origins", pre=True)
    def parse_comma_separated(cls, v):
        if isinstance(v, str):
            return [item.strip() for item in v.split(",")]
        return v
    
    class Config:
        env_prefix = "API_"


class SecurityConfig(BaseSettings):
    """Security configuration settings."""
    
    secret_key: str = Field(default="dev-secret-key-change-in-production", env="SECRET_KEY")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(default=7, env="REFRESH_TOKEN_EXPIRE_DAYS")
    
    # Rate limiting
    rate_limit_enabled: bool = Field(default=True, env="RATE_LIMIT_ENABLED")
    rate_limit_requests: int = Field(default=100, env="RATE_LIMIT_REQUESTS")
    rate_limit_period: int = Field(default=60, env="RATE_LIMIT_PERIOD")  # seconds
    
    class Config:
        env_prefix = "SECURITY_"


class DataConfig(BaseSettings):
    """Data source configuration settings."""
    
    csv_file_path: str = Field(default="data/assessments.csv", env="CSV_FILE_PATH")
    cache_enabled: bool = Field(default=True, env="CACHE_ENABLED")
    cache_ttl_seconds: int = Field(default=300, env="CACHE_TTL_SECONDS")  # 5 minutes
    
    # Google Maps API (for future geocoding)
    google_maps_api_key: Optional[str] = Field(default=None, env="GOOGLE_MAPS_API_KEY")
    
    class Config:
        env_prefix = "DATA_"


class MonitoringConfig(BaseSettings):
    """Monitoring and observability configuration."""
    
    metrics_enabled: bool = Field(default=True, env="METRICS_ENABLED")
    metrics_path: str = Field(default="/metrics", env="METRICS_PATH")
    health_check_path: str = Field(default="/health", env="HEALTH_CHECK_PATH")
    
    # Prometheus settings
    prometheus_multiproc_dir: Optional[str] = Field(default=None, env="PROMETHEUS_MULTIPROC_DIR")
    
    class Config:
        env_prefix = "MONITORING_"


class Settings(BaseSettings):
    """Main application settings combining all configuration modules."""
    
    # Environment
    environment: str = Field(default="development", env="ENVIRONMENT")
    project_name: str = Field(default="bc-lookup-api", env="PROJECT_NAME")
    project_root: Path = Field(default_factory=lambda: Path(__file__).parent.parent)
    
    # Configuration modules
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    api: APIConfig = Field(default_factory=APIConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    data: DataConfig = Field(default_factory=DataConfig)
    monitoring: MonitoringConfig = Field(default_factory=MonitoringConfig)
    
    @validator("project_root", pre=True)
    def resolve_project_root(cls, v):
        if isinstance(v, str):
            return Path(v).resolve()
        return v.resolve() if isinstance(v, Path) else Path(v).resolve()
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment.lower() in ("development", "dev", "local")
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment.lower() in ("production", "prod")
    
    @property
    def is_testing(self) -> bool:
        """Check if running in testing environment."""
        return self.environment.lower() in ("testing", "test")
    
    def get_data_file_path(self, filename: str) -> Path:
        """Get absolute path for data files."""
        return self.project_root / "data" / filename
    
    def get_config_file_path(self, filename: str) -> Path:
        """Get absolute path for config files."""
        return self.project_root / "config" / filename
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Dependency to get settings instance."""
    return settings


def load_settings_from_file(config_path: Optional[str] = None) -> Settings:
    """Load settings from a specific configuration file."""
    if config_path:
        return Settings(_env_file=config_path)
    return settings


# Export commonly used settings
__all__ = [
    "Settings",
    "LoggingConfig", 
    "DatabaseConfig",
    "APIConfig",
    "SecurityConfig",
    "DataConfig",
    "MonitoringConfig",
    "settings",
    "get_settings",
    "load_settings_from_file"
]