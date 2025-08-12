"""
Activity API endpoints.
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.security import require_api_key
from app.db.database import get_db
from app.crud.activity import activity_crud
from app.crud.organization import organization_crud
from app.schemas import (
    ActivityResponse,
    ActivityTreeNode,
    OrganizationResponse,
    OrganizationDetailResponse,
    ErrorResponse
)

router = APIRouter(tags=["activities"])


@router.get(
    "/",
    response_model=List[ActivityTreeNode],
    summary="Get activity hierarchy tree",
    description="Retrieve the complete hierarchical tree structure of all business activities (max 3 levels deep).",
    responses={
        200: {
            "description": "Activity tree retrieved successfully",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "name": "Food",
                            "parent_id": None,
                            "level": 1,
                            "children": [
                                {
                                    "id": 2,
                                    "name": "Meat products",
                                    "parent_id": 1,
                                    "level": 2,
                                    "children": [
                                        {
                                            "id": 5,
                                            "name": "Fresh meat",
                                            "parent_id": 2,
                                            "level": 3,
                                            "children": []
                                        }
                                    ]
                                },
                                {
                                    "id": 3,
                                    "name": "Dairy products",
                                    "parent_id": 1,
                                    "level": 2,
                                    "children": []
                                }
                            ]
                        }
                    ]
                }
            }
        },
        401: {"model": ErrorResponse, "description": "Authentication required"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def list_activities(
    api_key: str = Depends(require_api_key),
    db: Session = Depends(get_db)
):
    """
    **Get Activity Hierarchy Tree**
    
    Retrieve the complete hierarchical tree structure of all business activities.
    The tree has a maximum depth of 3 levels as defined in the business requirements.
    
    **Tree Structure:**
    - **Level 1**: Main categories (e.g., "Food", "Cars", "Services")  
    - **Level 2**: Subcategories (e.g., "Meat products", "Dairy products")
    - **Level 3**: Specific types (e.g., "Fresh meat", "Organic dairy")
    
    **Response Format:**
    Each activity node includes:
    - Basic activity information (id, name, parent_id, level)
    - Array of child activities (recursive structure)
    - Empty children array for leaf nodes
    
    **Example Request:**
    ```bash
    curl -X GET "http://localhost:8000/api/v1/activities/" \
         -H "X-API-Key: your_api_key_here"
    ```
    
    **Example Response:**
    ```json
    [
        {
            "id": 1,
            "name": "Food",
            "parent_id": null,
            "level": 1,
            "created_at": "2024-01-05T12:00:00Z",
            "children": [
                {
                    "id": 2,
                    "name": "Meat products",
                    "parent_id": 1,
                    "level": 2,
                    "created_at": "2024-01-05T12:05:00Z",
                    "children": [
                        {
                            "id": 5,
                            "name": "Fresh meat",
                            "parent_id": 2,
                            "level": 3,
                            "created_at": "2024-01-05T12:10:00Z",
                            "children": []
                        }
                    ]
                },
                {
                    "id": 3,
                    "name": "Dairy products", 
                    "parent_id": 1,
                    "level": 2,
                    "created_at": "2024-01-05T12:06:00Z",
                    "children": []
                }
            ]
        },
        {
            "id": 10,
            "name": "Cars",
            "parent_id": null,
            "level": 1,
            "created_at": "2024-01-05T12:15:00Z",
            "children": [
                {
                    "id": 11,
                    "name": "Passenger cars",
                    "parent_id": 10,
                    "level": 2,
                    "created_at": "2024-01-05T12:20:00Z",
                    "children": []
                }
            ]
        }
    ]
    ```
    
    **Use Cases:**
    - Display activity categories in a UI tree component
    - Build hierarchical navigation menus
    - Understand the complete business activity taxonomy
    """
    try:
        activities = activity_crud.get_activity_tree(db)
        return activities
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve activities: {str(e)}")


@router.get(
    "/{activity_id}/organizations/",
    response_model=List[OrganizationDetailResponse],
    summary="Get organizations by activity type",
    description="Retrieve organizations associated with a specific activity, with optional hierarchical search including child activities.",
    responses={
        200: {
            "description": "Organizations for the activity retrieved successfully",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "name": "ООО Рога и Копыта",
                            "building_id": 1,
                            "building": {
                                "address": "Москва, ул. Ленина 1",
                                "latitude": 55.7558,
                                "longitude": 37.6176
                            },
                            "activities": [
                                {"id": 2, "name": "Meat products", "parent_id": 1},
                                {"id": 3, "name": "Dairy products", "parent_id": 1}
                            ]
                        }
                    ]
                }
            }
        },
        401: {"model": ErrorResponse, "description": "Authentication required"},
        404: {
            "description": "Activity not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Activity not found"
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
                                "loc": ["path", "activity_id"],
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
async def get_organizations_by_activity(
    activity_id: int,
    include_children: bool = Query(True, description="Include organizations from child activities in the hierarchy"),
    skip: int = Query(0, ge=0, description="Number of organizations to skip for pagination"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of organizations to return"),
    api_key: str = Depends(require_api_key),
    db: Session = Depends(get_db)
):
    """
    **Get Organizations by Activity Type**
    
    Retrieve all organizations associated with a specific business activity. 
    Supports hierarchical search to include organizations from child activities.
    
    **Path Parameters:**
    - **activity_id**: Unique identifier of the activity
    
    **Query Parameters:**
    - **include_children**: Include organizations from child activities (default: True)
    - **skip**: Number of organizations to skip for pagination (default: 0) 
    - **limit**: Maximum number of organizations to return (1-1000, default: 100)
    
    **Hierarchical Search Behavior:**
    
    **When include_children=true (default):**
    - Searching for "Food" (level 1) returns organizations with:
      - Direct "Food" activity assignment
      - "Meat products" activity (child of Food)
      - "Dairy products" activity (child of Food) 
      - "Fresh meat" activity (grandchild of Food)
    
    **When include_children=false:**
    - Only returns organizations directly associated with the specified activity
    - No child activity organizations included
    
    **Example Request (with hierarchical search):**
    ```bash
    curl -X GET "http://localhost:8000/api/v1/activities/1/organizations/?include_children=true&limit=20" \
         -H "X-API-Key: your_api_key_here"
    ```
    
    **Example Request (direct activity only):**
    ```bash
    curl -X GET "http://localhost:8000/api/v1/activities/1/organizations/?include_children=false" \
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
                "longitude": 37.6176,
                "created_at": "2024-01-10T09:00:00Z"
            },
            "phones": [
                {"id": 1, "phone_number": "2-222-222", "organization_id": 1}
            ],
            "activities": [
                {"id": 2, "name": "Meat products", "parent_id": 1, "level": 2},
                {"id": 3, "name": "Dairy products", "parent_id": 1, "level": 2}
            ],
            "created_at": "2024-01-15T10:30:00Z"
        },
        {
            "id": 8,
            "name": "Мясокомбинат Северный",
            "building_id": 4,
            "building": {
                "id": 4,
                "address": "Екатеринбург, ул. Промышленная 15",
                "latitude": 56.8431,
                "longitude": 60.6454,
                "created_at": "2024-01-12T14:30:00Z"
            },
            "phones": [
                {"id": 15, "phone_number": "343-555-0199", "organization_id": 8}
            ],
            "activities": [
                {"id": 5, "name": "Fresh meat", "parent_id": 2, "level": 3}
            ],
            "created_at": "2024-01-25T08:15:00Z"
        }
    ]
    ```
    
    **Use Cases:**
    - Find all food-related businesses (using hierarchical search)
    - Get organizations in a specific niche (using direct search)
    - Analyze market presence by activity category
    - Generate industry-specific reports
    """
    try:
        # Check if activity exists
        activity = activity_crud.get(db, id=activity_id)
        if not activity:
            raise HTTPException(status_code=404, detail="Activity not found")
        
        # Get organizations by activity (with hierarchical search if requested)
        organizations = organization_crud.get_by_activity(
            db, 
            activity_id=activity_id, 
            include_children=include_children,
            skip=skip, 
            limit=limit
        )
        return organizations
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve organizations: {str(e)}") 