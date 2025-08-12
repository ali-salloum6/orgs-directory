"""
Pydantic schemas for the organization directory API.
"""

# Building schemas
from .building import (
    BuildingBase,
    BuildingCreate,
    BuildingUpdate,
    BuildingResponse,
    BuildingWithOrganizations,
)

# Activity schemas
from .activity import (
    ActivityBase,
    ActivityCreate,
    ActivityUpdate,
    ActivityResponse,
    ActivityTreeNode,
    ActivityTree,
    ActivityWithOrganizations,
    ActivitySearch,
)

# Organization schemas
from .organization import (
    OrganizationPhoneBase,
    OrganizationPhoneCreate,
    OrganizationPhoneResponse,
    OrganizationBase,
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationResponse,
    OrganizationDetailResponse,
    OrganizationSearch,
    OrganizationLocationSearch,
    OrganizationListResponse,
)

# Common schemas
from .common import (
    ErrorResponse,
    ValidationErrorResponse,
    SuccessResponse,
    PaginationParams,
    PaginationMeta,
    PaginatedResponse,
    SearchParams,
    GeographicPoint,
    GeographicBounds,
    HealthCheck,
)

# Rebuild models to resolve forward references
ActivityTreeNode.model_rebuild()
BuildingWithOrganizations.model_rebuild()
ActivityWithOrganizations.model_rebuild()
OrganizationDetailResponse.model_rebuild()

__all__ = [
    # Building schemas
    "BuildingBase",
    "BuildingCreate",
    "BuildingUpdate",
    "BuildingResponse",
    "BuildingWithOrganizations",
    
    # Activity schemas
    "ActivityBase",
    "ActivityCreate",
    "ActivityUpdate",
    "ActivityResponse",
    "ActivityTreeNode",
    "ActivityTree",
    "ActivityWithOrganizations",
    "ActivitySearch",
    
    # Organization schemas
    "OrganizationPhoneBase",
    "OrganizationPhoneCreate",
    "OrganizationPhoneResponse",
    "OrganizationBase",
    "OrganizationCreate",
    "OrganizationUpdate",
    "OrganizationResponse",
    "OrganizationDetailResponse",
    "OrganizationSearch",
    "OrganizationLocationSearch",
    "OrganizationListResponse",
    
    # Common schemas
    "ErrorResponse",
    "ValidationErrorResponse",
    "SuccessResponse",
    "PaginationParams",
    "PaginationMeta",
    "PaginatedResponse",
    "SearchParams",
    "GeographicPoint",
    "GeographicBounds",
    "HealthCheck",
] 