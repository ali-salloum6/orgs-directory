"""
Main FastAPI application entry point.
"""
from fastapi import FastAPI, Depends

from app.core.config import settings
from app.core.security import require_api_key
from app.api.api import api_router

# Define tags for endpoint grouping in documentation
tags_metadata = [
    {
        "name": "organizations",
        "description": "Operations with organizations. Manage organization data, search by various criteria including name, location, and activity type.",
    },
    {
        "name": "buildings", 
        "description": "Operations with buildings. Manage building data and find organizations located in specific buildings.",
    },
    {
        "name": "activities",
        "description": "Operations with activities. Manage the hierarchical activity tree and find organizations by activity type.",
    },
    {
        "name": "authentication",
        "description": "Authentication testing endpoints. Verify API key functionality.",
    },
    {
        "name": "system",
        "description": "System endpoints for health checks and general information.",
    },
]

app = FastAPI(
    title="Organizations Directory API",
    description="""
## Organizations Directory REST API

A comprehensive REST API for managing a directory of Organizations, Buildings, and Activities with geographic search capabilities.

### Features

* **Organizations Management**: Store and retrieve organization information including name, phone numbers, building location, and business activities
* **Geographic Search**: Find organizations within a radius or rectangular area using latitude/longitude coordinates  
* **Hierarchical Activities**: Support for nested activity categories (up to 3 levels deep)
* **Multi-criteria Search**: Search organizations by name, location, activity type, or building
* **Authentication**: Secure API access using static API keys
* **Pagination**: Efficient data retrieval with pagination support

### Authentication

This API uses API key authentication. Include your API key in the request header:

```
X-API-Key: your_api_key_here
```

You can also provide the API key as a query parameter:

```
?api_key=your_api_key_here
```

### Geographic Coordinates

All geographic coordinates use the WGS84 coordinate system:
- **Latitude**: -90 to 90 degrees
- **Longitude**: -180 to 180 degrees

### Activity Hierarchy

Activities are organized in a tree structure with a maximum depth of 3 levels:

```
Level 1: Food
├── Level 2: Meat products
│   └── Level 3: Fresh meat
└── Level 2: Dairy products  
    └── Level 3: Organic dairy
```

### Data Model Relationships

- **Organization** belongs to one **Building**
- **Organization** can have multiple **Phone Numbers**
- **Organization** can be associated with multiple **Activities**
- **Activity** can have child activities (hierarchical tree structure)
- **Building** has geographic coordinates and can house multiple organizations
    """,
    version=settings.app_version,
    contact={
        "name": "Organizations Directory API Team",
        "email": "admin@organizations-api.example.com",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
    openapi_tags=tags_metadata,
    debug=settings.debug,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/api/v1/openapi.json",
)

# Include the main API router
app.include_router(api_router, prefix="/api/v1")


@app.get(
    "/",
    tags=["system"],
    summary="API Root Information",
    description="Get basic information about the Organizations Directory API including version and status.",
    responses={
        200: {
            "description": "API information",
            "content": {
                "application/json": {
                    "example": {
                        "message": "Organizations Directory API",
                        "version": "1.0.0",
                        "status": "running"
                    }
                }
            }
        }
    }
)
async def root():
    """
    **API Root Endpoint**
    
    Returns basic information about the Organizations Directory API.
    This endpoint does not require authentication.
    
    **Example Response:**
    ```json
    {
        "message": "Organizations Directory API",
        "version": "1.0.0", 
        "status": "running"
    }
    ```
    """
    return {
        "message": "Organizations Directory API",
        "version": settings.app_version,
        "status": "running"
    }


@app.get(
    "/auth/test",
    tags=["authentication"],
    summary="Test API Authentication",
    description="Test endpoint to verify that API key authentication is working correctly.",
    responses={
        200: {
            "description": "Authentication successful",
            "content": {
                "application/json": {
                    "example": {
                        "message": "Authentication successful!",
                        "authenticated": True,
                        "api_key_verified": True
                    }
                }
            }
        },
        401: {
            "description": "Authentication failed - invalid or missing API key",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Invalid API key"
                    }
                }
            }
        }
    }
)
async def test_auth(api_key: str = Depends(require_api_key)):
    """
    **Test API Key Authentication**
    
    Use this endpoint to verify that your API key is working correctly.
    
    **Authentication Required:** Yes
    
    **Example Request:**
    ```bash
    curl -X GET "http://localhost:8000/auth/test" \
         -H "X-API-Key: your_api_key_here"
    ```
    
    **Example Response:**
    ```json
    {
        "message": "Authentication successful!",
        "authenticated": true,
        "api_key_verified": true
    }
    ```
    """
    return {
        "message": "Authentication successful!",
        "authenticated": True,
        "api_key_verified": True
    }


@app.get(
    "/health",
    tags=["system"],
    summary="Health Check",
    description="Check the health status of the API service.",
    responses={
        200: {
            "description": "Service is healthy",
            "content": {
                "application/json": {
                    "example": {
                        "status": "healthy",
                        "app": "Organizations Directory API",
                        "version": "1.0.0"
                    }
                }
            }
        }
    }
)
async def health_check():
    """
    **Health Check Endpoint**
    
    Returns the current health status of the API service.
    This endpoint does not require authentication.
    
    **Example Response:**
    ```json
    {
        "status": "healthy",
        "app": "Organizations Directory API",
        "version": "1.0.0"
    }
    ```
    """
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version
    } 