"""
Building API endpoints.
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.security import require_api_key
from app.db.database import get_db
from app.crud.building import building_crud
from app.crud.organization import organization_crud
from app.schemas import (
    BuildingResponse,
    OrganizationResponse,
    PaginationParams,
    ErrorResponse
)

router = APIRouter(tags=["buildings"])


@router.get(
    "/",
    response_model=List[BuildingResponse],
    summary="List all buildings",
    description="Get a paginated list of all buildings in the directory with their geographic locations.",
    responses={
        200: {
            "description": "Successfully retrieved buildings",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "address": "Москва, ул. Ленина 1, офис 3",
                            "latitude": 55.7558,
                            "longitude": 37.6176,
                            "created_at": "2024-01-10T09:00:00Z"
                        },
                        {
                            "id": 2,
                            "address": "Санкт-Петербург, Невский пр. 100",
                            "latitude": 59.9311,
                            "longitude": 30.3609,
                            "created_at": "2024-01-11T10:15:00Z"
                        }
                    ]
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
                                "loc": ["query", "limit"],
                                "msg": "ensure this value is less than or equal to 1000",
                                "type": "value_error.number.not_le"
                            }
                        ]
                    }
                }
            }
        },
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def list_buildings(
    skip: int = Query(0, ge=0, description="Number of buildings to skip for pagination"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of buildings to return"),
    api_key: str = Depends(require_api_key),
    db: Session = Depends(get_db)
):
    """
    **List All Buildings**
    
    Retrieve a paginated list of all buildings in the directory with their geographic coordinates.
    
    **Query Parameters:**
    - **skip**: Number of buildings to skip (for pagination, default: 0)
    - **limit**: Maximum number of buildings to return (1-1000, default: 100)
    
    **Response includes:**
    - Building ID and address
    - Geographic coordinates (latitude, longitude) in WGS84 format
    - Creation timestamp
    
    **Example Request:**
    ```bash
    curl -X GET "http://localhost:8000/api/v1/buildings/?skip=0&limit=50" \
         -H "X-API-Key: your_api_key_here"
    ```
    
    **Example Response:**
    ```json
    [
        {
            "id": 1,
            "address": "Москва, ул. Ленина 1, офис 3",
            "latitude": 55.7558,
            "longitude": 37.6176,
            "created_at": "2024-01-10T09:00:00Z"
        },
        {
            "id": 2,
            "address": "Санкт-Петербург, Невский пр. 100",
            "latitude": 59.9311,
            "longitude": 30.3609,
            "created_at": "2024-01-11T10:15:00Z"
        }
    ]
    ```
    """
    try:
        buildings = building_crud.get_multi(db, skip=skip, limit=limit)
        return buildings
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve buildings: {str(e)}")


@router.get(
    "/{building_id}/organizations/",
    response_model=List[OrganizationResponse],
    summary="Get organizations in a specific building",
    description="Retrieve all organizations located in the specified building with pagination support.",
    responses={
        200: {
            "description": "Organizations in the building retrieved successfully",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "name": "ООО Рога и Копыта",
                            "building_id": 1,
                            "created_at": "2024-01-15T10:30:00Z"
                        },
                        {
                            "id": 3,
                            "name": "ИП Иванов И.И.",
                            "building_id": 1,
                            "created_at": "2024-01-18T16:45:00Z"
                        }
                    ]
                }
            }
        },
        401: {"model": ErrorResponse, "description": "Authentication required"},
        404: {
            "description": "Building not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Building not found"
                    }
                }
            }
        },
        422: {
            "description": "Validation error in path or query parameters",
            "content": {
                "application/json": {
                    "example": {
                        "detail": [
                            {
                                "loc": ["path", "building_id"],
                                "msg": "ensure this value is greater than 0",
                                "type": "value_error.number.not_gt"
                            }
                        ]
                    }
                }
            }
        },
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def get_organizations_in_building(
    building_id: int,
    skip: int = Query(0, ge=0, description="Number of organizations to skip for pagination"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of organizations to return"),
    api_key: str = Depends(require_api_key),
    db: Session = Depends(get_db)
):
    """
    **Get Organizations in Building**
    
    Retrieve all organizations located in a specific building. This is useful for finding
    all businesses or entities that operate from the same address.
    
    **Path Parameters:**
    - **building_id**: Unique identifier of the building
    
    **Query Parameters:**
    - **skip**: Number of organizations to skip (for pagination, default: 0)
    - **limit**: Maximum number of organizations to return (1-1000, default: 100)
    
    **Use Cases:**
    - Find all businesses in a shopping center
    - List all companies in an office building
    - Get organizations sharing the same address
    
    **Example Request:**
    ```bash
    curl -X GET "http://localhost:8000/api/v1/buildings/1/organizations/?limit=25" \
         -H "X-API-Key: your_api_key_here"
    ```
    
    **Example Response:**
    ```json
    [
        {
            "id": 1,
            "name": "ООО Рога и Копыта",
            "building_id": 1,
            "created_at": "2024-01-15T10:30:00Z"
        },
        {
            "id": 3,
            "name": "ИП Иванов И.И.",
            "building_id": 1,
            "created_at": "2024-01-18T16:45:00Z"
        },
        {
            "id": 7,
            "name": "Кондитерская Сладость",
            "building_id": 1,
            "created_at": "2024-01-22T11:20:00Z"
        }
    ]
    ```
    
    **Note:** If the building doesn't exist, a 404 error will be returned. If the building
    exists but has no organizations, an empty array will be returned.
    """
    try:
        # Check if building exists
        building = building_crud.get(db, id=building_id)
        if not building:
            raise HTTPException(status_code=404, detail="Building not found")
        
        # Get organizations in the building
        organizations = organization_crud.get_by_building(
            db, building_id=building_id, skip=skip, limit=limit
        )
        return organizations
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve organizations: {str(e)}") 