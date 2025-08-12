"""
Common Pydantic schemas for shared functionality.
"""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    """Schema for API error responses."""
    error: str = Field(..., description="Error type or code")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")


class ValidationErrorResponse(BaseModel):
    """Schema for validation error responses."""
    error: str = Field(default="validation_error", description="Error type")
    message: str = Field(..., description="Human-readable error message")
    validation_errors: List[Dict[str, Any]] = Field(..., description="Detailed validation errors")


class SuccessResponse(BaseModel):
    """Schema for successful operation responses."""
    success: bool = Field(True, description="Operation success status")
    message: str = Field(..., description="Success message")
    data: Optional[Dict[str, Any]] = Field(None, description="Additional response data")


class PaginationParams(BaseModel):
    """Schema for pagination parameters."""
    page: int = Field(1, description="Page number (1-based)", ge=1)
    per_page: int = Field(20, description="Number of items per page", ge=1, le=100)
    
    @property
    def skip(self) -> int:
        """Calculate skip value for database queries."""
        return (self.page - 1) * self.per_page
    
    @property
    def limit(self) -> int:
        """Get limit value for database queries."""
        return self.per_page


class PaginationMeta(BaseModel):
    """Schema for pagination metadata."""
    page: int = Field(..., description="Current page number")
    per_page: int = Field(..., description="Number of items per page")
    total: int = Field(..., description="Total number of items")
    total_pages: int = Field(..., description="Total number of pages")
    has_next: bool = Field(..., description="Whether there is a next page")
    has_prev: bool = Field(..., description="Whether there is a previous page")


class PaginatedResponse(BaseModel):
    """Generic schema for paginated responses."""
    items: List[Any] = Field(..., description="List of items")
    pagination: PaginationMeta = Field(..., description="Pagination metadata")


class SearchParams(BaseModel):
    """Schema for common search parameters."""
    query: Optional[str] = Field(None, description="Search query string", max_length=200)
    sort_by: Optional[str] = Field("id", description="Field to sort by")
    sort_order: Optional[str] = Field("asc", description="Sort order: 'asc' or 'desc'", pattern="^(asc|desc)$")


class GeographicPoint(BaseModel):
    """Schema for geographic coordinates."""
    latitude: float = Field(..., description="Latitude coordinate", ge=-90, le=90)
    longitude: float = Field(..., description="Longitude coordinate", ge=-180, le=180)


class GeographicBounds(BaseModel):
    """Schema for rectangular geographic bounds."""
    min_latitude: float = Field(..., description="Minimum latitude", ge=-90, le=90)
    max_latitude: float = Field(..., description="Maximum latitude", ge=-90, le=90)
    min_longitude: float = Field(..., description="Minimum longitude", ge=-180, le=180)
    max_longitude: float = Field(..., description="Maximum longitude", ge=-180, le=180)
    
    def model_post_init(self, __context: Any) -> None:
        """Validate that bounds are logical."""
        if self.min_latitude >= self.max_latitude:
            raise ValueError("min_latitude must be less than max_latitude")
        if self.min_longitude >= self.max_longitude:
            raise ValueError("min_longitude must be less than max_longitude")


class HealthCheck(BaseModel):
    """Schema for health check response."""
    status: str = Field(..., description="Service status")
    timestamp: str = Field(..., description="Timestamp of health check")
    version: Optional[str] = Field(None, description="Application version")
    database: Optional[str] = Field(None, description="Database connection status") 