"""
Organization API endpoints.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.security import require_api_key
from app.db.database import get_db
from app.crud.organization import organization_crud
from app.schemas import (
    OrganizationResponse,
    OrganizationDetailResponse,
    OrganizationListResponse,
    ErrorResponse,
    GeographicPoint,
    GeographicBounds
)

router = APIRouter(tags=["organizations"])


@router.get(
    "/",
    response_model=OrganizationListResponse,
    summary="List organizations with pagination",
    description="Get a paginated list of all organizations in the directory.",
    responses={
        200: {
            "description": "Successfully retrieved organizations",
            "content": {
                "application/json": {
                    "example": {
                        "items": [
                            {
                                "id": 1,
                                "name": "ООО Рога и Копыта",
                                "building_id": 1,
                                "created_at": "2024-01-15T10:30:00Z"
                            }
                        ],
                        "total": 50,
                        "page": 1,
                        "size": 100
                    }
                }
            }
        },
        401: {"model": ErrorResponse, "description": "Authentication required"},
        422: {
            "description": "Validation error in query parameters",
            "content": {
                "application/json": {
                    "example": {
                        "detail": [
                            {
                                "loc": ["query", "page"],
                                "msg": "ensure this value is greater than or equal to 1",
                                "type": "value_error.number.not_ge"
                            }
                        ]
                    }
                }
            }
        },
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def list_organizations(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    size: int = Query(100, ge=1, le=1000, description="Number of organizations per page"),
    api_key: str = Depends(require_api_key),
    db: Session = Depends(get_db)
):
    """
    **List Organizations with Pagination**
    
    Retrieve a paginated list of all organizations in the directory.
    
    **Parameters:**
    - **page**: Page number (1-based, default: 1)
    - **size**: Number of organizations per page (1-1000, default: 100)
    
    **Example Request:**
    ```bash
    curl -X GET "http://localhost:8000/api/v1/organizations/?page=1&size=50" \
         -H "X-API-Key: your_api_key_here"
    ```
    
    **Example Response:**
    ```json
    {
        "items": [
            {
                "id": 1,
                "name": "ООО Рога и Копыта",
                "building_id": 1,
                "created_at": "2024-01-15T10:30:00Z"
            },
            {
                "id": 2,
                "name": "АО Молочные продукты",
                "building_id": 2,
                "created_at": "2024-01-16T14:20:00Z"
            }
        ],
        "total": 125,
        "page": 1,
        "size": 50
    }
    ```
    """
    try:
        # Calculate skip for pagination
        skip = (page - 1) * size
        
        # Get organizations with pagination
        organizations = organization_crud.get_multi(db, skip=skip, limit=size)
        
        # Get total count for pagination metadata
        total = organization_crud.count(db)
        
        return OrganizationListResponse(
            items=organizations,
            total=total,
            page=page,
            size=size
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve organizations: {str(e)}")


@router.get(
    "/{organization_id}",
    response_model=OrganizationDetailResponse,
    summary="Get organization details by ID",
    description="Retrieve detailed information about a specific organization including building, activities, and phone numbers.",
    responses={
        200: {
            "description": "Organization details retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "name": "ООО Рога и Копыта",
                        "building_id": 1,
                        "building": {
                            "id": 1,
                            "address": "Москва, ул. Ленина 1, офис 3",
                            "latitude": 55.7558,
                            "longitude": 37.6176
                        },
                        "phones": [
                            {"id": 1, "phone_number": "2-222-222"},
                            {"id": 2, "phone_number": "8-923-666-13-13"}
                        ],
                        "activities": [
                            {"id": 2, "name": "Молочные продукты", "parent_id": 1},
                            {"id": 3, "name": "Мясные продукты", "parent_id": 1}
                        ],
                        "created_at": "2024-01-15T10:30:00Z"
                    }
                }
            }
        },
        401: {"model": ErrorResponse, "description": "Authentication required"},
        404: {
            "description": "Organization not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Organization not found"
                    }
                }
            }
        },
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def get_organization(
    organization_id: int,
    api_key: str = Depends(require_api_key),
    db: Session = Depends(get_db)
):
    """
    **Get Organization Details**
    
    Retrieve comprehensive information about a specific organization including:
    - Basic organization information
    - Building location details with coordinates
    - All associated phone numbers
    - All business activities
    
    **Path Parameters:**
    - **organization_id**: Unique identifier of the organization
    
    **Example Request:**
    ```bash
    curl -X GET "http://localhost:8000/api/v1/organizations/1" \
         -H "X-API-Key: your_api_key_here"
    ```
    
    **Example Response:**
    ```json
    {
        "id": 1,
        "name": "ООО Рога и Копыта",
        "building_id": 1,
        "building": {
            "id": 1,
            "address": "Москва, ул. Ленина 1, офис 3",
            "latitude": 55.7558,
            "longitude": 37.6176,
            "created_at": "2024-01-10T09:00:00Z"
        },
        "phones": [
            {"id": 1, "phone_number": "2-222-222", "organization_id": 1},
            {"id": 2, "phone_number": "8-923-666-13-13", "organization_id": 1}
        ],
        "activities": [
            {"id": 2, "name": "Молочные продукты", "parent_id": 1, "level": 2},
            {"id": 3, "name": "Мясные продукты", "parent_id": 1, "level": 2}
        ],
        "created_at": "2024-01-15T10:30:00Z"
    }
    ```
    """
    try:
        organization = organization_crud.get(db, id=organization_id)
        if not organization:
            raise HTTPException(status_code=404, detail="Organization not found")
        return organization
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve organization: {str(e)}")


@router.get(
    "/search/by-name/",
    response_model=List[OrganizationDetailResponse],
    summary="Search organizations by name",
    description="Search for organizations using partial name matching (case-insensitive).",
    responses={
        200: {
            "description": "Organizations matching search criteria",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "name": "ООО Рога и Копыта",
                            "building_id": 1,
                            "building": {"id": 1, "address": "Москва, ул. Ленина 1"},
                            "phones": [{"phone_number": "2-222-222"}],
                            "activities": [{"name": "Молочные продукты"}]
                        }
                    ]
                }
            }
        },
        401: {"model": ErrorResponse, "description": "Authentication required"},
        400: {
            "description": "Invalid search parameters",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Query parameter is required and cannot be empty"
                    }
                }
            }
        },
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def search_organizations_by_name(
    query: str = Query(..., min_length=1, max_length=200, description="Search term for organization name (minimum 1 character)"),
    skip: int = Query(0, ge=0, description="Number of organizations to skip for pagination"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of organizations to return"),
    api_key: str = Depends(require_api_key),
    db: Session = Depends(get_db)
):
    """
    **Search Organizations by Name**
    
    Search for organizations using partial, case-insensitive name matching.
    
    **Query Parameters:**
    - **query**: Search term to match against organization names (1-200 characters)
    - **skip**: Number of organizations to skip (for pagination, default: 0)
    - **limit**: Maximum number of organizations to return (1-1000, default: 100)
    
    **Search Behavior:**
    - Case-insensitive matching
    - Partial string matching (e.g., "рога" will match "ООО Рога и Копыта")
    - Returns organizations with full details including building and activities
    
    **Example Request:**
    ```bash
    curl -X GET "http://localhost:8000/api/v1/organizations/search/by-name/?query=молоко&limit=10" \
         -H "X-API-Key: your_api_key_here"
    ```
    
    **Example Response:**
    ```json
    [
        {
            "id": 5,
            "name": "Молокозавод Северный",
            "building_id": 3,
            "building": {
                "id": 3,
                "address": "Санкт-Петербург, Невский пр. 100",
                "latitude": 59.9311,
                "longitude": 30.3609
            },
            "phones": [
                {"id": 8, "phone_number": "812-555-0123"}
            ],
            "activities": [
                {"id": 2, "name": "Молочные продукты", "parent_id": 1}
            ],
            "created_at": "2024-01-20T11:45:00Z"
        }
    ]
    ```
    """
    try:
        if not query or not query.strip():
            raise HTTPException(status_code=400, detail="Query parameter is required and cannot be empty")
        
        organizations = organization_crud.search_by_name(
            db, 
            query=query.strip(),
            skip=skip, 
            limit=limit
        )
        return organizations
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to search organizations by name: {str(e)}")


@router.get(
    "/search/by-location/",
    response_model=List[OrganizationDetailResponse],
    summary="Search organizations by geographic location",
    description="Find organizations within a specified radius or rectangular geographic area.",
    responses={
        200: {
            "description": "Organizations within specified geographic area",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "name": "ООО Рога и Копыта",
                            "building": {
                                "address": "Москва, ул. Ленина 1",
                                "latitude": 55.7558,
                                "longitude": 37.6176
                            }
                        }
                    ]
                }
            }
        },
        401: {"model": ErrorResponse, "description": "Authentication required"},
        400: {
            "description": "Invalid location parameters",
            "content": {
                "application/json": {
                    "examples": {
                        "missing_params": {
                            "summary": "Missing required parameters",
                            "value": {
                                "detail": "Must provide either radius search parameters (latitude, longitude, radius_km) OR rectangular area parameters (north_lat, south_lat, east_lon, west_lon)"
                            }
                        },
                        "conflicting_params": {
                            "summary": "Conflicting parameters",
                            "value": {
                                "detail": "Cannot provide both radius and rectangular area parameters. Choose one search method."
                            }
                        },
                        "invalid_bounds": {
                            "summary": "Invalid rectangular bounds",
                            "value": {
                                "detail": "south_lat must be less than north_lat"
                            }
                        }
                    }
                }
            }
        },
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def search_organizations_by_location(
    # Radius search parameters
    latitude: Optional[float] = Query(None, ge=-90, le=90, description="Center latitude for radius search (WGS84)"),
    longitude: Optional[float] = Query(None, ge=-180, le=180, description="Center longitude for radius search (WGS84)"),
    radius_km: Optional[float] = Query(None, gt=0, le=1000, description="Search radius in kilometers (max 1000km)"),
    
    # Rectangular area search parameters
    north_lat: Optional[float] = Query(None, ge=-90, le=90, description="North boundary latitude for rectangular search"),
    south_lat: Optional[float] = Query(None, ge=-90, le=90, description="South boundary latitude for rectangular search"),
    east_lon: Optional[float] = Query(None, ge=-180, le=180, description="East boundary longitude for rectangular search"),
    west_lon: Optional[float] = Query(None, ge=-180, le=180, description="West boundary longitude for rectangular search"),
    
    # Pagination
    skip: int = Query(0, ge=0, description="Number of organizations to skip for pagination"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of organizations to return"),
    
    api_key: str = Depends(require_api_key),
    db: Session = Depends(get_db)
):
    """
    **Search Organizations by Geographic Location**
    
    Find organizations within a specified geographic area using either:
    1. **Radius search** - circular area around a center point
    2. **Rectangular search** - rectangular bounding box
    
    **Radius Search Parameters:**
    - **latitude**: Center latitude (-90 to 90 degrees, WGS84)
    - **longitude**: Center longitude (-180 to 180 degrees, WGS84) 
    - **radius_km**: Search radius in kilometers (0-1000 km)
    
    **Rectangular Search Parameters:**
    - **north_lat**: North boundary latitude
    - **south_lat**: South boundary latitude (must be < north_lat)
    - **east_lon**: East boundary longitude  
    - **west_lon**: West boundary longitude (must be < east_lon)
    
    **Pagination Parameters:**
    - **skip**: Number of organizations to skip (default: 0)
    - **limit**: Maximum number of organizations to return (1-1000, default: 100)
    
    **Example Request (Radius Search):**
    ```bash
    curl -X GET "http://localhost:8000/api/v1/organizations/search/by-location/?latitude=55.7558&longitude=37.6176&radius_km=5" \
         -H "X-API-Key: your_api_key_here"
    ```
    
    **Example Request (Rectangular Search):**
    ```bash
    curl -X GET "http://localhost:8000/api/v1/organizations/search/by-location/?north_lat=55.8&south_lat=55.7&east_lon=37.7&west_lon=37.6" \
         -H "X-API-Key: your_api_key_here"
    ```
    
    **Example Response:**
    ```json
    [
        {
            "id": 1,
            "name": "ООО Рога и Копыта",
            "building_id": 1,
            "building": {
                "id": 1,
                "address": "Москва, ул. Ленина 1, офис 3",
                "latitude": 55.7558,
                "longitude": 37.6176
            },
            "phones": [{"phone_number": "2-222-222"}],
            "activities": [{"name": "Молочные продукты"}],
            "created_at": "2024-01-15T10:30:00Z"
        }
    ]
    ```
    """
    try:
        # Validate parameters
        radius_params = [latitude, longitude, radius_km]
        rect_params = [north_lat, south_lat, east_lon, west_lon]
        
        radius_provided = all(p is not None for p in radius_params)
        rect_provided = all(p is not None for p in rect_params)
        
        if not radius_provided and not rect_provided:
            raise HTTPException(
                status_code=400,
                detail="Must provide either radius search parameters (latitude, longitude, radius_km) OR rectangular area parameters (north_lat, south_lat, east_lon, west_lon)"
            )
        
        if radius_provided and rect_provided:
            raise HTTPException(
                status_code=400,
                detail="Cannot provide both radius and rectangular area parameters. Choose one search method."
            )
        
        # Perform search based on method
        if radius_provided:
            organizations = organization_crud.search_by_location_radius(
                db,
                latitude=latitude,
                longitude=longitude,
                radius_km=radius_km,
                skip=skip,
                limit=limit
            )
        else:  # rect_provided
            # Validate rectangular bounds
            if south_lat >= north_lat:
                raise HTTPException(status_code=400, detail="south_lat must be less than north_lat")
            if west_lon >= east_lon:
                raise HTTPException(status_code=400, detail="west_lon must be less than east_lon")
            
            organizations = organization_crud.search_by_location_bounds(
                db,
                north_lat=north_lat,
                south_lat=south_lat,
                east_lon=east_lon,
                west_lon=west_lon,
                skip=skip,
                limit=limit
            )
        
        return organizations

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to search organizations by location: {str(e)}")


@router.get(
    "/search/by-activity/",
    response_model=List[OrganizationDetailResponse],
    summary="Search organizations by activity type",
    description="Find organizations by business activity with support for hierarchical activity trees.",
    responses={
        200: {
            "description": "Organizations matching activity criteria",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "name": "ООО Рога и Копыта",
                            "activities": [
                                {"id": 2, "name": "Молочные продукты", "parent_id": 1}
                            ]
                        }
                    ]
                }
            }
        },
        401: {"model": ErrorResponse, "description": "Authentication required"},
        400: {
            "description": "Invalid activity parameters",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "activity_id must be a positive integer"
                    }
                }
            }
        },
        404: {
            "description": "Activity not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Activity with id 999 not found"
                    }
                }
            }
        },
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def search_organizations_by_activity(
    activity_id: int = Query(..., gt=0, description="ID of the activity to search for"),
    include_children: bool = Query(True, description="Include organizations from child activities in the hierarchy"),
    skip: int = Query(0, ge=0, description="Number of organizations to skip for pagination"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of organizations to return"),
    api_key: str = Depends(require_api_key),
    db: Session = Depends(get_db)
):
    """
    **Search Organizations by Activity Type**
    
    Find organizations by their business activity type with support for hierarchical activity trees.
    
    **Query Parameters:**
    - **activity_id**: ID of the activity to search for (must be positive integer)
    - **include_children**: Include organizations from child activities (default: True)
    - **skip**: Number of organizations to skip for pagination (default: 0)
    - **limit**: Maximum number of organizations to return (1-1000, default: 100)
    
    **Hierarchical Search:**
    When `include_children=true`, searching for a parent activity returns organizations
    associated with both the parent activity and all its child activities.
    
    **Example:** Searching for "Food" (activity_id=1) with include_children=true will return:
    - Organizations with activity "Food" (level 1)
    - Organizations with activity "Meat products" (level 2, child of Food)  
    - Organizations with activity "Dairy products" (level 2, child of Food)
    - Organizations with activity "Fresh meat" (level 3, child of Meat products)
    
    **Example Request:**
    ```bash
    curl -X GET "http://localhost:8000/api/v1/organizations/search/by-activity/?activity_id=1&include_children=true" \
         -H "X-API-Key: your_api_key_here"
    ```
    
    **Example Response:**
    ```json
    [
        {
            "id": 1,
            "name": "ООО Рога и Копыта", 
            "building_id": 1,
            "building": {
                "address": "Москва, ул. Ленина 1",
                "latitude": 55.7558,
                "longitude": 37.6176
            },
            "phones": [{"phone_number": "2-222-222"}],
            "activities": [
                {"id": 2, "name": "Молочные продукты", "parent_id": 1, "level": 2},
                {"id": 3, "name": "Мясные продукты", "parent_id": 1, "level": 2}
            ],
            "created_at": "2024-01-15T10:30:00Z"
        }
    ]
    ```
    """
    try:
        # Delegate to organization_crud which handles activity existence checking
        organizations = organization_crud.get_by_activity(
            db,
            activity_id=activity_id,
            include_children=include_children,
            skip=skip,
            limit=limit
        )
        return organizations
    except ValueError as e:
        # This catches activity not found errors from CRUD
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to search organizations by activity: {str(e)}") 