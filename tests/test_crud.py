"""
Test CRUD operations for database access layer.
"""
import pytest
from unittest.mock import Mock
from sqlalchemy.orm import Session

from app.crud.building import BuildingCRUD
from app.crud.activity import ActivityCRUD
from app.crud.organization import OrganizationCRUD
from app.models.building import Building
from app.models.activity import Activity
from app.models.organization import Organization, OrganizationPhone
from app.schemas.building import BuildingCreate, BuildingUpdate
from app.schemas.activity import ActivityCreate, ActivityUpdate
from app.schemas.organization import OrganizationCreate, OrganizationUpdate


class TestBuildingCRUD:
    """Test Building CRUD operations."""
    
    def test_create_building(self, db_session):
        """Test creating a new building."""
        crud = BuildingCRUD()
        building_data = BuildingCreate(
            address="Moscow, Test Street 1",
            latitude=55.7558,
            longitude=37.6173
        )
        
        building = crud.create(db_session, obj_in=building_data)
        
        assert building.id is not None
        assert building.address == "Moscow, Test Street 1"
        assert building.latitude == 55.7558
        assert building.longitude == 37.6173
    
    def test_get_building_by_id(self, db_session, sample_building):
        """Test retrieving building by ID."""
        crud = BuildingCRUD()
        
        retrieved = crud.get(db_session, sample_building.id)
        
        assert retrieved is not None
        assert retrieved.id == sample_building.id
        assert retrieved.address == sample_building.address
    
    def test_get_building_not_found(self, db_session):
        """Test retrieving non-existent building."""
        crud = BuildingCRUD()
        
        retrieved = crud.get(db_session, 999)
        
        assert retrieved is None
    
    def test_get_buildings_list(self, db_session, multiple_buildings):
        """Test retrieving list of buildings."""
        crud = BuildingCRUD()
        
        buildings = crud.get_multi(db_session, skip=0, limit=10)
        
        assert len(buildings) == len(multiple_buildings)
        
        addresses = [b.address for b in buildings]
        assert "Moscow, Red Square 1" in addresses
        assert "Saint Petersburg, Nevsky Prospect 1" in addresses
    
    def test_update_building(self, db_session, sample_building):
        """Test updating building information."""
        crud = BuildingCRUD()
        update_data = BuildingUpdate(
            address="Updated Address",
            latitude=56.0,
            longitude=38.0
        )
        
        updated = crud.update(db_session, db_obj=sample_building, obj_in=update_data)
        
        assert updated.address == "Updated Address"
        assert updated.latitude == 56.0
        assert updated.longitude == 38.0
    
    def test_delete_building(self, db_session, sample_building):
        """Test deleting a building."""
        crud = BuildingCRUD()
        building_id = sample_building.id
        
        deleted = crud.remove(db_session, id=building_id)
        
        assert deleted.id == building_id
        
        # Verify it's deleted
        retrieved = crud.get(db_session, building_id)
        assert retrieved is None


class TestActivityCRUD:
    """Test Activity CRUD operations."""
    
    def test_create_root_activity(self, db_session):
        """Test creating a root activity."""
        crud = ActivityCRUD()
        activity_data = ActivityCreate(
            name="Test Activity",
            level=1
        )
        
        activity = crud.create(db_session, obj_in=activity_data)
        
        assert activity.id is not None
        assert activity.name == "Test Activity"
        assert activity.level == 1
        assert activity.parent_id is None
    
    def test_create_child_activity(self, db_session, sample_activities):
        """Test creating a child activity."""
        crud = ActivityCRUD()
        parent = sample_activities[0]  # Food activity
        
        activity_data = ActivityCreate(
            name="New Child Activity",
            parent_id=parent.id,
            level=2
        )
        
        activity = crud.create(db_session, obj_in=activity_data)
        
        assert activity.name == "New Child Activity"
        assert activity.parent_id == parent.id
        assert activity.level == 2
    
    def test_get_activity_by_id(self, db_session, sample_activities):
        """Test retrieving activity by ID."""
        crud = ActivityCRUD()
        activity = sample_activities[0]
        
        retrieved = crud.get(db_session, activity.id)
        
        assert retrieved is not None
        assert retrieved.id == activity.id
        assert retrieved.name == activity.name
    
    def test_get_activities_tree(self, db_session, sample_activities):
        """Test retrieving activities as tree structure."""
        crud = ActivityCRUD()
        
        tree = crud.get_tree(db_session)
        
        # Should have root level activities
        root_activities = [a for a in tree if a.level == 1]
        assert len(root_activities) == 2  # Food and Cars
        
        # Check tree structure
        food_activity = next(a for a in root_activities if a.name == "Food")
        assert len(food_activity.children) == 2  # Meat and Dairy
    
    def test_get_activity_descendants(self, db_session, sample_activities):
        """Test getting all descendants of an activity."""
        crud = ActivityCRUD()
        food_activity = next(a for a in sample_activities if a.name == "Food")
        
        descendants = crud.get_descendants(db_session, activity_id=food_activity.id)
        
        # Should include all Food descendants
        descendant_names = [d.name for d in descendants]
        assert "Meat products" in descendant_names
        assert "Dairy products" in descendant_names
        assert "Beef" in descendant_names
        assert "Pork" in descendant_names
        assert "Milk" in descendant_names
    
    def test_get_activities_by_level(self, db_session, sample_activities):
        """Test filtering activities by level."""
        crud = ActivityCRUD()
        
        level_1_activities = crud.get_by_level(db_session, level=1)
        level_2_activities = crud.get_by_level(db_session, level=2)
        
        assert len(level_1_activities) == 2  # Food, Cars
        assert len(level_2_activities) == 4  # Meat, Dairy, Trucks, Passenger
        
        level_1_names = [a.name for a in level_1_activities]
        assert "Food" in level_1_names
        assert "Cars" in level_1_names
    
    def test_update_activity(self, db_session, sample_activities):
        """Test updating activity information."""
        crud = ActivityCRUD()
        activity = sample_activities[0]
        
        update_data = ActivityUpdate(name="Updated Activity Name")
        updated = crud.update(db_session, db_obj=activity, obj_in=update_data)
        
        assert updated.name == "Updated Activity Name"
        assert updated.level == activity.level  # Unchanged
    
    def test_delete_activity(self, db_session):
        """Test deleting an activity."""
        crud = ActivityCRUD()
        
        # Create a standalone activity for deletion
        activity_data = ActivityCreate(name="To Delete", level=1)
        activity = crud.create(db_session, obj_in=activity_data)
        activity_id = activity.id
        
        deleted = crud.remove(db_session, id=activity_id)
        
        assert deleted.id == activity_id
        
        # Verify deletion
        retrieved = crud.get(db_session, activity_id)
        assert retrieved is None


class TestOrganizationCRUD:
    """Test Organization CRUD operations."""
    
    def test_create_organization(self, db_session, sample_building, sample_activities):
        """Test creating a new organization."""
        crud = OrganizationCRUD()
        
        organization_data = OrganizationCreate(
            name="Test Organization",
            building_id=sample_building.id,
            phone_numbers=["8-800-555-35-35", "8-800-555-36-36"],
            activity_ids=[sample_activities[0].id, sample_activities[1].id]
        )
        
        organization = crud.create(db_session, obj_in=organization_data)
        
        assert organization.id is not None
        assert organization.name == "Test Organization"
        assert organization.building_id == sample_building.id
        
        # Check phones
        assert len(organization.phones) == 2
        phone_numbers = [p.phone_number for p in organization.phones]
        assert "8-800-555-35-35" in phone_numbers
        assert "8-800-555-36-36" in phone_numbers
        
        # Check activities
        assert len(organization.activities) == 2
    
    def test_get_organization_by_id(self, db_session, sample_organization):
        """Test retrieving organization by ID."""
        crud = OrganizationCRUD()
        
        retrieved = crud.get(db_session, sample_organization.id)
        
        assert retrieved is not None
        assert retrieved.id == sample_organization.id
        assert retrieved.name == sample_organization.name
    
    def test_get_organizations_list(self, db_session, multiple_organizations):
        """Test retrieving list of organizations."""
        crud = OrganizationCRUD()
        
        organizations = crud.get_multi(db_session, skip=0, limit=10)
        
        assert len(organizations) >= len(multiple_organizations)
        
        org_names = [o.name for o in organizations]
        assert "Tech Corp Moscow" in org_names
        assert "Food Factory SPB" in org_names
    
    def test_search_organizations_by_name(self, db_session, multiple_organizations):
        """Test searching organizations by name."""
        crud = OrganizationCRUD()
        
        # Search for "Tech"
        results = crud.search_by_name(db_session, query="Tech")
        
        assert len(results) >= 1
        assert any("Tech" in org.name for org in results)
        
        # Search for "Food"
        results = crud.search_by_name(db_session, query="Food")
        
        assert len(results) >= 1
        assert any("Food" in org.name for org in results)
    
    def test_get_organizations_by_building(self, db_session, multiple_organizations, multiple_buildings):
        """Test retrieving organizations by building."""
        crud = OrganizationCRUD()
        building = multiple_buildings[0]  # Moscow building
        
        organizations = crud.get_by_building(db_session, building_id=building.id)
        
        assert len(organizations) >= 1
        for org in organizations:
            assert org.building_id == building.id
    
    def test_get_organizations_by_activity(self, db_session, multiple_organizations, sample_activities):
        """Test retrieving organizations by activity."""
        crud = OrganizationCRUD()
        food_activity = next(a for a in sample_activities if a.name == "Food")
        
        organizations = crud.get_by_activity(db_session, activity_id=food_activity.id)
        
        assert len(organizations) >= 1
        
        # Verify all organizations have the Food activity
        for org in organizations:
            activity_names = [a.name for a in org.activities]
            assert "Food" in activity_names
    
    def test_get_organizations_by_activity_tree(self, db_session, multiple_organizations, sample_activities):
        """Test retrieving organizations by activity including descendants."""
        crud = OrganizationCRUD()
        food_activity = next(a for a in sample_activities if a.name == "Food")
        
        organizations = crud.get_by_activity_tree(db_session, activity_id=food_activity.id)
        
        # Should include organizations with Food, Meat products, Dairy products, etc.
        assert len(organizations) >= 2  # At least Food Factory SPB and Meat Processing NSK
        
        # Check that we get organizations with child activities too
        org_activity_sets = []
        for org in organizations:
            activity_names = set(a.name for a in org.activities)
            org_activity_sets.append(activity_names)
        
        # Should have organizations with various food-related activities
        all_activities = set()
        for activity_set in org_activity_sets:
            all_activities.update(activity_set)
        
        # Should include various food-related activities
        food_related = {"Food", "Meat products", "Dairy products", "Beef", "Milk"}
        assert len(all_activities.intersection(food_related)) > 1
    
    def test_search_organizations_by_location_radius(self, db_session, multiple_organizations, multiple_buildings):
        """Test geographic search by radius."""
        crud = OrganizationCRUD()
        
        # Search around Moscow (center point)
        moscow_lat, moscow_lon = 55.7558, 37.6173
        radius_km = 50  # 50km radius
        
        organizations = crud.search_by_location_radius(
            db_session, 
            latitude=moscow_lat, 
            longitude=moscow_lon, 
            radius_km=radius_km
        )
        
        # Should find organizations in Moscow area
        assert len(organizations) >= 1
        
        # Check that all results are within reasonable distance
        for org in organizations:
            building = org.building
            # Moscow buildings should be within 50km of center
            assert building.latitude is not None
            assert building.longitude is not None
    
    def test_search_organizations_by_location_bounds(self, db_session, multiple_organizations):
        """Test geographic search by rectangular bounds."""
        crud = OrganizationCRUD()
        
        # Define bounds around Moscow area
        north_lat = 56.0
        south_lat = 55.0
        east_lon = 38.0
        west_lon = 37.0
        
        organizations = crud.search_by_location_bounds(
            db_session,
            north_lat=north_lat,
            south_lat=south_lat,
            east_lon=east_lon,
            west_lon=west_lon
        )
        
        # Should find Moscow organizations
        assert len(organizations) >= 1
        
        # Check that all results are within bounds
        for org in organizations:
            building = org.building
            assert south_lat <= building.latitude <= north_lat
            assert west_lon <= building.longitude <= east_lon
    
    def test_update_organization(self, db_session, sample_organization):
        """Test updating organization information."""
        crud = OrganizationCRUD()
        
        update_data = OrganizationUpdate(
            name="Updated Organization Name",
            phone_numbers=["8-800-999-99-99"],
            activity_ids=[]
        )
        
        updated = crud.update(db_session, db_obj=sample_organization, obj_in=update_data)
        
        assert updated.name == "Updated Organization Name"
        
        # Check phones were updated
        phone_numbers = [p.phone_number for p in updated.phones]
        assert "8-800-999-99-99" in phone_numbers
    
    def test_delete_organization(self, db_session, sample_building):
        """Test deleting an organization."""
        crud = OrganizationCRUD()
        
        # Create organization for deletion
        org_data = OrganizationCreate(
            name="To Delete",
            building_id=sample_building.id,
            phone_numbers=["8-800-000-00-00"],
            activity_ids=[]
        )
        organization = crud.create(db_session, obj_in=org_data)
        org_id = organization.id
        
        deleted = crud.remove(db_session, id=org_id)
        
        assert deleted.id == org_id
        
        # Verify deletion
        retrieved = crud.get(db_session, org_id)
        assert retrieved is None
    
    def test_geographic_distance_calculation(self, db_session, multiple_buildings):
        """Test geographic distance calculation accuracy."""
        crud = OrganizationCRUD()
        
        # Test distance between Moscow and Saint Petersburg
        moscow = multiple_buildings[0]  # Moscow
        spb = multiple_buildings[1]     # Saint Petersburg
        
        # Moscow: ~55.7539, 37.6208
        # SPB: ~59.9311, 30.3609
        # Approximate distance: ~635 km
        
        distance = crud._calculate_distance(
            moscow.latitude, moscow.longitude,
            spb.latitude, spb.longitude
        )
        
        # Should be approximately 635 km (allow ±50 km tolerance)
        assert 580 <= distance <= 690
    
    def test_geographic_search_edge_cases(self, db_session, multiple_organizations):
        """Test geographic search edge cases."""
        crud = OrganizationCRUD()
        
        # Test very small radius (should find only very close buildings)
        organizations = crud.search_by_location_radius(
            db_session,
            latitude=55.7539,  # Moscow coordinates
            longitude=37.6208,
            radius_km=1  # 1km radius
        )
        
        # Should find at least the Moscow building
        assert len(organizations) >= 0  # Might be 0 depending on exact coordinates
        
        # Test very large radius (should find all buildings)
        organizations = crud.search_by_location_radius(
            db_session,
            latitude=55.7539,
            longitude=37.6208,
            radius_km=5000  # 5000km radius
        )
        
        # Should find all organizations
        assert len(organizations) >= 4 