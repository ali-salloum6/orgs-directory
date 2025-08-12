"""
Main API router that includes all endpoint routers.
"""
from fastapi import APIRouter

from app.api.endpoints import buildings, activities, organizations

api_router = APIRouter()

# Include all endpoint routers with appropriate prefixes
api_router.include_router(
    buildings.router,
    prefix="/buildings"
)

api_router.include_router(
    activities.router,
    prefix="/activities"
)

api_router.include_router(
    organizations.router,
    prefix="/organizations"
) 