"""
Test configuration and fixtures for the organization directory API.
"""
import asyncio
import os
import pytest
from typing import Generator, AsyncGenerator
from fastapi.testclient import TestClient
from httpx import AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.database import get_db, Base
from app.core.config import settings
from app.models.building import Building
from app.models.activity import Activity
from app.models.organization import Organization, OrganizationPhone


# Test database URL - use in-memory SQLite for tests
TEST_DATABASE_URL = "sqlite:///:memory:"

# Create test engine
test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

# Create test session
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
def db_session() -> Generator:
    """Create a test database session."""
    Base.metadata.create_all(bind=test_engine)
    
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def test_client(db_session) -> Generator:
    """Create a test client with database dependency override."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as client:
        yield client
    
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
async def async_client(db_session) -> AsyncGenerator:
    """Create an async test client with database dependency override."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client
    
    app.dependency_overrides.clear()


@pytest.fixture
def valid_api_key() -> str:
    """Return a valid API key for testing."""
    return settings.api_key


@pytest.fixture
def invalid_api_key() -> str:
    """Return an invalid API key for testing."""
    return "invalid-api-key"


@pytest.fixture
def auth_headers(valid_api_key: str) -> dict:
    """Return authentication headers for API requests."""
    return {"X-API-Key": valid_api_key}


@pytest.fixture
def sample_building(db_session) -> Building:
    """Create a sample building for testing."""
    building = Building(
        address="Moscow, st. Lenina 1, office 3",
        latitude=55.7558,
        longitude=37.6173
    )
    db_session.add(building)
    db_session.commit()
    db_session.refresh(building)
    return building


@pytest.fixture
def sample_activities(db_session) -> list[Activity]:
    """Create sample activities with tree structure for testing."""
    # Level 1 activities
    food = Activity(name="Food", level=1)
    cars = Activity(name="Cars", level=1)
    
    db_session.add(food)
    db_session.add(cars)
    db_session.commit()
    
    # Level 2 activities
    meat = Activity(name="Meat products", parent_id=food.id, level=2)
    dairy = Activity(name="Dairy products", parent_id=food.id, level=2)
    trucks = Activity(name="Trucks", parent_id=cars.id, level=2)
    passenger = Activity(name="Passenger cars", parent_id=cars.id, level=2)
    
    db_session.add_all([meat, dairy, trucks, passenger])
    db_session.commit()
    
    # Level 3 activities
    beef = Activity(name="Beef", parent_id=meat.id, level=3)
    pork = Activity(name="Pork", parent_id=meat.id, level=3)
    milk = Activity(name="Milk", parent_id=dairy.id, level=3)
    
    db_session.add_all([beef, pork, milk])
    db_session.commit()
    
    return [food, cars, meat, dairy, trucks, passenger, beef, pork, milk]


@pytest.fixture
def sample_organization(db_session, sample_building, sample_activities) -> Organization:
    """Create a sample organization for testing."""
    organization = Organization(
        name='OOO "Roga i Kopyta"',
        building_id=sample_building.id
    )
    db_session.add(organization)
    db_session.commit()
    db_session.refresh(organization)
    
    # Add phone numbers
    phone1 = OrganizationPhone(
        organization_id=organization.id,
        phone_number="2-222-222"
    )
    phone2 = OrganizationPhone(
        organization_id=organization.id,
        phone_number="3-333-333"
    )
    db_session.add_all([phone1, phone2])
    
    # Add activities (Food and Meat products) using the many-to-many relationship
    food_activity = next(a for a in sample_activities if a.name == "Food")
    meat_activity = next(a for a in sample_activities if a.name == "Meat products")
    
    organization.activities.extend([food_activity, meat_activity])
    
    db_session.commit()
    db_session.refresh(organization)
    return organization


@pytest.fixture
def multiple_buildings(db_session) -> list[Building]:
    """Create multiple buildings for geographic testing."""
    buildings = [
        Building(
            address="Moscow, Red Square 1",
            latitude=55.7539,
            longitude=37.6208
        ),
        Building(
            address="Saint Petersburg, Nevsky Prospect 1",
            latitude=59.9311,
            longitude=30.3609
        ),
        Building(
            address="Kazan, Bauman Street 1",
            latitude=55.7887,
            longitude=49.1221
        ),
        Building(
            address="Novosibirsk, Lenin Square 1",
            latitude=55.0084,
            longitude=82.9357
        )
    ]
    
    for building in buildings:
        db_session.add(building)
    
    db_session.commit()
    
    for building in buildings:
        db_session.refresh(building)
    
    return buildings


@pytest.fixture
def multiple_organizations(db_session, multiple_buildings, sample_activities) -> list[Organization]:
    """Create multiple organizations for comprehensive testing."""
    organizations = []
    
    # Create organizations in different buildings with different activities
    org_data = [
        {
            "name": "Tech Corp Moscow",
            "building_idx": 0,
            "activities": ["Cars", "Passenger cars"]
        },
        {
            "name": "Food Factory SPB",
            "building_idx": 1,
            "activities": ["Food", "Dairy products", "Milk"]
        },
        {
            "name": "Auto Service Kazan",
            "building_idx": 2,
            "activities": ["Cars", "Trucks"]
        },
        {
            "name": "Meat Processing NSK",
            "building_idx": 3,
            "activities": ["Food", "Meat products", "Beef"]
        }
    ]
    
    for org_info in org_data:
        org = Organization(
            name=org_info["name"],
            building_id=multiple_buildings[org_info["building_idx"]].id
        )
        db_session.add(org)
        db_session.commit()
        db_session.refresh(org)
        
        # Add phone numbers
        phone = OrganizationPhone(
            organization_id=org.id,
            phone_number=f"8-800-{org.id:03d}-{org.id:02d}-{org.id:02d}"
        )
        db_session.add(phone)
        
        # Add activities using the many-to-many relationship
        activities_to_add = []
        for activity_name in org_info["activities"]:
            activity = next(a for a in sample_activities if a.name == activity_name)
            activities_to_add.append(activity)
        
        org.activities.extend(activities_to_add)
        organizations.append(org)
    
    db_session.commit()
    return organizations


@pytest.fixture
def api_base_url() -> str:
    """Return the base URL for API endpoints."""
    return "/api/v1"


# Pytest configuration
pytest_plugins = ["pytest_asyncio"] 