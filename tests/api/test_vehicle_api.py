import pytest
import json
from utils.api_client import APIClient
from utils.config import Config


class TestVehicleAPI:
    """Test cases for vehicle API endpoints"""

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

    def test_get_all_vehicles(self):
        """Test retrieving all vehicles"""
        response = self.api_client.get(f"{self.base_url}/api/vehicles")

        assert response.status_code == 200
        response_data = response.json()

        assert 'vehicles' in response_data
        assert isinstance(response_data['vehicles'], list)

        # If vehicles exist, verify structure
        if len(response_data['vehicles']) > 0:
            first_vehicle = response_data['vehicles'][0]
            required_fields = ['id', 'vehicle_id', 'license_plate', 'status', 'driver_name']
            for field in required_fields:
                assert field in first_vehicle

    def test_get_vehicle_by_id(self):
        """Test retrieving a specific vehicle by ID"""
        # First get all vehicles to find a valid ID
        response = self.api_client.get(f"{self.base_url}/api/vehicles")
        assert response.status_code == 200

        vehicles = response.json()['vehicles']
        if len(vehicles) == 0:
            pytest.skip("No vehicles available for testing")

        vehicle_id = vehicles[0]['id']

        # Test getting specific vehicle
        response = self.api_client.get(f"{self.base_url}/api/vehicles/{vehicle_id}")

        assert response.status_code == 200
        vehicle_data = response.json()

        assert 'id' in vehicle_data
        assert vehicle_data['id'] == vehicle_id
        assert 'vehicle_id' in vehicle_data

    def test_create_vehicle(self):
        """Test creating a new vehicle"""
        import uuid
        unique_vehicle_id = f"TEST_VEH_{uuid.uuid4().hex[:8]}"

        vehicle_data = {
            "vehicle_id": unique_vehicle_id,
            "license_plate": f"TEST{uuid.uuid4().hex[:6].upper()}",
            "vehicle_type": "truck",
            "capacity": 5000,
            "driver_name": "Test Driver",
            "driver_phone": "+1234567890",
            "status": "active",
            "current_location": "Depot A"
        }

        response = self.api_client.post(
            f"{self.base_url}/api/vehicles",
            data=vehicle_data
        )

        assert response.status_code == 201
        created_vehicle = response.json()

        assert 'id' in created_vehicle
        assert created_vehicle['vehicle_id'] == unique_vehicle_id
        assert created_vehicle['license_plate'] == vehicle_data['license_plate']

        # Store ID for cleanup if needed
        self.created_vehicle_id = created_vehicle['id']

    def test_update_vehicle(self):
        """Test updating vehicle information"""
        # First get a vehicle
        response = self.api_client.get(f"{self.base_url}/api/vehicles")
        assert response.status_code == 200

        vehicles = response.json()['vehicles']
        if len(vehicles) == 0:
            pytest.skip("No vehicles available for testing")

        vehicle_id = vehicles[0]['id']

        # Update vehicle
        update_data = {
            "status": "in_route",
            "current_location": "Route to Warehouse B",
            "driver_name": "Updated Driver Name"
        }

        response = self.api_client.put(
            f"{self.base_url}/api/vehicles/{vehicle_id}",
            data=update_data
        )

        assert response.status_code == 200
        updated_vehicle = response.json()

        assert updated_vehicle['status'] == "in_route"
        assert updated_vehicle['current_location'] == "Route to Warehouse B"
        assert updated_vehicle['driver_name'] == "Updated Driver Name"

    def test_get_vehicle_location_history(self):
        """Test retrieving vehicle location history"""
        # Get a vehicle first
        response = self.api_client.get(f"{self.base_url}/api/vehicles")
        assert response.status_code == 200

        vehicles = response.json()['vehicles']
        if len(vehicles) == 0:
            pytest.skip("No vehicles available for testing")

        vehicle_id = vehicles[0]['id']

        # Get location history
        response = self.api_client.get(f"{self.base_url}/api/vehicles/{vehicle_id}/location-history")

        assert response.status_code == 200
        location_data = response.json()

        assert 'locations' in location_data
        assert isinstance(location_data['locations'], list)

        # If location data exists, verify structure
        if len(location_data['locations']) > 0:
            first_location = location_data['locations'][0]
            assert 'timestamp' in first_location
            assert 'latitude' in first_location
            assert 'longitude' in first_location

    def test_assign_vehicle_to_route(self):
        """Test assigning vehicle to a collection route"""
        # Get a vehicle first
        response = self.api_client.get(f"{self.base_url}/api/vehicles")
        assert response.status_code == 200

        vehicles = response.json()['vehicles']
        if len(vehicles) == 0:
            pytest.skip("No vehicles available for testing")

        vehicle_id = vehicles[0]['id']

        # Assign to route
        route_data = {
            "route_id": "route_001",
            "bins_to_collect": ["bin_001", "bin_002", "bin_003"],
            "estimated_duration": 120,
            "start_time": "2024-01-15T09:00:00Z"
        }

        response = self.api_client.post(
            f"{self.base_url}/api/vehicles/{vehicle_id}/assign-route",
            data=route_data
        )

        assert response.status_code == 200
        assignment_data = response.json()

        assert 'assignment_id' in assignment_data
        assert assignment_data['vehicle_id'] == vehicle_id
        assert assignment_data['route_id'] == "route_001"

    def test_get_vehicle_status(self):
        """Test getting vehicle status"""
        # Get a vehicle first
        response = self.api_client.get(f"{self.base_url}/api/vehicles")
        assert response.status_code == 200

        vehicles = response.json()['vehicles']
        if len(vehicles) == 0:
            pytest.skip("No vehicles available for testing")

        vehicle_id = vehicles[0]['id']

        # Get vehicle status
        response = self.api_client.get(f"{self.base_url}/api/vehicles/{vehicle_id}/status")

        assert response.status_code == 200
        status_data = response.json()

        assert 'status' in status_data
        assert 'last_updated' in status_data
        assert status_data['status'] in ['active', 'inactive', 'maintenance', 'in_route']

    def test_vehicle_maintenance_schedule(self):
        """Test vehicle maintenance scheduling"""
        # Get a vehicle first
        response = self.api_client.get(f"{self.base_url}/api/vehicles")
        assert response.status_code == 200

        vehicles = response.json()['vehicles']
        if len(vehicles) == 0:
            pytest.skip("No vehicles available for testing")

        vehicle_id = vehicles[0]['id']

        # Schedule maintenance
        maintenance_data = {
            "maintenance_type": "routine_check",
            "scheduled_date": "2024-02-01T10:00:00Z",
            "description": "Routine maintenance check",
            "estimated_duration": 60
        }

        response = self.api_client.post(
            f"{self.base_url}/api/vehicles/{vehicle_id}/maintenance",
            data=maintenance_data
        )

        assert response.status_code == 201
        maintenance_record = response.json()

        assert 'id' in maintenance_record
        assert maintenance_record['vehicle_id'] == vehicle_id
        assert maintenance_record['maintenance_type'] == "routine_check"

    def test_get_vehicles_by_status(self):
        """Test filtering vehicles by status"""
        response = self.api_client.get(
            f"{self.base_url}/api/vehicles",
            params={"status": "active"}
        )

        assert response.status_code == 200
        response_data = response.json()

        assert 'vehicles' in response_data

        # Verify all returned vehicles have the specified status
        for vehicle in response_data['vehicles']:
            assert vehicle['status'].lower() == 'active'

    def test_vehicle_performance_metrics(self):
        """Test retrieving vehicle performance metrics"""
        # Get a vehicle first
        response = self.api_client.get(f"{self.base_url}/api/vehicles")
        assert response.status_code == 200

        vehicles = response.json()['vehicles']
        if len(vehicles) == 0:
            pytest.skip("No vehicles available for testing")

        vehicle_id = vehicles[0]['id']

        # Get performance metrics
        response = self.api_client.get(
            f"{self.base_url}/api/vehicles/{vehicle_id}/performance",
            params={"period": "30d"}
        )

        assert response.status_code == 200
        metrics_data = response.json()

        assert 'metrics' in metrics_data
        assert 'total_distance' in metrics_data['metrics']
        assert 'total_collections' in metrics_data['metrics']
        assert 'average_efficiency' in metrics_data['metrics']

    def test_delete_vehicle(self):
        """Test deleting a vehicle"""
        # First create a test vehicle
        import uuid
        unique_vehicle_id = f"DELETE_TEST_{uuid.uuid4().hex[:8]}"

        vehicle_data = {
            "vehicle_id": unique_vehicle_id,
            "license_plate": f"DEL{uuid.uuid4().hex[:6].upper()}",
            "status": "active"
        }

        create_response = self.api_client.post(
            f"{self.base_url}/api/vehicles",
            data=vehicle_data
        )

        assert create_response.status_code == 201
        created_vehicle = create_response.json()
        vehicle_id = created_vehicle['id']

        # Now delete the vehicle
        delete_response = self.api_client.delete(f"{self.base_url}/api/vehicles/{vehicle_id}")

        assert delete_response.status_code == 204

        # Verify vehicle is deleted
        get_response = self.api_client.get(f"{self.base_url}/api/vehicles/{vehicle_id}")
        assert get_response.status_code == 404







