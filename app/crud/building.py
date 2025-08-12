"""
CRUD operations for Building model.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
import math

from app.models.building import Building
from app.schemas.building import BuildingCreate, BuildingUpdate


class BuildingCRUD:
    """CRUD operations for Building model."""
    
    def create(self, db: Session, *, obj_in: BuildingCreate) -> Building:
        """Create a new building."""
        db_obj = Building(
            address=obj_in.address,
            latitude=obj_in.latitude,
            longitude=obj_in.longitude
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    def get(self, db: Session, id: int) -> Optional[Building]:
        """Get building by ID."""
        return db.query(Building).filter(Building.id == id).first()
    
    def get_multi(
        self, 
        db: Session, 
        *, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Building]:
        """Get multiple buildings with pagination."""
        return db.query(Building).offset(skip).limit(limit).all()
    
    def update(
        self, 
        db: Session, 
        *, 
        db_obj: Building, 
        obj_in: BuildingUpdate
    ) -> Building:
        """Update a building."""
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    def remove(self, db: Session, *, id: int) -> Building:
        """Delete a building."""
        obj = db.query(Building).get(id)
        db.delete(obj)
        db.commit()
        return obj
    
    def search_by_address(
        self, 
        db: Session, 
        *, 
        address_query: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Building]:
        """Search buildings by address (partial match)."""
        return (
            db.query(Building)
            .filter(Building.address.ilike(f"%{address_query}%"))
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_by_radius(
        self,
        db: Session,
        *,
        center_lat: float,
        center_lon: float,
        radius_km: float,
        skip: int = 0,
        limit: int = 100
    ) -> List[Building]:
        """Get buildings within a radius from a center point."""
        # Convert radius from kilometers to degrees (approximate)
        # 1 degree latitude ≈ 111 km
        # 1 degree longitude ≈ 111 km * cos(latitude)
        lat_range = radius_km / 111.0
        lon_range = radius_km / (111.0 * math.cos(math.radians(center_lat)))
        
        # Use Haversine formula for more accurate distance calculation
        # This is a simplified version using SQLAlchemy functions
        return (
            db.query(Building)
            .filter(
                and_(
                    Building.latitude >= center_lat - lat_range,
                    Building.latitude <= center_lat + lat_range,
                    Building.longitude >= center_lon - lon_range,
                    Building.longitude <= center_lon + lon_range
                )
            )
            .filter(
                # Rough distance filter using Pythagorean theorem
                # More accurate would be Haversine formula
                func.sqrt(
                    func.power(Building.latitude - center_lat, 2) +
                    func.power(
                        (Building.longitude - center_lon) * 
                        math.cos(math.radians(center_lat)), 2
                    )
                ) * 111.0 <= radius_km
            )
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_by_rectangular_area(
        self,
        db: Session,
        *,
        min_lat: float,
        max_lat: float,
        min_lon: float,
        max_lon: float,
        skip: int = 0,
        limit: int = 100
    ) -> List[Building]:
        """Get buildings within a rectangular area."""
        return (
            db.query(Building)
            .filter(
                and_(
                    Building.latitude >= min_lat,
                    Building.latitude <= max_lat,
                    Building.longitude >= min_lon,
                    Building.longitude <= max_lon
                )
            )
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def count(self, db: Session) -> int:
        """Count total buildings."""
        return db.query(Building).count()


# Create instance
building_crud = BuildingCRUD() 