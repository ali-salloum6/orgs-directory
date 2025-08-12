"""
CRUD operations for Organization model with relationships and advanced search.
"""
from typing import List, Optional, Set
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func
import math

from app.models.organization import Organization, OrganizationPhone
from app.models.building import Building
from app.models.activity import Activity
from app.schemas.organization import OrganizationCreate, OrganizationUpdate
from app.crud.activity import activity_crud


class OrganizationCRUD:
    """CRUD operations for Organization model with relationships and advanced search."""
    
    def create(self, db: Session, *, obj_in: OrganizationCreate) -> Organization:
        """Create a new organization with phone numbers and activities."""
        # Validate building exists
        building = db.query(Building).filter(Building.id == obj_in.building_id).first()
        if not building:
            raise ValueError(f"Building with ID {obj_in.building_id} not found")
        
        # Validate activities exist (only if activity_ids is not empty)
        activities = []
        if obj_in.activity_ids:
            activities = db.query(Activity).filter(Activity.id.in_(obj_in.activity_ids)).all()
            if len(activities) != len(obj_in.activity_ids):
                found_ids = {activity.id for activity in activities}
                missing_ids = set(obj_in.activity_ids) - found_ids
                raise ValueError(f"Activities with IDs {missing_ids} not found")
        
        # Create organization
        db_obj = Organization(
            name=obj_in.name,
            building_id=obj_in.building_id
        )
        db.add(db_obj)
        db.flush()  # Flush to get the ID
        
        # Add phone numbers
        for phone_number in obj_in.phone_numbers:
            phone_obj = OrganizationPhone(
                organization_id=db_obj.id,
                phone_number=phone_number
            )
            db.add(phone_obj)
        
        # Add activities (if any)
        if activities:
            db_obj.activities = activities
        
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    def get(self, db: Session, id: int) -> Optional[Organization]:
        """Get organization by ID with all relationships loaded."""
        return (
            db.query(Organization)
            .options(
                joinedload(Organization.building),
                joinedload(Organization.phones),
                joinedload(Organization.activities)
            )
            .filter(Organization.id == id)
            .first()
        )
    
    def get_multi(
        self, 
        db: Session, 
        *, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Organization]:
        """Get multiple organizations with pagination and relationships."""
        return (
            db.query(Organization)
            .options(
                joinedload(Organization.building),
                joinedload(Organization.phones),
                joinedload(Organization.activities)
            )
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def update(
        self, 
        db: Session, 
        *, 
        db_obj: Organization, 
        obj_in: OrganizationUpdate
    ) -> Organization:
        """Update an organization."""
        update_data = obj_in.model_dump(exclude_unset=True, exclude={"phone_numbers", "activity_ids"})
        
        # Validate building if being updated
        if "building_id" in update_data:
            building = db.query(Building).filter(Building.id == update_data["building_id"]).first()
            if not building:
                raise ValueError(f"Building with ID {update_data['building_id']} not found")
        
        # Update basic fields
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        # Update phone numbers if provided
        if obj_in.phone_numbers is not None:
            # Remove existing phone numbers using a separate query to avoid session conflicts
            db.query(OrganizationPhone).filter(
                OrganizationPhone.organization_id == db_obj.id
            ).delete(synchronize_session=False)
            db.flush()  # Flush the deletions
            
            # Add new phone numbers
            for phone_number in obj_in.phone_numbers:
                phone_obj = OrganizationPhone(
                    organization_id=db_obj.id,
                    phone_number=phone_number
                )
                db.add(phone_obj)
        
        # Update activities if provided
        if obj_in.activity_ids is not None:
            activities = db.query(Activity).filter(Activity.id.in_(obj_in.activity_ids)).all()
            if len(activities) != len(obj_in.activity_ids):
                found_ids = {activity.id for activity in activities}
                missing_ids = set(obj_in.activity_ids) - found_ids
                raise ValueError(f"Activities with IDs {missing_ids} not found")
            
            db_obj.activities = activities
        
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    def remove(self, db: Session, *, id: int) -> Organization:
        """Delete an organization."""
        obj = db.query(Organization).get(id)
        if obj:
            db.delete(obj)
            db.commit()
        return obj
    
    def get_by_building(
        self, 
        db: Session, 
        *, 
        building_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Organization]:
        """Get organizations by building ID."""
        return (
            db.query(Organization)
            .options(
                joinedload(Organization.building),
                joinedload(Organization.phones),
                joinedload(Organization.activities)
            )
            .filter(Organization.building_id == building_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_by_activity(
        self, 
        db: Session, 
        *, 
        activity_id: int,
        include_children: bool = True,
        skip: int = 0,
        limit: int = 100
    ) -> List[Organization]:
        """Get organizations by activity ID, optionally including child activities."""
        if include_children:
            # Get activity and all its descendants
            activity_ids = activity_crud.get_activity_with_descendants_ids(db, activity_id)
        else:
            activity_ids = {activity_id}
        
        return (
            db.query(Organization)
            .options(
                joinedload(Organization.building),
                joinedload(Organization.phones),
                joinedload(Organization.activities)
            )
            .join(Organization.activities)
            .filter(Activity.id.in_(activity_ids))
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def search_by_name(self, db: Session, *, query: str, skip: int = 0, limit: int = 100) -> List[Organization]:
        """Search organizations by name with partial matching."""
        return (
            db.query(Organization)
            .options(
                joinedload(Organization.building),
                joinedload(Organization.phones),
                joinedload(Organization.activities)
            )
            .filter(Organization.name.ilike(f"%{query}%"))
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def search_by_phone(
        self, 
        db: Session, 
        *, 
        phone_query: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Organization]:
        """Search organizations by phone number (partial match)."""
        return (
            db.query(Organization)
            .options(
                joinedload(Organization.building),
                joinedload(Organization.phones),
                joinedload(Organization.activities)
            )
            .join(OrganizationPhone)
            .filter(OrganizationPhone.phone_number.ilike(f"%{phone_query}%"))
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def search_by_location_radius(
        self, 
        db: Session, 
        *, 
        latitude: float, 
        longitude: float, 
        radius_km: float,
        skip: int = 0,
        limit: int = 100
    ) -> List[Organization]:
        """Search organizations within a radius from a center point."""
        # Convert radius from kilometers to degrees (approximate)
        lat_range = radius_km / 111.0
        lon_range = radius_km / (111.0 * math.cos(math.radians(latitude)))
        
        return (
            db.query(Organization)
            .options(
                joinedload(Organization.building),
                joinedload(Organization.phones),
                joinedload(Organization.activities)
            )
            .join(Building)
            .filter(
                and_(
                    Building.latitude >= latitude - lat_range,
                    Building.latitude <= latitude + lat_range,
                    Building.longitude >= longitude - lon_range,
                    Building.longitude <= longitude + lon_range
                )
            )
            .filter(
                # Rough distance filter using Pythagorean theorem
                func.sqrt(
                    func.power(Building.latitude - latitude, 2) +
                    func.power(
                        (Building.longitude - longitude) * 
                        math.cos(math.radians(latitude)), 2
                    )
                ) * 111.0 <= radius_km
            )
            .offset(skip)
            .limit(limit)
            .all()
        )

    def search_by_location_bounds(
        self,
        db: Session,
        *,
        north_lat: float,
        south_lat: float,
        east_lon: float,
        west_lon: float,
        skip: int = 0,
        limit: int = 100
    ) -> List[Organization]:
        """Search organizations within rectangular bounds."""
        return (
            db.query(Organization)
            .options(
                joinedload(Organization.building),
                joinedload(Organization.phones),
                joinedload(Organization.activities)
            )
            .join(Building)
            .filter(
                and_(
                    Building.latitude >= south_lat,
                    Building.latitude <= north_lat,
                    Building.longitude >= west_lon,
                    Building.longitude <= east_lon
                )
            )
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points using Haversine formula."""
        # Convert latitude and longitude from degrees to radians
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Haversine formula
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        # Earth's radius in kilometers
        earth_radius_km = 6371.0
        
        return earth_radius_km * c
    
    def search_by_location_rectangle(
        self,
        db: Session,
        *,
        min_lat: float,
        max_lat: float,
        min_lon: float,
        max_lon: float,
        skip: int = 0,
        limit: int = 100
    ) -> List[Organization]:
        """Get organizations within a rectangular area."""
        return (
            db.query(Organization)
            .options(
                joinedload(Organization.building),
                joinedload(Organization.phones),
                joinedload(Organization.activities)
            )
            .join(Building)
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
    
    def search_by_multiple_activities(
        self, 
        db: Session, 
        *, 
        activity_ids: List[int],
        include_children: bool = True,
        skip: int = 0,
        limit: int = 100
    ) -> List[Organization]:
        """Search organizations that have any of the specified activities (hierarchical)."""
        if include_children:
            # Get all activity IDs including descendants
            all_activity_ids = activity_crud.get_activities_for_hierarchical_search(
                db, activity_ids
            )
        else:
            all_activity_ids = set(activity_ids)
        
        return (
            db.query(Organization)
            .options(
                joinedload(Organization.building),
                joinedload(Organization.phones),
                joinedload(Organization.activities)
            )
            .join(Organization.activities)
            .filter(Activity.id.in_(all_activity_ids))
            .offset(skip)
            .limit(limit)
            .distinct()
            .all()
        )
    
    def advanced_search(
        self,
        db: Session,
        *,
        name_query: Optional[str] = None,
        building_id: Optional[int] = None,
        activity_ids: Optional[List[int]] = None,
        phone_query: Optional[str] = None,
        center_lat: Optional[float] = None,
        center_lon: Optional[float] = None,
        radius_km: Optional[float] = None,
        min_lat: Optional[float] = None,
        max_lat: Optional[float] = None,
        min_lon: Optional[float] = None,
        max_lon: Optional[float] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Organization]:
        """Advanced search with multiple criteria."""
        query = (
            db.query(Organization)
            .options(
                joinedload(Organization.building),
                joinedload(Organization.phones),
                joinedload(Organization.activities)
            )
        )
        
        # Name filter
        if name_query:
            query = query.filter(Organization.name.ilike(f"%{name_query}%"))
        
        # Building filter
        if building_id:
            query = query.filter(Organization.building_id == building_id)
        
        # Activity filter (hierarchical)
        if activity_ids:
            all_activity_ids = activity_crud.get_activities_for_hierarchical_search(
                db, activity_ids
            )
            query = query.join(Organization.activities).filter(
                Activity.id.in_(all_activity_ids)
            )
        
        # Phone filter
        if phone_query:
            query = query.join(OrganizationPhone).filter(
                OrganizationPhone.phone_number.ilike(f"%{phone_query}%")
            )
        
        # Location filters
        if center_lat is not None and center_lon is not None and radius_km is not None:
            # Radius search
            lat_range = radius_km / 111.0
            lon_range = radius_km / (111.0 * math.cos(math.radians(center_lat)))
            
            query = query.join(Building).filter(
                and_(
                    Building.latitude >= center_lat - lat_range,
                    Building.latitude <= center_lat + lat_range,
                    Building.longitude >= center_lon - lon_range,
                    Building.longitude <= center_lon + lon_range
                )
            ).filter(
                func.sqrt(
                    func.power(Building.latitude - center_lat, 2) +
                    func.power(
                        (Building.longitude - center_lon) * 
                        math.cos(math.radians(center_lat)), 2
                    )
                ) * 111.0 <= radius_km
            )
        elif all(coord is not None for coord in [min_lat, max_lat, min_lon, max_lon]):
            # Rectangular search
            query = query.join(Building).filter(
                and_(
                    Building.latitude >= min_lat,
                    Building.latitude <= max_lat,
                    Building.longitude >= min_lon,
                    Building.longitude <= max_lon
                )
            )
        
        return query.offset(skip).limit(limit).distinct().all()
    
    def count(self, db: Session) -> int:
        """Count total number of organizations."""
        return db.query(Organization).count()
    
    def count_by_building(self, db: Session, building_id: int) -> int:
        """Count organizations by building."""
        return db.query(Organization).filter(Organization.building_id == building_id).count()
    
    def count_by_activity(
        self, 
        db: Session, 
        activity_id: int, 
        include_children: bool = True
    ) -> int:
        """Count organizations by activity (hierarchical)."""
        if include_children:
            activity_ids = activity_crud.get_activity_with_descendants_ids(db, activity_id)
        else:
            activity_ids = {activity_id}
        
        return (
            db.query(Organization)
            .join(Organization.activities)
            .filter(Activity.id.in_(activity_ids))
            .count()
        )

    def get_by_activity_tree(self, db: Session, *, activity_id: int, skip: int = 0, limit: int = 100) -> List[Organization]:
        """Get organizations by activity including all descendant activities."""
        return self.get_by_activity(db, activity_id=activity_id, include_children=True, skip=skip, limit=limit)


# Create instance
organization_crud = OrganizationCRUD() 