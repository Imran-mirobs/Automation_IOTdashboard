import pytest
import json
from utils.api_client import APIClient
from utils.config import Config


class TestAuthAPI:
    """Test cases for authentication API endpoints"""

    def setup_method(self):
        """Setup for each test method"""
        self.api_client = APIClient()
        self.base_url = Config.BASE_URL

        # Load test data
        with open('test_data/users.json', 'r') as f:
            self.users = json.load(f)

    def test_valid_login_api(self):
        """Test valid login via API"""
        valid_user = self.users['valid_user']

        response = self.api_client.post(
            f"{self.base_url}/api/auth/login",
            data={
                "username": valid_user['username'],
                "password": valid_user['password']
            }
        )

        assert response.status_code == 200
        response_data = response.json()

        assert 'token' in response_data
        assert 'user' in response_data
        assert response_data['user']['username'] == valid_user['username']

        # Store token for other tests
        self.api_client.set_auth_token(response_data['token'])

    def test_invalid_login_api(self):
        """Test invalid login via API"""
        response = self.api_client.post(
            f"{self.base_url}/api/auth/login",
            data={
                "username": "invalid_user",
                "password": "invalid_pass"
            }
        )

        assert response.status_code == 401
        response_data = response.json()

        assert 'error' in response_data
        assert 'invalid credentials' in response_data['error'].lower()

    def test_empty_credentials_login(self):
        """Test login with empty credentials"""
        response = self.api_client.post(
            f"{self.base_url}/api/auth/login",
            data={
                "username": "",
                "password": ""
            }
        )

        assert response.status_code == 400
        response_data = response.json()

        assert 'error' in response_data
        assert 'required' in response_data['error'].lower()

    def test_token_validation(self):
        """Test token validation endpoint"""
        # First get a valid token
        valid_user = self.users['valid_user']
        login_response = self.api_client.post(
            f"{self.base_url}/api/auth/login",
            data={
                "username": valid_user['username'],
                "password": valid_user['password']
            }
        )
        token = login_response.json()['token']

        # Test token validation
        response = self.api_client.post(
            f"{self.base_url}/api/auth/validate",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        response_data = response.json()

        assert response_data['valid'] == True
        assert 'user' in response_data

    def test_invalid_token_validation(self):
        """Test validation with invalid token"""
        response = self.api_client.post(
            f"{self.base_url}/api/auth/validate",
            headers={"Authorization": "Bearer invalid_token"}
        )

        assert response.status_code == 401
        response_data = response.json()

        assert response_data['valid'] == False
        assert 'error' in response_data

    def test_logout_api(self):
        """Test logout functionality"""
        # First login to get token
        valid_user = self.users['valid_user']
        login_response = self.api_client.post(
            f"{self.base_url}/api/auth/login",
            data={
                "username": valid_user['username'],
                "password": valid_user['password']
            }
        )
        token = login_response.json()['token']

        # Test logout
        response = self.api_client.post(
            f"{self.base_url}/api/auth/logout",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200

        # Verify token is invalidated
        validate_response = self.api_client.post(
            f"{self.base_url}/api/auth/validate",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert validate_response.status_code == 401

    def test_password_reset_request(self):
        """Test password reset request"""
        valid_user = self.users['valid_user']

        response = self.api_client.post(
            f"{self.base_url}/api/auth/password-reset",
            data={"email": valid_user['email']}
        )

        # Should return success even if email doesn't exist (security)
        assert response.status_code in [200, 404]
        response_data = response.json()

        if response.status_code == 200:
            assert 'message' in response_data
            assert 'reset' in response_data['message'].lower()

    def test_user_registration(self):
        """Test user registration"""
        import uuid
        unique_username = f"testuser_{uuid.uuid4().hex[:8]}"

        response = self.api_client.post(
            f"{self.base_url}/api/auth/register",
            data={
                "username": unique_username,
                "password": "TestPass123!",
                "email": f"{unique_username}@test.com",
                "first_name": "Test",
                "last_name": "User"
            }
        )

        assert response.status_code == 201
        response_data = response.json()

        assert 'user' in response_data
        assert response_data['user']['username'] == unique_username

    def test_duplicate_user_registration(self):
        """Test registration with existing username"""
        valid_user = self.users['valid_user']

        response = self.api_client.post(
            f"{self.base_url}/api/auth/register",
            data={
                "username": valid_user['username'],  # Existing username
                "password": "TestPass123!",
                "email": "different@test.com"
            }
        )

        assert response.status_code == 409
        response_data = response.json()

        assert 'error' in response_data
        assert 'exists' in response_data['error'].lower() or 'taken' in response_data['error'].lower()







