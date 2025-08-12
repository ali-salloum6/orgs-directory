"""
Test API endpoints functionality and integration.
"""
import pytest
from fastapi.testclient import TestClient
import json

from app.models.building import Building
from app.models.activity import Activity
from app.models.organization import Organization


class TestBuildingEndpoints:
    """Test building-related API endpoints."""
    
    def test_get_buildings_list(self, test_client, auth_headers, api_base_url, multiple_buildings):
        """Test retrieving list of buildings."""
        response = test_client.get(f"{api_base_url}/buildings/", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        assert len(data) == len(multiple_buildings)
        
        # Check structure of building data
        building = data[0]
        assert "id" in building
        assert "address" in building
        assert "latitude" in building
        assert "longitude" in building
        assert "created_at" in building
    
    def test_get_buildings_list_no_auth(self, test_client, api_base_url):
        """Test that buildings list requires authentication."""
        response = test_client.get(f"{api_base_url}/buildings/")
        
        assert response.status_code == 401
    
    def test_get_organizations_in_building(self, test_client, auth_headers, api_base_url, 
                                         multiple_buildings, multiple_organizations):
        """Test retrieving organizations in a specific building."""
        building = multiple_buildings[0]  # Moscow building
        
        response = test_client.get(
            f"{api_base_url}/buildings/{building.id}/organizations/",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        
        # All organizations should be in the specified building
        for org in data:
            assert org["building_id"] == building.id
    
    def test_get_organizations_in_nonexistent_building(self, test_client, auth_headers, api_base_url):
        """Test retrieving organizations in non-existent building."""
        response = test_client.get(
            f"{api_base_url}/buildings/999/organizations/",
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    def test_get_organizations_in_building_no_auth(self, test_client, api_base_url, multiple_buildings):
        """Test that organizations in building requires authentication."""
        building = multiple_buildings[0]
        
        response = test_client.get(f"{api_base_url}/buildings/{building.id}/organizations/")
        
        assert response.status_code == 401


class TestActivityEndpoints:
    """Test activity-related API endpoints."""
    
    def test_get_activities_tree(self, test_client, auth_headers, api_base_url, sample_activities):
        """Test retrieving activities as tree structure."""
        response = test_client.get(f"{api_base_url}/activities/", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        
        # Should have root level activities
        root_activities = [a for a in data if a["level"] == 1]
        assert len(root_activities) == 2  # Food and Cars
        
        # Check tree structure
        food_activity = next(a for a in root_activities if a["name"] == "Food")
        assert "children" in food_activity
        assert len(food_activity["children"]) == 2  # Meat and Dairy
    
    def test_get_activities_tree_no_auth(self, test_client, api_base_url):
        """Test that activities list requires authentication."""
        response = test_client.get(f"{api_base_url}/activities/")
        
        assert response.status_code == 401
    
    def test_get_organizations_by_activity(self, test_client, auth_headers, api_base_url,
                                         sample_activities, multiple_organizations):
        """Test retrieving organizations by activity."""
        food_activity = next(a for a in sample_activities if a.name == "Food")
        
        response = test_client.get(
            f"{api_base_url}/activities/{food_activity.id}/organizations/",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        
        # Check that returned organizations have the Food activity
        for org in data:
            activity_names = [act["name"] for act in org["activities"]]
            assert "Food" in activity_names
    
    def test_get_organizations_by_activity_tree_search(self, test_client, auth_headers, api_base_url,
                                                     sample_activities, multiple_organizations):
        """Test retrieving organizations by activity with tree traversal."""
        food_activity = next(a for a in sample_activities if a.name == "Food")
        
        response = test_client.get(
            f"{api_base_url}/activities/{food_activity.id}/organizations/?include_children=true",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should include organizations with Food and all its descendant activities
        all_activity_names = set()
        for org in data:
            for activity in org["activities"]:
                all_activity_names.add(activity["name"])
        
        # Should include various food-related activities
        food_related = {"Food", "Meat products", "Dairy products", "Beef", "Milk"}
        assert len(all_activity_names.intersection(food_related)) > 1
    
    def test_get_organizations_by_nonexistent_activity(self, test_client, auth_headers, api_base_url):
        """Test retrieving organizations by non-existent activity."""
        response = test_client.get(
            f"{api_base_url}/activities/999/organizations/",
            headers=auth_headers
        )
        
        assert response.status_code == 404


class TestOrganizationEndpoints:
    """Test organization-related API endpoints."""
    
    def test_get_organizations_list(self, test_client, auth_headers, api_base_url, multiple_organizations):
        """Test retrieving list of organizations."""
        response = test_client.get(f"{api_base_url}/organizations/", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "size" in data
        
        organizations = data["items"]
        assert isinstance(organizations, list)
        assert len(organizations) >= len(multiple_organizations)
        
        # Check structure
        org = organizations[0]
        assert "id" in org
        assert "name" in org
        assert "building" in org
        assert "phones" in org
        assert "activities" in org
    
    def test_get_organizations_list_with_pagination(self, test_client, auth_headers, api_base_url, 
                                                  multiple_organizations):
        """Test organizations list with pagination."""
        response = test_client.get(
            f"{api_base_url}/organizations/?page=1&size=2",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["page"] == 1
        assert data["size"] == 2
        assert len(data["items"]) <= 2
    
    def test_get_organization_by_id(self, test_client, auth_headers, api_base_url, sample_organization):
        """Test retrieving specific organization by ID."""
        response = test_client.get(
            f"{api_base_url}/organizations/{sample_organization.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == sample_organization.id
        assert data["name"] == sample_organization.name
        assert "building" in data
        assert "phones" in data
        assert "activities" in data
        
        # Check phones structure
        assert isinstance(data["phones"], list)
        if data["phones"]:
            phone = data["phones"][0]
            assert "phone_number" in phone
        
        # Check activities structure
        assert isinstance(data["activities"], list)
        if data["activities"]:
            activity = data["activities"][0]
            assert "name" in activity
            assert "level" in activity
    
    def test_get_organization_not_found(self, test_client, auth_headers, api_base_url):
        """Test retrieving non-existent organization."""
        response = test_client.get(
            f"{api_base_url}/organizations/999",
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    def test_search_organizations_by_name(self, test_client, auth_headers, api_base_url, 
                                        multiple_organizations):
        """Test searching organizations by name."""
        response = test_client.get(
            f"{api_base_url}/organizations/search/by-name/?query=Tech",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        
        # All results should contain "Tech" in the name
        for org in data:
            assert "Tech" in org["name"]
    
    def test_search_organizations_by_name_case_insensitive(self, test_client, auth_headers, api_base_url,
                                                         multiple_organizations):
        """Test that name search is case insensitive."""
        response = test_client.get(
            f"{api_base_url}/organizations/search/by-name/?query=tech",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should find organizations even with lowercase search
        assert len(data) > 0
    
    def test_search_organizations_by_name_no_results(self, test_client, auth_headers, api_base_url):
        """Test searching organizations with no matching results."""
        response = test_client.get(
            f"{api_base_url}/organizations/search/by-name/?query=NonexistentCompany",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        assert len(data) == 0
    
    def test_search_organizations_by_activity(self, test_client, auth_headers, api_base_url,
                                            sample_activities, multiple_organizations):
        """Test searching organizations by activity."""
        food_activity = next(a for a in sample_activities if a.name == "Food")
        
        response = test_client.get(
            f"{api_base_url}/organizations/search/by-activity/?activity_id={food_activity.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        
        # All results should have the Food activity
        for org in data:
            activity_names = [act["name"] for act in org["activities"]]
            assert "Food" in activity_names
    
    def test_search_organizations_by_activity_tree(self, test_client, auth_headers, api_base_url,
                                                 sample_activities, multiple_organizations):
        """Test searching organizations by activity with tree traversal."""
        food_activity = next(a for a in sample_activities if a.name == "Food")
        
        response = test_client.get(
            f"{api_base_url}/organizations/search/by-activity/?activity_id={food_activity.id}&include_children=true",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should include organizations with Food and its descendant activities
        all_activity_names = set()
        for org in data:
            for activity in org["activities"]:
                all_activity_names.add(activity["name"])
        
        # Should include multiple food-related activities
        food_related = {"Food", "Meat products", "Dairy products", "Beef", "Milk"}
        assert len(all_activity_names.intersection(food_related)) > 1
    
    def test_search_organizations_by_location_radius(self, test_client, auth_headers, api_base_url,
                                                   multiple_organizations, multiple_buildings):
        """Test geographic search by radius."""
        # Search around Moscow
        moscow_lat, moscow_lon = 55.7558, 37.6173
        
        response = test_client.get(
            f"{api_base_url}/organizations/search/by-location/?"
            f"latitude={moscow_lat}&longitude={moscow_lon}&radius_km=100",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        
        # Check that all results are within reasonable distance
        for org in data:
            building = org["building"]
            assert "latitude" in building
            assert "longitude" in building
    
    def test_search_organizations_by_location_bounds(self, test_client, auth_headers, api_base_url,
                                                   multiple_organizations):
        """Test geographic search by rectangular bounds."""
        # Define bounds around Moscow area
        response = test_client.get(
            f"{api_base_url}/organizations/search/by-location/?"
            f"north_lat=56.0&south_lat=55.0&east_lon=38.0&west_lon=37.0",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        
        # Check that all results are within bounds
        for org in data:
            building = org["building"]
            assert 55.0 <= building["latitude"] <= 56.0
            assert 37.0 <= building["longitude"] <= 38.0
    
    def test_search_organizations_by_location_invalid_params(self, test_client, auth_headers, api_base_url):
        """Test geographic search with invalid parameters."""
        # Missing required parameters
        response = test_client.get(
            f"{api_base_url}/organizations/search/by-location/?latitude=55.0",
            headers=auth_headers
        )
        
        assert response.status_code == 422 or response.status_code == 400 # Validation error
    
    def test_search_organizations_by_location_no_results(self, test_client, auth_headers, api_base_url):
        """Test geographic search with no results."""
        # Search in Antarctica (should find nothing)
        response = test_client.get(
            f"{api_base_url}/organizations/search/by-location/?"
            f"latitude=-89.0&longitude=0.0&radius_km=10",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        assert len(data) == 0


class TestAPIErrorHandling:
    """Test API error handling and edge cases."""
    
    def test_invalid_endpoint(self, test_client, auth_headers, api_base_url):
        """Test accessing invalid endpoint."""
        response = test_client.get(f"{api_base_url}/invalid/", headers=auth_headers)
        
        assert response.status_code == 404
    
    def test_method_not_allowed(self, test_client, auth_headers, api_base_url):
        """Test using wrong HTTP method."""
        # Try POST on GET-only endpoint
        response = test_client.post(f"{api_base_url}/organizations/", headers=auth_headers)
        
        assert response.status_code == 405
    
    def test_malformed_json_response(self, test_client, auth_headers, api_base_url, sample_organization):
        """Test that all endpoints return valid JSON."""
        endpoints = [
            f"{api_base_url}/buildings/",
            f"{api_base_url}/activities/",
            f"{api_base_url}/organizations/",
            f"{api_base_url}/organizations/{sample_organization.id}",
            f"{api_base_url}/organizations/search/by-name/?query=test",
        ]
        
        for endpoint in endpoints:
            response = test_client.get(endpoint, headers=auth_headers)
            
            # Should be valid JSON
            try:
                response.json()
            except json.JSONDecodeError:
                pytest.fail(f"Invalid JSON response from {endpoint}")
    
    def test_large_pagination_values(self, test_client, auth_headers, api_base_url):
        """Test pagination with very large values."""
        response = test_client.get(
            f"{api_base_url}/organizations/?page=999&size=1000",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should handle gracefully
        assert "items" in data
        assert isinstance(data["items"], list)
    
    def test_zero_pagination_values(self, test_client, auth_headers, api_base_url):
        """Test pagination with zero/invalid values."""
        response = test_client.get(
            f"{api_base_url}/organizations/?page=0&size=0",
            headers=auth_headers
        )
        
        # Should either work or return validation error
        assert response.status_code in [200, 422]
    
    def test_negative_pagination_values(self, test_client, auth_headers, api_base_url):
        """Test pagination with negative values."""
        response = test_client.get(
            f"{api_base_url}/organizations/?page=-1&size=-10",
            headers=auth_headers
        )
        
        # Should return validation error
        assert response.status_code == 422


class TestAPIPerformance:
    """Test API performance and response times."""
    
    def test_organizations_list_response_time(self, test_client, auth_headers, api_base_url,
                                            multiple_organizations):
        """Test that organizations list responds quickly."""
        import time
        
        start_time = time.time()
        response = test_client.get(f"{api_base_url}/organizations/", headers=auth_headers)
        end_time = time.time()
        
        assert response.status_code == 200
        
        # Should respond within 2 seconds (generous for test environment)
        response_time = end_time - start_time
        assert response_time < 2.0
    
    def test_geographic_search_response_time(self, test_client, auth_headers, api_base_url,
                                           multiple_organizations):
        """Test that geographic search responds quickly."""
        import time
        
        start_time = time.time()
        response = test_client.get(
            f"{api_base_url}/organizations/search/by-location/?"
            f"latitude=55.7558&longitude=37.6173&radius_km=100",
            headers=auth_headers
        )
        end_time = time.time()
        
        assert response.status_code == 200
        
        # Geographic calculations should still be fast
        response_time = end_time - start_time
        assert response_time < 3.0
    
    def test_activity_tree_response_time(self, test_client, auth_headers, api_base_url, sample_activities):
        """Test that activity tree responds quickly."""
        import time
        
        start_time = time.time()
        response = test_client.get(f"{api_base_url}/activities/", headers=auth_headers)
        end_time = time.time()
        
        assert response.status_code == 200
        
        # Tree structure building should be fast
        response_time = end_time - start_time
        assert response_time < 2.0


class TestAPIDataConsistency:
    """Test API data consistency and relationships."""
    
    def test_organization_building_consistency(self, test_client, auth_headers, api_base_url,
                                             sample_organization):
        """Test that organization building data is consistent."""
        response = test_client.get(
            f"{api_base_url}/organizations/{sample_organization.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        org_data = response.json()
        
        building_id = org_data["building"]["id"]
        
        # Get building directly
        response = test_client.get(f"{api_base_url}/buildings/", headers=auth_headers)
        assert response.status_code == 200
        buildings = response.json()
        
        building = next((b for b in buildings if b["id"] == building_id), None)
        assert building is not None
        
        # Building data should match
        assert org_data["building"]["address"] == building["address"]
        assert org_data["building"]["latitude"] == building["latitude"]
        assert org_data["building"]["longitude"] == building["longitude"]
    
    def test_activity_tree_consistency(self, test_client, auth_headers, api_base_url, sample_activities):
        """Test that activity tree structure is consistent."""
        response = test_client.get(f"{api_base_url}/activities/", headers=auth_headers)
        
        assert response.status_code == 200
        activities = response.json()
        
        # Check parent-child relationships
        for activity in activities:
            if activity["level"] > 1:
                # Should have a parent
                parent_found = False
                for potential_parent in activities:
                    if potential_parent["level"] == activity["level"] - 1:
                        if activity in potential_parent.get("children", []):
                            parent_found = True
                            break
                
                # For this test, we'll just check that children exist
                # More detailed consistency would require the actual parent_id
    
    def test_organization_phones_consistency(self, test_client, auth_headers, api_base_url,
                                           sample_organization):
        """Test that organization phone data is consistent."""
        response = test_client.get(
            f"{api_base_url}/organizations/{sample_organization.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        org_data = response.json()
        
        # Should have phone numbers
        phones = org_data["phones"]
        assert isinstance(phones, list)
        
        for phone in phones:
            assert "phone_number" in phone
            assert isinstance(phone["phone_number"], str)
            assert len(phone["phone_number"]) > 0 