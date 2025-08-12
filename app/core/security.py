"""
Security and authentication utilities.
"""
from typing import Optional, Union
from fastapi import HTTPException, Depends, Request, status
from fastapi.security import APIKeyHeader, APIKeyQuery, HTTPBearer
from fastapi.security.http import HTTPAuthorizationCredentials

from app.core.config import settings


# Initialize standard authentication schemes for OpenAPI compatibility
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
api_key_query = APIKeyQuery(name="api_key", auto_error=False)
bearer_auth = HTTPBearer(auto_error=False)


def verify_api_key_value(api_key: str) -> str:
    """
    Verify if the provided API key is valid.
    
    Args:
        api_key: The API key to verify
        
    Returns:
        The validated API key
        
    Raises:
        HTTPException: If the API key is invalid
    """
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key is required",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    if api_key != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    return api_key


async def get_api_key(
    header_key: Optional[str] = Depends(api_key_header),
    query_key: Optional[str] = Depends(api_key_query),
    bearer_token: Optional[HTTPAuthorizationCredentials] = Depends(bearer_auth)
) -> str:
    """
    Dependency to extract and validate API key from request.
    
    This dependency supports multiple authentication methods:
    - X-API-Key header (primary method)
    - api_key query parameter  
    - Authorization: Bearer <token> header
    
    Returns:
        The validated API key
        
    Raises:
        HTTPException: If no valid API key is provided
    """
    # Try header first (recommended method)
    if header_key:
        return verify_api_key_value(header_key)
    
    # Try query parameter
    if query_key:
        return verify_api_key_value(query_key)
    
    # Try Authorization Bearer header
    if bearer_token:
        return verify_api_key_value(bearer_token.credentials)
    
    # No API key provided
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="API key is required. Provide it via X-API-Key header, api_key query parameter, or Authorization Bearer token.",
        headers={"WWW-Authenticate": "Bearer"}
    )


# Main dependency for API key authentication
# Use this in your endpoints: api_key: str = Depends(require_api_key)
require_api_key = get_api_key


"""
USAGE EXAMPLES:

# Example: Using the authentication dependency
from fastapi import FastAPI, Depends
from app.core.security import require_api_key

app = FastAPI()

@app.get("/organizations/")
async def get_organizations(api_key: str = Depends(require_api_key)):
    # This endpoint requires a valid API key
    return {"message": "Authenticated request successful"}

@app.get("/buildings/")
async def get_buildings(api_key: str = Depends(require_api_key)):
    return {"message": "Authentication successful"}

CLIENT USAGE EXAMPLES:

# Method 1: X-API-Key header (recommended)
curl -H "X-API-Key: your-secret-api-key" http://localhost:8000/organizations/

# Method 2: Query parameter
curl "http://localhost:8000/organizations/?api_key=your-secret-api-key"

# Method 3: Authorization Bearer header
curl -H "Authorization: Bearer your-secret-api-key" http://localhost:8000/organizations/
""" 