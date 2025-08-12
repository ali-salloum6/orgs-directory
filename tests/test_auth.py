"""
Test authentication and security functionality.
"""
import pytest
from fastapi import HTTPException, Request
from fastapi.testclient import TestClient
from unittest.mock import Mock, AsyncMock

from app.core.security import (
    verify_api_key_value,
    get_api_key,
    require_api_key
)
from app.core.config import settings


class TestSecurityFunctions:
    """Test security functions functionality."""
    
    def test_verify_api_key_value_valid(self):
        """Test verifying a valid API key."""
        valid_key = settings.api_key
        result = verify_api_key_value(valid_key)
        assert result == valid_key
    
    def test_verify_api_key_value_invalid(self):
        """Test verifying an invalid API key."""
        with pytest.raises(HTTPException) as exc_info:
            verify_api_key_value("invalid-key")
        
        assert exc_info.value.status_code == 401
        assert "Invalid API key" in exc_info.value.detail
    
    def test_verify_api_key_value_empty(self):
        """Test verifying an empty API key."""
        with pytest.raises(HTTPException) as exc_info:
            verify_api_key_value("")
        
        assert exc_info.value.status_code == 401
        assert "API key is required" in exc_info.value.detail
    
    def test_verify_api_key_value_none(self):
        """Test verifying a None API key."""
        with pytest.raises(HTTPException) as exc_info:
            verify_api_key_value(None)
        
        assert exc_info.value.status_code == 401
        assert "API key is required" in exc_info.value.detail
    
    @pytest.mark.asyncio
    async def test_get_api_key_valid(self, valid_api_key):
        """Test get_api_key with valid API key."""
        result = await get_api_key(valid_api_key)
        
        assert result == valid_api_key
    
    @pytest.mark.asyncio
    async def test_get_api_key_invalid(self, invalid_api_key):
        """Test get_api_key with invalid API key."""
        with pytest.raises(HTTPException) as exc_info:
            await get_api_key(invalid_api_key)
        
        assert exc_info.value.status_code == 401
        assert "Invalid API key" in exc_info.value.detail
    
    @pytest.mark.asyncio
    async def test_get_api_key_none(self):
        """Test get_api_key with None API key."""
        with pytest.raises(HTTPException) as exc_info:
            await get_api_key(None, None, None)
        
        assert exc_info.value.status_code == 401
        assert "API key is required" in exc_info.value.detail
        assert "X-API-Key header" in exc_info.value.detail
        assert "api_key query parameter" in exc_info.value.detail
        assert "Authorization Bearer token" in exc_info.value.detail


class TestAPIKeyIntegration:
    """Test API key authentication in API endpoints."""
    
    def test_root_endpoint_no_auth(self, test_client):
        """Test root endpoint doesn't require authentication."""
        response = test_client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "Organizations Directory API" in data["message"]
    
    def test_health_endpoint_no_auth(self, test_client):
        """Test health endpoint doesn't require authentication."""
        response = test_client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_auth_test_endpoint_valid_header(self, test_client, valid_api_key):
        """Test authentication test endpoint with valid X-API-Key header."""
        headers = {"X-API-Key": valid_api_key}
        response = test_client.get("/auth/test", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["authenticated"] is True
        assert data["api_key_verified"] is True
    
    def test_auth_test_endpoint_valid_query(self, test_client, valid_api_key):
        """Test authentication test endpoint with valid query parameter."""
        response = test_client.get(f"/auth/test?api_key={valid_api_key}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["authenticated"] is True
    
    def test_auth_test_endpoint_valid_bearer(self, test_client, valid_api_key):
        """Test authentication test endpoint with valid Bearer token."""
        headers = {"Authorization": f"Bearer {valid_api_key}"}
        response = test_client.get("/auth/test", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["authenticated"] is True
    
    def test_auth_test_endpoint_invalid_key(self, test_client, invalid_api_key):
        """Test authentication test endpoint with invalid API key."""
        headers = {"X-API-Key": invalid_api_key}
        response = test_client.get("/auth/test", headers=headers)
        
        assert response.status_code == 401
        data = response.json()
        assert "Invalid API key" in data["detail"]
    
    def test_auth_test_endpoint_no_key(self, test_client):
        """Test authentication test endpoint with no API key."""
        response = test_client.get("/auth/test")
        
        assert response.status_code == 401
        data = response.json()
        assert "API key is required" in data["detail"]
    
    def test_protected_organizations_endpoint_valid_auth(self, test_client, auth_headers, api_base_url):
        """Test protected organizations endpoint with valid authentication."""
        response = test_client.get(f"{api_base_url}/organizations/", headers=auth_headers)
        
        # Should not get 401 (authentication works)
        # Might get 404 or other status depending on data
        assert response.status_code != 401
    
    def test_protected_organizations_endpoint_no_auth(self, test_client, api_base_url):
        """Test protected organizations endpoint without authentication."""
        response = test_client.get(f"{api_base_url}/organizations/")
        
        assert response.status_code == 401
        data = response.json()
        assert "API key is required" in data["detail"]
    
    def test_protected_buildings_endpoint_invalid_auth(self, test_client, invalid_api_key, api_base_url):
        """Test protected buildings endpoint with invalid authentication."""
        headers = {"X-API-Key": invalid_api_key}
        response = test_client.get(f"{api_base_url}/buildings/", headers=headers)
        
        assert response.status_code == 401
        data = response.json()
        assert "Invalid API key" in data["detail"]
    
    def test_protected_activities_endpoint_valid_auth(self, test_client, auth_headers, api_base_url):
        """Test protected activities endpoint with valid authentication."""
        response = test_client.get(f"{api_base_url}/activities/", headers=auth_headers)
        
        # Should not get 401 (authentication works)
        assert response.status_code != 401


class TestAuthenticationEdgeCases:
    """Test edge cases and security scenarios."""
    
    def test_api_key_case_sensitivity(self, test_client):
        """Test that API key is case sensitive."""
        # Use uppercase version of the API key
        invalid_key = settings.api_key.upper()
        
        # Should fail if original key was lowercase
        if invalid_key != settings.api_key:
            headers = {"X-API-Key": invalid_key}
            response = test_client.get("/auth/test", headers=headers)
            
            assert response.status_code == 401
    
    def test_api_key_with_whitespace(self, test_client, valid_api_key):
        """Test API key with leading/trailing whitespace."""
        # Add whitespace around the valid key
        key_with_whitespace = f"  {valid_api_key}  "
        
        headers = {"X-API-Key": key_with_whitespace}
        response = test_client.get("/auth/test", headers=headers)
        
        # Should fail because whitespace is not stripped in the security layer
        assert response.status_code == 401
    
    def test_multiple_auth_methods_priority(self, test_client, valid_api_key, invalid_api_key):
        """Test priority when multiple authentication methods are provided."""
        # Header should have priority over query parameter
        headers = {
            "X-API-Key": valid_api_key,
            "Authorization": f"Bearer {invalid_api_key}"
        }
        
        response = test_client.get(f"/auth/test?api_key={invalid_api_key}", headers=headers)
        
        # Should succeed because header (valid) takes priority
        assert response.status_code == 200
    
    def test_empty_header_fallback_to_query(self, test_client, valid_api_key):
        """Test fallback from empty header to query parameter."""
        headers = {"X-API-Key": ""}
        
        response = test_client.get(f"/auth/test?api_key={valid_api_key}", headers=headers)
        
        # Should succeed using query parameter
        assert response.status_code == 200
    
    def test_malformed_bearer_token(self, test_client, valid_api_key):
        """Test malformed Authorization header."""
        # Missing "Bearer" prefix
        headers = {"Authorization": valid_api_key}
        
        response = test_client.get("/auth/test", headers=headers)
        
        # Should fail due to malformed header
        assert response.status_code == 401
    
    def test_bearer_token_with_bearer_prefix(self, test_client, valid_api_key):
        """Test that Bearer token is correctly extracted."""
        headers = {"Authorization": f"Bearer {valid_api_key}"}
        
        response = test_client.get("/auth/test", headers=headers)
        
        assert response.status_code == 200
    
    def test_api_key_in_url_encoding(self, test_client, valid_api_key):
        """Test API key with URL encoding in query parameter."""
        import urllib.parse
        
        # URL encode the API key
        encoded_key = urllib.parse.quote(valid_api_key)
        
        response = test_client.get(f"/auth/test?api_key={encoded_key}")
        
        # FastAPI should automatically decode the parameter
        assert response.status_code == 200
    
    def test_concurrent_requests_with_same_key(self, test_client, valid_api_key):
        """Test multiple concurrent requests with the same API key."""
        headers = {"X-API-Key": valid_api_key}
        
        # Make multiple requests
        responses = []
        for _ in range(5):
            response = test_client.get("/auth/test", headers=headers)
            responses.append(response)
        
        # All should succeed
        for response in responses:
            assert response.status_code == 200
    
    def test_www_authenticate_header(self, test_client):
        """Test that WWW-Authenticate header is included in 401 responses."""
        response = test_client.get("/auth/test")
        
        assert response.status_code == 401
        assert "WWW-Authenticate" in response.headers
        assert response.headers["WWW-Authenticate"] == "Bearer"


class TestConfigurationSecurity:
    """Test security configuration validation."""
    
    def test_api_key_length_validation(self):
        """Test that API key meets minimum length requirements."""
        # The current API key should meet minimum requirements
        assert len(settings.api_key) >= 8
    
    def test_api_key_not_empty(self):
        """Test that API key is not empty."""
        assert settings.api_key
        assert settings.api_key.strip()
    
    def test_development_api_key_warning(self):
        """Test that development API key is identified."""
        # This test checks if we're using the default development key
        if settings.api_key == "development-api-key":
            # In production, this should be changed
            # For tests, we acknowledge it's the development key
            assert True
        else:
            # Custom API key is being used
            assert len(settings.api_key) >= 8 