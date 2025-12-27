import pytest
import json
from utils.api_client import APIClient
from utils.config import Config


class TestBinsAPI:
    """Test cases for bins API endpoints"""

    def setup_method(self):
        """Setup for each test method"""
        self.api_client = APIClient()
        self.base_url = Config.BASE_URL

        # Login to get auth token
        with open('test_data/users.json', 'r') as f:
            users = json.load(f)

        valid_user = users['valid_user']
        login_response = self.api_client.post(
            f"{self.base_url}/api/auth/login",
            data={
                "username": valid_user['username'],
                "password": valid_user['password']
            }
        )

        if login_response.status_code == 200:
            token = login_response.json()['token']
            self.api_client.set_auth_token(token)

    def test_get_all_bins(self):
        """Test retrieving all bins"""
        response = self.api_client.get(f"{self.base_url}/api/bins")

        assert response.status_code == 200
        response_data = response.json()

        assert 'bins' in response_data
        assert isinstance(response_data['bins'], list)

        # If bins exist, verify structure
        if len(response_data['bins']) > 0:
            first_bin = response_data['bins'][0]
            required_fields = ['id', 'bin_id', 'location', 'status', 'fill_level']
            for field in required_fields:
                assert field in first_bin

    def test_get_bin_by_id(self):
        """Test retrieving a specific bin by ID"""
        # First get all bins to find a valid ID
        response = self.api_client.get(f"{self.base_url}/api/bins")
        assert response.status_code == 200

        bins = response.json()['bins']
        if len(bins) == 0:
            pytest.skip("No bins available for testing")

        bin_id = bins[0]['id']

        # Test getting specific bin
        response = self.api_client.get(f"{self.base_url}/api/bins/{bin_id}")

        assert response.status_code == 200
        bin_data = response.json()

        assert 'id' in bin_data
        assert bin_data['id'] == bin_id
        assert 'bin_id' in bin_data
        assert 'location' in bin_data

    def test_get_nonexistent_bin(self):
        """Test retrieving a non-existent bin"""
        response = self.api_client.get(f"{self.base_url}/api/bins/999999")

        assert response.status_code == 404
        response_data = response.json()

        assert 'error' in response_data
        assert 'not found' in response_data['error'].lower()

    def test_update_bin_status(self):
        """Test updating bin status"""
        # First get a bin
        response = self.api_client.get(f"{self.base_url}/api/bins")
        assert response.status_code == 200

        bins = response.json()['bins']
        if len(bins) == 0:
            pytest.skip("No bins available for testing")

        bin_id = bins[0]['id']
        original_status = bins[0]['status']

        # Update bin status
        new_status = "maintenance" if original_status != "maintenance" else "active"
        update_data = {
            "status": new_status,
            "notes": "Updated via API test"
        }

        response = self.api_client.put(
            f"{self.base_url}/api/bins/{bin_id}",
            data=update_data
        )

        assert response.status_code == 200
        updated_bin = response.json()

        assert updated_bin['status'] == new_status
        assert updated_bin['id'] == bin_id

    def test_create_bin(self):
        """Test creating a new bin"""
        import uuid
        unique_bin_id = f"TEST_BIN_{uuid.uuid4().hex[:8]}"

        bin_data = {
            "bin_id": unique_bin_id,
            "location": "Test Location",
            "latitude": 40.7128,
            "longitude": -74.0060,
            "capacity": 100,
            "bin_type": "recycling",
            "status": "active"
        }

        response = self.api_client.post(
            f"{self.base_url}/api/bins",
            data=bin_data
        )

        assert response.status_code == 201
        created_bin = response.json()

        assert 'id' in created_bin
        assert created_bin['bin_id'] == unique_bin_id
        assert created_bin['location'] == "Test Location"

        # Store ID for cleanup if needed
        self.created_bin_id = created_bin['id']

    def test_update_bin_fill_level(self):
        """Test updating bin fill level"""
        # Get a bin first
        response = self.api_client.get(f"{self.base_url}/api/bins")
        assert response.status_code == 200

        bins = response.json()['bins']
        if len(bins) == 0:
            pytest.skip("No bins available for testing")

        bin_id = bins[0]['id']

        # Update fill level
        update_data = {
            "fill_level": 75,
            "last_updated": "2024-01-15T10:30:00Z"
        }

        response = self.api_client.patch(
            f"{self.base_url}/api/bins/{bin_id}/fill-level",
            data=update_data
        )

        assert response.status_code == 200
        updated_bin = response.json()

        assert updated_bin['fill_level'] == 75

    def test_get_bins_by_location(self):
        """Test filtering bins by location"""
        response = self.api_client.get(
            f"{self.base_url}/api/bins",
            params={"location": "Warehouse A"}
        )

        assert response.status_code == 200
        response_data = response.json()

        assert 'bins' in response_data
        assert isinstance(response_data['bins'], list)

        # Verify all returned bins are from the specified location
        for bin_item in response_data['bins']:
            assert bin_item['location'].lower() == 'warehouse a'

    def test_get_bins_by_status(self):
        """Test filtering bins by status"""
        response = self.api_client.get(
            f"{self.base_url}/api/bins",
            params={"status": "active"}
        )

        assert response.status_code == 200
        response_data = response.json()

        assert 'bins' in response_data

        # Verify all returned bins have the specified status
        for bin_item in response_data['bins']:
            assert bin_item['status'].lower() == 'active'

    def test_bin_sensor_data(self):
        """Test retrieving bin sensor data"""
        # Get a bin first
        response = self.api_client.get(f"{self.base_url}/api/bins")
        assert response.status_code == 200

        bins = response.json()['bins']
        if len(bins) == 0:
            pytest.skip("No bins available for testing")

        bin_id = bins[0]['id']

        # Get sensor data for the bin
        response = self.api_client.get(f"{self.base_url}/api/bins/{bin_id}/sensor-data")

        assert response.status_code == 200
        sensor_data = response.json()

        assert 'sensor_readings' in sensor_data
        assert isinstance(sensor_data['sensor_readings'], list)

        # If sensor data exists, verify structure
        if len(sensor_data['sensor_readings']) > 0:
            first_reading = sensor_data['sensor_readings'][0]
            assert 'timestamp' in first_reading
            assert 'fill_level' in first_reading

    def test_delete_bin(self):
        """Test deleting a bin"""
        # First create a test bin
        import uuid
        unique_bin_id = f"DELETE_TEST_{uuid.uuid4().hex[:8]}"

        bin_data = {
            "bin_id": unique_bin_id,
            "location": "Delete Test Location",
            "status": "active"
        }

        create_response = self.api_client.post(
            f"{self.base_url}/api/bins",
            data=bin_data
        )

        assert create_response.status_code == 201
        created_bin = create_response.json()
        bin_id = created_bin['id']

        # Now delete the bin
        delete_response = self.api_client.delete(f"{self.base_url}/api/bins/{bin_id}")

        assert delete_response.status_code == 204

        # Verify bin is deleted
        get_response = self.api_client.get(f"{self.base_url}/api/bins/{bin_id}")
        assert get_response.status_code == 404







