# CRUD Operations Documentation

This package contains CRUD (Create, Read, Update, Delete) operations for all models in the organization directory API.

## Overview

The CRUD operations are implemented with the following features:
- Full CRUD operations for all models (Building, Activity, Organization)
- Geographic search functionality (radius and rectangular area)
- Activity tree traversal for hierarchical search
- Advanced search capabilities with multiple criteria
- Proper relationship handling and eager loading
- Input validation and error handling

## Modules

### `building.py` - BuildingCRUD
**Features:**
- Basic CRUD operations (create, read, update, delete)
- Address-based search with partial matching
- Geographic search by radius from a center point
- Geographic search within rectangular bounds
- Pagination support for all queries

**Key Methods:**
- `create()` - Create new building
- `get()` - Get building by ID
- `get_multi()` - Get multiple buildings with pagination
- `update()` - Update building
- `remove()` - Delete building
- `search_by_address()` - Search by address (partial match)
- `get_by_radius()` - Get buildings within radius
- `get_by_rectangular_area()` - Get buildings in rectangular area

### `activity.py` - ActivityCRUD
**Features:**
- Tree structure management (3-level maximum depth)
- Hierarchical search with descendant inclusion
- Level-based operations
- Circular reference prevention
- Automatic level calculation

**Key Methods:**
- `create()` - Create new activity with parent validation
- `get()` - Get activity by ID
- `update()` - Update activity with level recalculation
- `remove()` - Delete activity (moves children to parent)
- `get_children()` - Get direct children
- `get_descendants()` - Get all descendants (recursive)
- `get_activity_tree()` - Build complete tree structure
- `get_activity_with_descendants_ids()` - Get activity and descendant IDs
- `get_activities_for_hierarchical_search()` - Support hierarchical search

### `organization.py` - OrganizationCRUD
**Features:**
- Complex relationship management (buildings, activities, phones)
- Geographic search (inherits from building locations)
- Hierarchical activity search
- Multi-criteria advanced search
- Relationship validation and updates

**Key Methods:**
- `create()` - Create organization with relationships
- `get()` - Get organization with all relationships loaded
- `update()` - Update organization and relationships
- `remove()` - Delete organization
- `get_by_building()` - Get organizations by building
- `get_by_activity()` - Get organizations by activity (hierarchical)
- `search_by_name()` - Search by name (partial match)
- `search_by_phone()` - Search by phone number
- `search_by_location_radius()` - Geographic radius search
- `search_by_location_rectangle()` - Geographic rectangular search
- `advanced_search()` - Multi-criteria search

## Geographic Search Implementation

The geographic search uses an approximation method:
- 1 degree latitude ≈ 111 km
- 1 degree longitude ≈ 111 km × cos(latitude)
- Distance calculation uses simplified Pythagorean theorem for performance
- For production use, consider implementing proper Haversine formula

## Activity Tree Traversal

The activity tree supports:
- Maximum 3 levels of nesting
- Hierarchical search (parent searches include children)
- Automatic level calculation
- Circular reference prevention
- Tree structure building and visualization

## Usage Examples

```python
from app.db.database import SessionLocal
from app.crud.building import building_crud
from app.crud.activity import activity_crud
from app.crud.organization import organization_crud
from app.schemas.building import BuildingCreate

# Create a building
db = SessionLocal()
building_data = BuildingCreate(
    address="Moscow, Red Square 1",
    latitude=55.7539,
    longitude=37.6208
)
building = building_crud.create(db, obj_in=building_data)

# Search organizations by location
organizations = organization_crud.search_by_location_radius(
    db,
    center_lat=55.7539,
    center_lon=37.6208,
    radius_km=5.0
)

# Hierarchical activity search
food_orgs = organization_crud.get_by_activity(
    db,
    activity_id=food_activity_id,
    include_children=True  # Includes all sub-activities
)
```

## Verification

All CRUD operations have been tested and verified to work correctly with:
- ✅ Building CRUD operations
- ✅ Activity CRUD operations with tree structure
- ✅ Organization CRUD operations with relationships
- ✅ Geographic search functionality
- ✅ Hierarchical activity search
- ✅ Advanced multi-criteria search
- ✅ Proper error handling and validation

**Step 6 Status: ✅ COMPLETED** 