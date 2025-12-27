import requests
import json
import time
from typing import Dict, Any, Optional
from urllib.parse import urljoin, urlparse
from utils.config import Config


class APIClient:
    """API Client for making HTTP requests to the IoT system"""

    def __init__(self, base_url: str = None, timeout: int = None):
        self.base_url = base_url or Config.API_BASE_URL
        self.timeout = timeout or Config.API_TIMEOUT
        self.session = requests.Session()
        self.auth_token = None

        # Set default headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'IoT-Test-Automation/1.0'
        })

    def set_auth_token(self, token: str):
        """Set authorization token for authenticated requests"""
        self.auth_token = token
        self.session.headers.update({
            'Authorization': f'Bearer {token}'
        })

    def clear_auth_token(self):
        """Clear authorization token"""
        self.auth_token = None
        if 'Authorization' in self.session.headers:
            del self.session.headers['Authorization']

    def _make_request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """Make HTTP request with retry logic"""
        url = urljoin(self.base_url, endpoint.lstrip('/'))

        # Set timeout if not provided
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.timeout

        max_retries = Config.API_RETRY_COUNT
        retry_delay = 1

        for attempt in range(max_retries + 1):
            try:
                response = self.session.request(method, url, **kwargs)

                # Don't retry on client errors (4xx) except 429 (rate limit)
                if response.status_code < 500 and response.status_code != 429:
                    return response

                if attempt < max_retries:
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff

            except requests.exceptions.RequestException as e:
                if attempt == max_retries:
                    raise e
                time.sleep(retry_delay)
                retry_delay *= 2

        raise RuntimeError(f"Failed to make request after {max_retries + 1} attempts")

    def get(self, endpoint: str, params: Dict[str, Any] = None, **kwargs) -> requests.Response:
        """Make GET request"""
        return self._make_request('GET', endpoint, params=params, **kwargs)

    def post(self, endpoint: str, data: Any = None, json_data: Any = None, **kwargs) -> requests.Response:
        """Make POST request"""
        if json_data is not None:
            kwargs['json'] = json_data
        elif data is not None:
            if isinstance(data, dict):
                kwargs['json'] = data
            else:
                kwargs['data'] = data

        return self._make_request('POST', endpoint, **kwargs)

    def put(self, endpoint: str, data: Any = None, json_data: Any = None, **kwargs) -> requests.Response:
        """Make PUT request"""
        if json_data is not None:
            kwargs['json'] = json_data
        elif data is not None:
            if isinstance(data, dict):
                kwargs['json'] = data
            else:
                kwargs['data'] = data

        return self._make_request('PUT', endpoint, **kwargs)

    def patch(self, endpoint: str, data: Any = None, json_data: Any = None, **kwargs) -> requests.Response:
        """Make PATCH request"""
        if json_data is not None:
            kwargs['json'] = json_data
        elif data is not None:
            if isinstance(data, dict):
                kwargs['json'] = data
            else:
                kwargs['data'] = data

        return self._make_request('PATCH', endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        """Make DELETE request"""
        return self._make_request('DELETE', endpoint, **kwargs)

    def upload_file(self, endpoint: str, file_path: str, field_name: str = 'file', **kwargs) -> requests.Response:
        """Upload file via POST request"""
        with open(file_path, 'rb') as f:
            files = {field_name: f}
            return self._make_request('POST', endpoint, files=files, **kwargs)

    def download_file(self, endpoint: str, save_path: str, **kwargs) -> str:
        """Download file and save to path"""
        response = self.get(endpoint, **kwargs)
        response.raise_for_status()

        with open(save_path, 'wb') as f:
            f.write(response.content)

        return save_path

    def get_auth_token(self) -> Optional[str]:
        """Get current auth token"""
        return self.auth_token

    def is_authenticated(self) -> bool:
        """Check if client is authenticated"""
        return self.auth_token is not None

    def validate_token(self) -> bool:
        """Validate current token by making a test request"""
        if not self.is_authenticated():
            return False

        try:
            # Try to access a protected endpoint
            response = self.get('/auth/validate')
            return response.status_code == 200
        except:
            return False

    def login(self, username: str, password: str) -> Dict[str, Any]:
        """Login and set auth token"""
        response = self.post('/auth/login', data={
            'username': username,
            'password': password
        })

        if response.status_code == 200:
            data = response.json()
            if 'token' in data:
                self.set_auth_token(data['token'])
                return data

        raise ValueError(f"Login failed: {response.status_code} - {response.text}")

    def logout(self) -> bool:
        """Logout and clear auth token"""
        if self.is_authenticated():
            try:
                self.post('/auth/logout')
            except:
                pass  # Logout might fail, but we still want to clear token

        self.clear_auth_token()
        return True

    def get_request_history(self) -> list:
        """Get request history (useful for debugging)"""
        return []

    def set_custom_header(self, name: str, value: str):
        """Set custom header"""
        self.session.headers[name] = value

    def remove_header(self, name: str):
        """Remove header"""
        if name in self.session.headers:
            del self.session.headers[name]

    def reset_session(self):
        """Reset session (clear cookies, headers, etc.)"""
        self.session = requests.Session()
        self.auth_token = None

        # Re-set default headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'IoT-Test-Automation/1.0'
        })

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.session.close()







