"""
Building Pydantic schemas for request/response models.
"""
from datetime import datetime
from typing import List, Optional, TYPE_CHECKING
from pydantic import BaseModel, Field, ConfigDict

if TYPE_CHECKING:
    from app.schemas.organization import OrganizationResponse


class BuildingBase(BaseModel):
    """Base Building schema with common fields."""
    address: str = Field(..., description="Building address", min_length=1, max_length=500)
    latitude: float = Field(..., description="Latitude coordinate", ge=-90, le=90)
    longitude: float = Field(..., description="Longitude coordinate", ge=-180, le=180)


class BuildingCreate(BuildingBase):
    """Schema for creating a new building."""
    pass


class BuildingUpdate(BaseModel):
    """Schema for updating an existing building."""
    address: Optional[str] = Field(None, description="Building address", min_length=1, max_length=500)
    latitude: Optional[float] = Field(None, description="Latitude coordinate", ge=-90, le=90)
    longitude: Optional[float] = Field(None, description="Longitude coordinate", ge=-180, le=180)


class BuildingResponse(BuildingBase):
    """Schema for building response."""
    id: int = Field(..., description="Building ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    
    model_config = ConfigDict(from_attributes=True)


class BuildingWithOrganizations(BuildingResponse):
    """Schema for building response with associated organizations."""
    organizations: List["OrganizationResponse"] = Field(default=[], description="Organizations in this building")
    
    model_config = ConfigDict(from_attributes=True) 