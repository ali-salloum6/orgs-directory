"""
Activity Pydantic schemas for request/response models.
"""
from datetime import datetime
from typing import List, Optional, TYPE_CHECKING
from pydantic import BaseModel, Field, ConfigDict, field_validator

if TYPE_CHECKING:
    from app.schemas.organization import OrganizationResponse


class ActivityBase(BaseModel):
    """Base Activity schema with common fields."""
    name: str = Field(..., description="Activity name", min_length=1, max_length=200)
    parent_id: Optional[int] = Field(None, description="Parent activity ID for tree structure")
    level: int = Field(..., description="Activity level in tree (1-3)", ge=1, le=3)
    
    @field_validator('level')
    @classmethod
    def validate_level(cls, v):
        if v < 1 or v > 3:
            raise ValueError('Activity level must be between 1 and 3')
        return v


class ActivityCreate(ActivityBase):
    """Schema for creating a new activity."""
    pass


class ActivityUpdate(BaseModel):
    """Schema for updating an existing activity."""
    name: Optional[str] = Field(None, description="Activity name", min_length=1, max_length=200)
    parent_id: Optional[int] = Field(None, description="Parent activity ID for tree structure")
    level: Optional[int] = Field(None, description="Activity level in tree (1-3)", ge=1, le=3)
    
    @field_validator('level')
    @classmethod
    def validate_level(cls, v):
        if v is not None and (v < 1 or v > 3):
            raise ValueError('Activity level must be between 1 and 3')
        return v


class ActivityResponse(ActivityBase):
    """Schema for activity response."""
    id: int = Field(..., description="Activity ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    
    model_config = ConfigDict(from_attributes=True)


class ActivityTreeNode(ActivityResponse):
    """Schema for activity in tree structure with children."""
    children: List["ActivityTreeNode"] = Field(default=[], description="Child activities")
    
    model_config = ConfigDict(from_attributes=True)


class ActivityTree(BaseModel):
    """Schema for complete activity tree."""
    activities: List[ActivityTreeNode] = Field(..., description="Root level activities with children")


class ActivityWithOrganizations(ActivityResponse):
    """Schema for activity response with associated organizations."""
    organizations: List["OrganizationResponse"] = Field(default=[], description="Organizations with this activity")
    
    model_config = ConfigDict(from_attributes=True)


class ActivitySearch(BaseModel):
    """Schema for activity search parameters."""
    name: Optional[str] = Field(None, description="Search by activity name (partial match)")
    level: Optional[int] = Field(None, description="Filter by activity level", ge=1, le=3)
    parent_id: Optional[int] = Field(None, description="Filter by parent activity ID")
    include_children: bool = Field(True, description="Include organizations from child activities in search results") 