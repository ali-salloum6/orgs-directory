"""
Organization Pydantic schemas for request/response models.
"""
from datetime import datetime
from typing import List, Optional, TYPE_CHECKING
from pydantic import BaseModel, Field, ConfigDict, field_validator
import re

if TYPE_CHECKING:
    from app.schemas.building import BuildingResponse
    from app.schemas.activity import ActivityResponse


class OrganizationPhoneBase(BaseModel):
    """Base schema for organization phone numbers."""
    phone_number: str = Field(..., description="Phone number", min_length=1, max_length=20)
    
    @field_validator('phone_number')
    @classmethod
    def validate_phone_number(cls, v):
        # Basic phone number validation - allowing various formats
        phone_pattern = r'^[\d\-\+\(\)\s]+$'
        if not re.match(phone_pattern, v.strip()):
            raise ValueError('Invalid phone number format')
        return v.strip()


class OrganizationPhoneCreate(OrganizationPhoneBase):
    """Schema for creating organization phone number."""
    pass


class OrganizationPhoneResponse(OrganizationPhoneBase):
    """Schema for organization phone number response."""
    id: int = Field(..., description="Phone number ID")
    organization_id: int = Field(..., description="Organization ID")
    
    model_config = ConfigDict(from_attributes=True)


class OrganizationBase(BaseModel):
    """Base Organization schema with common fields."""
    name: str = Field(..., description="Organization name", min_length=1, max_length=300)
    building_id: int = Field(..., description="Building ID where organization is located")


class OrganizationCreate(OrganizationBase):
    """Schema for creating a new organization."""
    building_id: int = Field(..., description="Building ID where organization is located")
    phone_numbers: List[str] = Field(default=[], description="Phone numbers")
    activity_ids: List[int] = Field(default=[], description="Activity IDs", min_length=0)
    
    @field_validator('phone_numbers')
    @classmethod
    def validate_phone_numbers(cls, v):
        if not v:
            raise ValueError('At least one phone number is required')
        # Validate each phone number
        phone_pattern = r'^[\d\-\+\(\)\s]+$'
        for phone in v:
            if not re.match(phone_pattern, phone.strip()):
                raise ValueError(f'Invalid phone number format: {phone}')
        return [phone.strip() for phone in v]


class OrganizationUpdate(BaseModel):
    """Schema for updating an existing organization."""
    name: Optional[str] = Field(None, description="Organization name", min_length=1, max_length=300)
    building_id: Optional[int] = Field(None, description="Building ID where organization is located")
    phone_numbers: Optional[List[str]] = Field(None, description="List of phone numbers")
    activity_ids: Optional[List[int]] = Field(None, description="List of activity IDs")
    
    @field_validator('phone_numbers')
    @classmethod
    def validate_phone_numbers(cls, v):
        if v is not None:
            if not v:
                raise ValueError('At least one phone number is required if provided')
            # Validate each phone number
            phone_pattern = r'^[\d\-\+\(\)\s]+$'
            for phone in v:
                if not re.match(phone_pattern, phone.strip()):
                    raise ValueError(f'Invalid phone number format: {phone}')
            return [phone.strip() for phone in v]
        return v


class OrganizationResponse(OrganizationBase):
    """Schema for organization response."""
    id: int = Field(..., description="Organization ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    
    model_config = ConfigDict(from_attributes=True)


class OrganizationDetailResponse(OrganizationResponse):
    """Schema for detailed organization response with all relationships."""
    building: "BuildingResponse" = Field(..., description="Building information")
    phones: List[OrganizationPhoneResponse] = Field(default=[], description="Phone numbers")
    activities: List["ActivityResponse"] = Field(default=[], description="Activities")
    
    model_config = ConfigDict(from_attributes=True)


class OrganizationSearch(BaseModel):
    """Schema for organization search parameters."""
    name: Optional[str] = Field(None, description="Search by organization name (partial match)")
    building_id: Optional[int] = Field(None, description="Filter by building ID")
    activity_id: Optional[int] = Field(None, description="Filter by activity ID (includes child activities)")
    phone_number: Optional[str] = Field(None, description="Search by phone number (partial match)")


class OrganizationLocationSearch(BaseModel):
    """Schema for location-based organization search."""
    latitude: float = Field(..., description="Center latitude", ge=-90, le=90)
    longitude: float = Field(..., description="Center longitude", ge=-180, le=180)
    radius_km: Optional[float] = Field(None, description="Search radius in kilometers", gt=0)
    min_latitude: Optional[float] = Field(None, description="Minimum latitude for rectangular search", ge=-90, le=90)
    max_latitude: Optional[float] = Field(None, description="Maximum latitude for rectangular search", ge=-90, le=90)
    min_longitude: Optional[float] = Field(None, description="Minimum longitude for rectangular search", ge=-180, le=180)
    max_longitude: Optional[float] = Field(None, description="Maximum longitude for rectangular search", ge=-180, le=180)
    
    @field_validator('min_latitude', 'max_latitude', 'min_longitude', 'max_longitude')
    @classmethod
    def validate_rectangular_search(cls, v, info):
        # This will be validated in the business logic to ensure rectangular bounds are consistent
        return v


class OrganizationListResponse(BaseModel):
    """Schema for paginated organization list response."""
    items: List[OrganizationDetailResponse] = Field(..., description="List of organizations")
    total: int = Field(..., description="Total number of organizations matching criteria")
    page: int = Field(..., description="Current page number")
    size: int = Field(..., description="Number of items per page") 