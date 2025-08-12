#!/usr/bin/env python3
"""
Test data population script for Organizations Directory API.

This script populates the database with realistic test data including:
- Buildings with real coordinates from Moscow and Saint Petersburg
- Activity tree with 3 levels maximum
- Diverse organizations with multiple phone numbers and activities
- Geographic distribution for testing location-based search
"""
import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from app.db.database import SessionLocal, engine
from app.models.building import Building
from app.models.activity import Activity
from app.models.organization import Organization, OrganizationPhone, organization_activities
from app.db.base import Base


def create_buildings(db: Session) -> dict:
    """Create sample buildings with real coordinates."""
    buildings_data = [
        # Moscow buildings
        {
            "address": "Moscow, Red Square 1",
            "latitude": 55.7539,
            "longitude": 37.6208
        },
        {
            "address": "Moscow, Tverskaya Street 15",
            "latitude": 55.7617,
            "longitude": 37.6128
        },
        {
            "address": "Moscow, Arbat Street 10",
            "latitude": 55.7520,
            "longitude": 37.5936
        },
        {
            "address": "Moscow, Leninsky Prospect 32/1",
            "latitude": 55.7067,
            "longitude": 37.5324
        },
        {
            "address": "Moscow, Kutuzovsky Prospect 45",
            "latitude": 55.7394,
            "longitude": 37.5275
        },
        {
            "address": "Moscow, Sokolnicheskaya Street 8",
            "latitude": 55.7887,
            "longitude": 37.6745
        },
        
        # Saint Petersburg buildings
        {
            "address": "Saint Petersburg, Nevsky Prospect 20",
            "latitude": 59.9342,
            "longitude": 30.3350
        },
        {
            "address": "Saint Petersburg, Palace Square 2",
            "latitude": 59.9387,
            "longitude": 30.3162
        },
        {
            "address": "Saint Petersburg, Vasilievsky Island 15",
            "latitude": 59.9434,
            "longitude": 30.2732
        },
        {
            "address": "Saint Petersburg, Petrogradsky District 25",
            "latitude": 59.9667,
            "longitude": 30.3110
        },
        
        # Other Russian cities for geographic diversity
        {
            "address": "Novosibirsk, Lenin Square 1",
            "latitude": 55.0415,
            "longitude": 82.9346
        },
        {
            "address": "Yekaterinburg, Malysheva Street 101",
            "latitude": 56.8431,
            "longitude": 60.6454
        },
        {
            "address": "Kazan, Bauman Street 48",
            "latitude": 55.7887,
            "longitude": 49.1221
        },
        {
            "address": "Sochi, Kurortny Prospect 75",
            "latitude": 43.6028,
            "longitude": 39.7342
        },
        {
            "address": "Vladivostok, Svetlanskaya Street 33",
            "latitude": 43.1056,
            "longitude": 131.8735
        }
    ]
    
    buildings = {}
    for idx, building_data in enumerate(buildings_data):
        building = Building(**building_data)
        db.add(building)
        db.flush()  # Get the ID
        buildings[f"building_{idx + 1}"] = building
    
    print(f"Created {len(buildings_data)} buildings")
    return buildings


def create_activities(db: Session) -> dict:
    """Create activity tree with 3 levels maximum."""
    activities = {}
    
    # Level 1 activities
    level1_activities = [
        "Food",
        "Cars", 
        "Services",
        "Technology",
        "Healthcare"
    ]
    
    for activity_name in level1_activities:
        activity = Activity(name=activity_name, level=1)
        db.add(activity)
        db.flush()
        activities[activity_name.lower()] = activity
    
    # Level 2 activities
    level2_data = {
        "food": ["Meat products", "Dairy products", "Bakery", "Beverages", "Seafood"],
        "cars": ["Trucks", "Passenger cars", "Motorcycles", "Electric vehicles"],
        "services": ["Consulting", "Legal services", "Accounting", "Cleaning", "Security"],
        "technology": ["Software development", "Hardware", "IT support", "Telecommunications"],
        "healthcare": ["Medical clinics", "Pharmacies", "Dental care", "Laboratory services"]
    }
    
    for parent_key, children in level2_data.items():
        parent = activities[parent_key]
        for child_name in children:
            activity = Activity(name=child_name, parent_id=parent.id, level=2)
            db.add(activity)
            db.flush()
            activities[child_name.lower().replace(" ", "_")] = activity
    
    # Level 3 activities (specific subcategories)
    level3_data = {
        "meat_products": ["Beef", "Pork", "Chicken", "Sausages"],
        "dairy_products": ["Milk", "Cheese", "Yogurt", "Butter"],
        "trucks": ["Heavy trucks", "Light trucks", "Delivery vans"],
        "passenger_cars": ["Sedans", "SUVs", "Hatchbacks", "Convertibles"],
        "software_development": ["Web development", "Mobile apps", "Enterprise software"],
        "medical_clinics": ["General practice", "Cardiology", "Pediatrics"]
    }
    
    for parent_key, children in level3_data.items():
        if parent_key in activities:
            parent = activities[parent_key]
            for child_name in children:
                activity = Activity(name=child_name, parent_id=parent.id, level=3)
                db.add(activity)
                db.flush()
                activities[child_name.lower().replace(" ", "_")] = activity
    
    print(f"Created {len(activities)} activities across 3 levels")
    return activities


def create_organizations(db: Session, buildings: dict, activities: dict) -> list:
    """Create diverse organizations with multiple phone numbers and activities."""
    
    # Convert buildings dict to list for easier access
    building_list = list(buildings.values())
    
    organizations_data = [
        {
            "name": "OOO Roga i Kopyta",
            "building": building_list[0],
            "phones": ["2-222-222", "3-333-333"],
            "activities": ["meat_products", "dairy_products"]
        },
        {
            "name": "Moscow Meat Factory",
            "building": building_list[1],
            "phones": ["8-923-666-13-13", "495-123-45-67"],
            "activities": ["meat_products", "beef", "pork"]
        },
        {
            "name": "DairyBest Ltd",
            "building": building_list[2],
            "phones": ["495-987-65-43"],
            "activities": ["dairy_products", "milk", "cheese"]
        },
        {
            "name": "AutoTech Solutions",
            "building": building_list[3],
            "phones": ["495-555-01-23", "8-800-123-45-67"],
            "activities": ["passenger_cars", "sedans", "software_development"]
        },
        {
            "name": "TruckMaster Co",
            "building": building_list[4],
            "phones": ["495-777-88-99"],
            "activities": ["trucks", "heavy_trucks", "delivery_vans"]
        },
        {
            "name": "HealthCare Plus",
            "building": building_list[5],
            "phones": ["495-111-22-33", "495-444-55-66"],
            "activities": ["medical_clinics", "general_practice", "cardiology"]
        },
        {
            "name": "SPB Tech Hub",
            "building": building_list[6],
            "phones": ["812-123-45-67"],
            "activities": ["software_development", "web_development", "mobile_apps"]
        },
        {
            "name": "Northern Consulting",
            "building": building_list[7],
            "phones": ["812-987-65-43", "8-921-555-77-99"],
            "activities": ["consulting", "legal_services"]
        },
        {
            "name": "Palace Bakery",
            "building": building_list[8],
            "phones": ["812-111-22-33"],
            "activities": ["bakery", "food"]
        },
        {
            "name": "Island Motors",
            "building": building_list[9],
            "phones": ["812-555-66-77"],
            "activities": ["passenger_cars", "electric_vehicles", "suvs"]
        },
        {
            "name": "Siberian Food Corp",
            "building": building_list[10],
            "phones": ["383-123-45-67", "383-987-65-43"],
            "activities": ["food", "meat_products", "dairy_products"]
        },
        {
            "name": "Ural Heavy Industries",
            "building": building_list[11],
            "phones": ["343-555-77-88"],
            "activities": ["trucks", "heavy_trucks", "hardware"]
        },
        {
            "name": "Volga IT Services",
            "building": building_list[12],
            "phones": ["843-111-22-33", "8-917-123-45-67"],
            "activities": ["it_support", "telecommunications", "enterprise_software"]
        },
        {
            "name": "Black Sea Seafood",
            "building": building_list[13],
            "phones": ["862-123-45-67"],
            "activities": ["seafood", "food"]
        },
        {
            "name": "Far East Logistics",
            "building": building_list[14],
            "phones": ["423-987-65-43", "8-914-555-77-99"],
            "activities": ["delivery_vans", "trucks", "services"]
        },
        {
            "name": "Capital Pharmacy Network",
            "building": building_list[0],  # Same building as first org
            "phones": ["495-342-7621", "495-333-44-55"],
            "activities": ["pharmacies", "healthcare"]
        },
        {
            "name": "Moscow Web Studio",
            "building": building_list[1],
            "phones": ["495-932-7884"],
            "activities": ["web_development", "software_development"]
        },
        {
            "name": "Premium Car Dealer",
            "building": building_list[2],
            "phones": ["495-773-6486", "8-925-123-45-67"],
            "activities": ["passenger_cars", "convertibles", "suvs"]
        },
        {
            "name": "Industrial Cleaning Ltd",
            "building": building_list[3],
            "phones": ["495-253-2677"],
            "activities": ["cleaning", "services"]
        },
        {
            "name": "Security Solutions Group",
            "building": building_list[4],
            "phones": ["495-732-8748", "8-800-732-7489"],
            "activities": ["security", "services", "consulting"]
        }
    ]
    
    organizations = []
    for org_data in organizations_data:
        # Create organization
        org = Organization(
            name=org_data["name"],
            building_id=org_data["building"].id
        )
        db.add(org)
        db.flush()  # Get the ID
        
        # Add phone numbers
        for phone in org_data["phones"]:
            phone_obj = OrganizationPhone(
                organization_id=org.id,
                phone_number=phone
            )
            db.add(phone_obj)
        
        # Add activities
        for activity_key in org_data["activities"]:
            if activity_key in activities:
                org.activities.append(activities[activity_key])
        
        organizations.append(org)
    
    print(f"Created {len(organizations)} organizations with phones and activities")
    return organizations


def populate_database():
    """Main function to populate the database with test data."""
    print("Starting database population...")
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_buildings = db.query(Building).count()
        existing_activities = db.query(Activity).count()
        existing_orgs = db.query(Organization).count()
        
        if existing_buildings > 0 or existing_activities > 0 or existing_orgs > 0:
            print(f"Database already contains data:")
            print(f"  Buildings: {existing_buildings}")
            print(f"  Activities: {existing_activities}")
            print(f"  Organizations: {existing_orgs}")
            
            response = input("Do you want to clear existing data and repopulate? (y/N): ")
            if response.lower() != 'y':
                print("Population cancelled.")
                return
            
            # Clear existing data in proper order to respect foreign key constraints
            print("Clearing existing data...")
            
            # First clear the junction table
            db.execute(organization_activities.delete())
            
            # Then clear dependent tables
            db.query(OrganizationPhone).delete()
            db.query(Organization).delete()
            db.query(Activity).delete()
            db.query(Building).delete()
            
            db.commit()
            print("Existing data cleared.")
        
        # Create test data
        print("\nCreating test data...")
        
        # Create buildings
        buildings = create_buildings(db)
        
        # Create activities
        activities = create_activities(db)
        
        # Create organizations
        organizations = create_organizations(db, buildings, activities)
        
        # Commit all changes
        db.commit()
        
        print("\n" + "="*50)
        print("DATABASE POPULATION COMPLETED SUCCESSFULLY!")
        print("="*50)
        
        # Display summary
        final_buildings = db.query(Building).count()
        final_activities = db.query(Activity).count()
        final_orgs = db.query(Organization).count()
        final_phones = db.query(OrganizationPhone).count()
        
        print(f"\nFinal database statistics:")
        print(f"  Buildings: {final_buildings}")
        print(f"  Activities: {final_activities}")
        print(f"  Organizations: {final_orgs}")
        print(f"  Phone numbers: {final_phones}")
        
        # Display some sample data for verification
        print(f"\nSample buildings:")
        sample_buildings = db.query(Building).limit(3).all()
        for building in sample_buildings:
            print(f"  - {building.address} ({building.latitude}, {building.longitude})")
        
        print(f"\nSample activity tree (Level 1):")
        level1_activities = db.query(Activity).filter(Activity.level == 1).all()
        for activity in level1_activities:
            print(f"  - {activity.name}")
            level2 = db.query(Activity).filter(Activity.parent_id == activity.id).limit(2).all()
            for child in level2:
                print(f"    └─ {child.name}")
        
        print(f"\nSample organizations:")
        sample_orgs = db.query(Organization).limit(3).all()
        for org in sample_orgs:
            phones = [p.phone_number for p in org.phones]
            activities_names = [a.name for a in org.activities]
            print(f"  - {org.name}")
            print(f"    Building: {org.building.address}")
            print(f"    Phones: {', '.join(phones)}")
            print(f"    Activities: {', '.join(activities_names)}")
        
        print(f"\nTest data population completed! You can now test the API endpoints.")
        
    except Exception as e:
        print(f"Error during population: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    populate_database() 