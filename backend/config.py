"""
Configuration management for the Bullish Stock Scanner backend.

This module loads environment variables using Pydantic BaseSettings and provides
a centralized configuration object for the application.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Environment variables can be set in a .env file or system environment.
    See .env.example for required variables.
    """
    
    # Polygon.io / Massive REST API Configuration
    polygon_token: str
    
    # Cache Configuration
    cache_dir: str = "./cache"
    cache_ttl_hours: int = 24
    
    # Logging Configuration
    log_level: str = "INFO"
    
    # Default Scan Parameters
    default_min_price: float = 5.0
    default_min_volume: int = 100000
    default_min_market_cap: float = 100000000.0
    default_top_n: int = 10
    
    # API Rate Limiting
    # Free tier: 5 requests/minute
    # Paid tiers: Higher limits (adjust based on your plan)
    rate_limit_per_minute: int = 5
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )


# Global settings instance
settings = Settings()
