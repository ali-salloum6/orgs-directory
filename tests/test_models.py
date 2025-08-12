"""
Test database models for validation and relationships.
"""
import pytest
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from app.models.building import Building
from app.models.activity import Activity
from app.models.organization import Organization, OrganizationPhone


class TestBuildingModel:
    """Test Building model validation and functionality."""
    
    def test_create_building_valid(self, db_session):
        """Test creating a valid building."""
        building = Building(
            address="Moscow, Red Square 1",
            latitude=55.7539,
            longitude=37.6208
        )
        
        db_session.add(building)
        db_session.commit()
        
        assert building.id is not None
        assert building.address == "Moscow, Red Square 1"
        assert building.latitude == 55.7539
        assert building.longitude == 37.6208
        assert isinstance(building.created_at, datetime)
    
    def test_building_address_required(self, db_session):
        """Test that building address is required."""
        building = Building(
            latitude=55.7539,
            longitude=37.6208
        )
        
        db_session.add(building)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_building_coordinates_required(self, db_session):
        """Test that latitude and longitude are required."""
        building = Building(address="Moscow, Red Square 1")
        
        db_session.add(building)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_building_repr(self, db_session):
        """Test building string representation."""
        building = Building(
            address="Moscow, Red Square 1",
            latitude=55.7539,
            longitude=37.6208
        )
        
        db_session.add(building)
        db_session.commit()
        
        expected = f"<Building(id={building.id}, address='Moscow, Red Square 1')>"
        assert repr(building) == expected
    
    def test_building_organizations_relationship(self, db_session):
        """Test relationship with organizations."""
        building = Building(
            address="Moscow, Red Square 1",
            latitude=55.7539,
            longitude=37.6208
        )
        
        db_session.add(building)
        db_session.commit()
        
        # Initially no organizations
        assert len(building.organizations) == 0
        
        # Add organization
        org = Organization(
            name="Test Organization",
            building_id=building.id
        )
        db_session.add(org)
        db_session.commit()
        
        # Refresh and check relationship
        db_session.refresh(building)
        assert len(building.organizations) == 1
        assert building.organizations[0].name == "Test Organization"


class TestActivityModel:
    """Test Activity model validation and tree structure."""
    
    def test_create_root_activity(self, db_session):
        """Test creating a root level activity."""
        activity = Activity(name="Food", level=1)
        
        db_session.add(activity)
        db_session.commit()
        
        assert activity.id is not None
        assert activity.name == "Food"
        assert activity.level == 1
        assert activity.parent_id is None
        assert isinstance(activity.created_at, datetime)
    
    def test_create_child_activity(self, db_session):
        """Test creating a child activity."""
        # Create parent
        parent = Activity(name="Food", level=1)
        db_session.add(parent)
        db_session.commit()
        
        # Create child
        child = Activity(name="Meat products", parent_id=parent.id, level=2)
        db_session.add(child)
        db_session.commit()
        
        assert child.parent_id == parent.id
        assert child.level == 2
    
    def test_activity_name_required(self, db_session):
        """Test that activity name is required."""
        activity = Activity(level=1)
        
        db_session.add(activity)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_activity_level_default(self, db_session):
        """Test that activity level has a default value."""
        activity = Activity(name="Food")
        
        db_session.add(activity)
        db_session.commit()
        
        # Should use default level of 1
        assert activity.level == 1
    
    def test_activity_level_constraint(self, db_session):
        """Test that activity level is constrained to 1-3."""
        # Test invalid level (0)
        activity_invalid = Activity(name="Food", level=0)
        db_session.add(activity_invalid)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
        
        # Rollback and test level 4
        db_session.rollback()
        
        activity_invalid2 = Activity(name="Food", level=4)
        db_session.add(activity_invalid2)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_activity_parent_relationship(self, db_session):
        """Test parent-child relationships."""
        # Create parent
        parent = Activity(name="Food", level=1)
        db_session.add(parent)
        db_session.commit()
        
        # Create children
        child1 = Activity(name="Meat products", parent_id=parent.id, level=2)
        child2 = Activity(name="Dairy products", parent_id=parent.id, level=2)
        
        db_session.add_all([child1, child2])
        db_session.commit()
        
        # Test relationships
        db_session.refresh(parent)
        assert len(parent.children) == 2
        assert child1.parent == parent
        assert child2.parent == parent
        
        child_names = [child.name for child in parent.children]
        assert "Meat products" in child_names
        assert "Dairy products" in child_names
    
    def test_activity_repr(self, db_session):
        """Test activity string representation."""
        activity = Activity(name="Food", level=1)
        
        db_session.add(activity)
        db_session.commit()
        
        expected = f"<Activity(id={activity.id}, name='Food', level=1)>"
        assert repr(activity) == expected
    
    def test_activity_tree_depth(self, db_session):
        """Test creating multi-level activity tree."""
        # Level 1
        food = Activity(name="Food", level=1)
        db_session.add(food)
        db_session.commit()
        
        # Level 2
        meat = Activity(name="Meat products", parent_id=food.id, level=2)
        db_session.add(meat)
        db_session.commit()
        
        # Level 3
        beef = Activity(name="Beef", parent_id=meat.id, level=3)
        db_session.add(beef)
        db_session.commit()
        
        # Verify hierarchy
        assert beef.parent == meat
        assert meat.parent == food
        assert food.parent is None
        
        # Verify levels
        assert food.level == 1
        assert meat.level == 2
        assert beef.level == 3


class TestOrganizationModel:
    """Test Organization model and related models."""
    
    def test_create_organization(self, db_session, sample_building):
        """Test creating a valid organization."""
        org = Organization(
            name='OOO "Test Company"',
            building_id=sample_building.id
        )
        
        db_session.add(org)
        db_session.commit()
        
        assert org.id is not None
        assert org.name == 'OOO "Test Company"'
        assert org.building_id == sample_building.id
        assert isinstance(org.created_at, datetime)
    
    def test_organization_name_required(self, db_session, sample_building):
        """Test that organization name is required."""
        org = Organization(building_id=sample_building.id)
        
        db_session.add(org)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_organization_building_required(self, db_session):
        """Test that organization must have a building."""
        org = Organization(name="Test Company")
        
        db_session.add(org)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_organization_building_relationship(self, db_session, sample_building):
        """Test organization-building relationship."""
        org = Organization(
            name="Test Company",
            building_id=sample_building.id
        )
        
        db_session.add(org)
        db_session.commit()
        
        assert org.building == sample_building
        assert org in sample_building.organizations
    
    def test_organization_repr(self, db_session, sample_building):
        """Test organization string representation."""
        org = Organization(
            name="Test Company",
            building_id=sample_building.id
        )
        
        db_session.add(org)
        db_session.commit()
        
        expected = f"<Organization(id={org.id}, name='Test Company')>"
        assert repr(org) == expected


class TestOrganizationPhoneModel:
    """Test OrganizationPhone model."""
    
    def test_create_organization_phone(self, db_session, sample_organization):
        """Test creating organization phone."""
        phone = OrganizationPhone(
            organization_id=sample_organization.id,
            phone_number="8-800-555-35-35"
        )
        
        db_session.add(phone)
        db_session.commit()
        
        assert phone.id is not None
        assert phone.organization_id == sample_organization.id
        assert phone.phone_number == "8-800-555-35-35"
    
    def test_phone_organization_required(self, db_session):
        """Test that phone must belong to organization."""
        phone = OrganizationPhone(phone_number="8-800-555-35-35")
        
        db_session.add(phone)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_phone_number_required(self, db_session, sample_organization):
        """Test that phone number is required."""
        phone = OrganizationPhone(organization_id=sample_organization.id)
        
        db_session.add(phone)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_organization_phones_relationship(self, db_session, sample_organization):
        """Test organization-phones relationship."""
        phone1 = OrganizationPhone(
            organization_id=sample_organization.id,
            phone_number="8-800-555-35-35"
        )
        phone2 = OrganizationPhone(
            organization_id=sample_organization.id,
            phone_number="8-800-555-36-36"
        )
        
        db_session.add_all([phone1, phone2])
        db_session.commit()
        
        db_session.refresh(sample_organization)
        assert len(sample_organization.phones) >= 2
        
        phone_numbers = [phone.phone_number for phone in sample_organization.phones]
        assert "8-800-555-35-35" in phone_numbers
        assert "8-800-555-36-36" in phone_numbers


class TestOrganizationActivityRelationship:
    """Test Organization-Activity many-to-many relationship."""
    
    def test_organization_activities_relationship(self, db_session, sample_building, sample_activities):
        """Test organization-activities many-to-many relationship."""
        # Create a fresh organization without existing activities
        org = Organization(
            name="Test Org for Activities",
            building_id=sample_building.id
        )
        db_session.add(org)
        db_session.commit()
        
        food_activity = next(a for a in sample_activities if a.name == "Food")
        cars_activity = next(a for a in sample_activities if a.name == "Cars")
        
        # Add activities to organization using the relationship
        org.activities.extend([food_activity, cars_activity])
        db_session.commit()
        
        # Refresh and check relationships
        db_session.refresh(org)
        
        # Check that organization has activities
        activity_names = [activity.name for activity in org.activities]
        assert "Food" in activity_names
        assert "Cars" in activity_names
    
    def test_activity_organizations_relationship(self, db_session, sample_activities, sample_building):
        """Test activity-organizations relationship."""
        activity = sample_activities[0]  # Food activity
        
        # Create multiple organizations with the same activity
        org1 = Organization(name="Company 1", building_id=sample_building.id)
        org2 = Organization(name="Company 2", building_id=sample_building.id)
        
        db_session.add_all([org1, org2])
        db_session.commit()
        
        # Link both organizations to the activity using the relationship
        activity.organizations.extend([org1, org2])
        db_session.commit()
        
        # Check that activity has multiple organizations
        db_session.refresh(activity)
        org_names = [org.name for org in activity.organizations]
        assert "Company 1" in org_names
        assert "Company 2" in org_names
    
    def test_remove_activity_from_organization(self, db_session, sample_building, sample_activities):
        """Test removing activity from organization."""
        # Create a fresh organization
        org = Organization(
            name="Test Org for Removal",
            building_id=sample_building.id
        )
        db_session.add(org)
        db_session.commit()
        
        food_activity = next(a for a in sample_activities if a.name == "Food")
        
        # Add activity
        org.activities.append(food_activity)
        db_session.commit()
        
        # Verify it's added
        assert food_activity in org.activities
        
        # Remove activity
        org.activities.remove(food_activity)
        db_session.commit()
        
        # Verify it's removed
        db_session.refresh(org)
        assert food_activity not in org.activities
    
    def test_clear_all_activities_from_organization(self, db_session, sample_building, sample_activities):
        """Test clearing all activities from an organization."""
        # Create a fresh organization
        org = Organization(
            name="Test Org for Clearing",
            building_id=sample_building.id
        )
        db_session.add(org)
        db_session.commit()
        
        # Add multiple activities
        activities_to_add = sample_activities[:3]  # First 3 activities
        org.activities.extend(activities_to_add)
        db_session.commit()
        
        # Verify they're added
        assert len(org.activities) == 3
        
        # Clear all activities
        org.activities.clear()
        db_session.commit()
        
        # Verify they're cleared
        db_session.refresh(org)
        assert len(org.activities) == 0
    
    def test_prevent_duplicate_activity_assignment(self, db_session, sample_building, sample_activities):
        """Test that the same activity cannot be assigned twice to an organization."""
        # Create a fresh organization
        org = Organization(
            name="Test Org for Duplicates",
            building_id=sample_building.id
        )
        db_session.add(org)
        db_session.commit()
        
        food_activity = next(a for a in sample_activities if a.name == "Food")
        
        # Add activity once
        org.activities.append(food_activity)
        db_session.commit()
        
        # Try to add the same activity again
        org.activities.append(food_activity)
        
        with pytest.raises(IntegrityError):
            db_session.commit() 