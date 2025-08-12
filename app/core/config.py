"""
Application configuration settings using Pydantic BaseSettings.
"""
from typing import Optional
from pydantic import Field, validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Application settings
    app_name: str = Field(default="Organizations Directory API", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    debug: bool = Field(default=False, env="DEBUG")
    
    # API Security
    api_key: str = Field(..., env="API_KEY", description="API key for authentication")
    
    # Database settings
    database_url: str = Field(
        ..., 
        env="DATABASE_URL",
        description="PostgreSQL database connection URL"
    )
    
    # Server settings
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")
    
    # Geographic search settings
    max_search_radius_km: float = Field(default=100.0, env="MAX_SEARCH_RADIUS_KM")
    default_page_size: int = Field(default=20, env="DEFAULT_PAGE_SIZE")
    max_page_size: int = Field(default=100, env="MAX_PAGE_SIZE")
    
    # Activity tree settings
    max_activity_depth: int = Field(default=3, env="MAX_ACTIVITY_DEPTH")
    
    @validator("api_key")
    def validate_api_key(cls, v):
        """Validate API key is not empty and has minimum length."""
        if not v or len(v.strip()) < 8:
            raise ValueError("API key must be at least 8 characters long")
        return v.strip()
    
    @validator("port")
    def validate_port(cls, v):
        """Validate port number is in valid range."""
        if not 1 <= v <= 65535:
            raise ValueError("Port must be between 1 and 65535")
        return v
    
    @validator("max_search_radius_km")
    def validate_search_radius(cls, v):
        """Validate search radius is positive."""
        if v <= 0:
            raise ValueError("Max search radius must be positive")
        return v
    
    @validator("max_activity_depth")
    def validate_activity_depth(cls, v):
        """Validate activity depth is between 1 and 5."""
        if not 1 <= v <= 5:
            raise ValueError("Activity depth must be between 1 and 5")
        return v

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings() 