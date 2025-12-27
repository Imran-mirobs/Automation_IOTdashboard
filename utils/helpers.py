import random
import string
import json
import os
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from pathlib import Path
import uuid
import requests


class TestDataGenerator:
    """Utility class for generating test data"""

    @staticmethod
    def generate_random_string(length: int = 8, prefix: str = "") -> str:
        """Generate random string"""
        characters = string.ascii_letters + string.digits
        random_string = ''.join(random.choice(characters) for _ in range(length))
        return f"{prefix}{random_string}"

    @staticmethod
    def generate_random_email(domain: str = "test.com") -> str:
        """Generate random email address"""
        username = TestDataGenerator.generate_random_string(8).lower()
        return f"{username}@{domain}"

    @staticmethod
    def generate_random_phone() -> str:
        """Generate random phone number"""
        return f"+1{random.randint(200, 999)}{random.randint(1000000, 9999999)}"

    @staticmethod
    def generate_random_coordinates() -> Dict[str, float]:
        """Generate random latitude and longitude"""
        return {
            "latitude": random.uniform(-90, 90),
            "longitude": random.uniform(-180, 180)
        }

    @staticmethod
    def generate_future_date(days_ahead: int = 30) -> str:
        """Generate future date string"""
        future_date = datetime.now() + timedelta(days=days_ahead)
        return future_date.strftime("%Y-%m-%d")

    @staticmethod
    def generate_past_date(days_ago: int = 30) -> str:
        """Generate past date string"""
        past_date = datetime.now() - timedelta(days=days_ago)
        return past_date.strftime("%Y-%m-%d")

    @staticmethod
    def generate_bin_id() -> str:
        """Generate unique bin ID"""
        return f"BIN_{uuid.uuid4().hex[:8].upper()}"

    @staticmethod
    def generate_vehicle_id() -> str:
        """Generate unique vehicle ID"""
        return f"VEH_{uuid.uuid4().hex[:8].upper()}"

    @staticmethod
    def generate_device_id() -> str:
        """Generate unique device ID"""
        return f"DEV_{uuid.uuid4().hex[:8].upper()}"

    @staticmethod
    def generate_sensor_reading() -> Dict[str, Any]:
        """Generate random sensor reading"""
        return {
            "temperature": random.uniform(15, 35),
            "humidity": random.uniform(30, 90),
            "fill_level": random.uniform(0, 100),
            "battery_level": random.uniform(10, 100),
            "timestamp": datetime.now().isoformat()
        }


class FileHelper:
    """Utility class for file operations"""

    @staticmethod
    def read_json_file(file_path: str) -> Dict[str, Any]:
        """Read JSON file and return data"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    @staticmethod
    def write_json_file(file_path: str, data: Dict[str, Any]) -> None:
        """Write data to JSON file"""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    @staticmethod
    def read_text_file(file_path: str) -> str:
        """Read text file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

    @staticmethod
    def write_text_file(file_path: str, content: str) -> None:
        """Write content to text file"""
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

    @staticmethod
    def ensure_directory_exists(directory_path: str) -> None:
        """Ensure directory exists, create if not"""
        Path(directory_path).mkdir(parents=True, exist_ok=True)


class DateTimeHelper:
    """Utility class for date/time operations"""

    @staticmethod
    def get_current_timestamp() -> str:
        """Get current timestamp in ISO format"""
        return datetime.now().isoformat()

    @staticmethod
    def get_current_date() -> str:
        """Get current date in YYYY-MM-DD format"""
        return datetime.now().strftime("%Y-%m-%d")

    @staticmethod
    def get_current_time() -> str:
        """Get current time in HH:MM:SS format"""
        return datetime.now().strftime("%H:%M:%S")

    @staticmethod
    def parse_date(date_string: str, format_str: str = "%Y-%m-%d") -> datetime:
        """Parse date string to datetime object"""
        return datetime.strptime(date_string, format_str)

    @staticmethod
    def format_date(date_obj: datetime, format_str: str = "%Y-%m-%d") -> str:
        """Format datetime object to string"""
        return date_obj.strftime(format_str)

    @staticmethod
    def add_days(date_string: str, days: int) -> str:
        """Add days to date string"""
        date_obj = DateTimeHelper.parse_date(date_string)
        new_date = date_obj + timedelta(days=days)
        return DateTimeHelper.format_date(new_date)

    @staticmethod
    def subtract_days(date_string: str, days: int) -> str:
        """Subtract days from date string"""
        date_obj = DateTimeHelper.parse_date(date_string)
        new_date = date_obj - timedelta(days=days)
        return DateTimeHelper.format_date(new_date)


class NetworkHelper:
    """Utility class for network operations"""

    @staticmethod
    def check_url_accessibility(url: str, timeout: int = 10) -> bool:
        """Check if URL is accessible"""
        try:
            response = requests.head(url, timeout=timeout, allow_redirects=True)
            return response.status_code < 400
        except requests.RequestException:
            return False

    @staticmethod
    def get_url_status(url: str, timeout: int = 10) -> Dict[str, Any]:
        """Get URL status information"""
        try:
            response = requests.head(url, timeout=timeout, allow_redirects=True)
            return {
                "accessible": response.status_code < 400,
                "status_code": response.status_code,
                "response_time": response.elapsed.total_seconds(),
                "url": response.url
            }
        except requests.RequestException as e:
            return {
                "accessible": False,
                "error": str(e),
                "url": url
            }


class ValidationHelper:
    """Utility class for data validation"""

    @staticmethod
    def is_valid_email(email: str) -> bool:
        """Validate email format"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    @staticmethod
    def is_valid_phone(phone: str) -> bool:
        """Validate phone number format"""
        import re
        # Simple validation for international format
        pattern = r'^\+\d{10,15}$'
        return re.match(pattern, phone) is not None

    @staticmethod
    def is_valid_coordinates(lat: float, lng: float) -> bool:
        """Validate latitude and longitude"""
        return -90 <= lat <= 90 and -180 <= lng <= 180

    @staticmethod
    def is_valid_percentage(value: float) -> bool:
        """Validate percentage value (0-100)"""
        return 0 <= value <= 100

    @staticmethod
    def validate_required_fields(data: Dict[str, Any], required_fields: List[str]) -> List[str]:
        """Validate required fields in data dictionary"""
        missing_fields = []
        for field in required_fields:
            if field not in data or data[field] is None or str(data[field]).strip() == "":
                missing_fields.append(field)
        return missing_fields


class WaitHelper:
    """Utility class for wait operations"""

    @staticmethod
    def wait_for_condition(func, timeout: int = 30, interval: float = 0.5):
        """Wait for condition to be true"""
        start_time = time.time()
        while time.time() - start_time < timeout:
            if func():
                return True
            time.sleep(interval)
        return False

    @staticmethod
    def wait_for_file(file_path: str, timeout: int = 30) -> bool:
        """Wait for file to exist"""
        return WaitHelper.wait_for_condition(
            lambda: os.path.exists(file_path),
            timeout=timeout
        )

    @staticmethod
    def retry_function(func, max_attempts: int = 3, delay: float = 1.0):
        """Retry function execution"""
        last_exception = None
        for attempt in range(max_attempts):
            try:
                return func()
            except Exception as e:
                last_exception = e
                if attempt < max_attempts - 1:
                    time.sleep(delay)
        raise last_exception


class StringHelper:
    """Utility class for string operations"""

    @staticmethod
    def camel_to_snake(camel_string: str) -> str:
        """Convert camelCase to snake_case"""
        import re
        pattern = re.compile(r'(?<!^)(?=[A-Z])')
        return pattern.sub('_', camel_string).lower()

    @staticmethod
    def snake_to_camel(snake_string: str) -> str:
        """Convert snake_case to camelCase"""
        components = snake_string.split('_')
        return components[0] + ''.join(word.title() for word in components[1:])

    @staticmethod
    def truncate_string(text: str, max_length: int, suffix: str = "...") -> str:
        """Truncate string to max length"""
        if len(text) <= max_length:
            return text
        return text[:max_length - len(suffix)] + suffix

    @staticmethod
    def clean_string(text: str) -> str:
        """Clean string by removing extra whitespace"""
        return ' '.join(text.split())


class EnvironmentHelper:
    """Utility class for environment operations"""

    @staticmethod
    def get_env_var(var_name: str, default_value: str = "") -> str:
        """Get environment variable with default"""
        return os.getenv(var_name, default_value)

    @staticmethod
    def set_env_var(var_name: str, value: str) -> None:
        """Set environment variable"""
        os.environ[var_name] = value

    @staticmethod
    def is_ci_environment() -> bool:
        """Check if running in CI environment"""
        ci_vars = ['CI', 'CONTINUOUS_INTEGRATION', 'TRAVIS', 'CIRCLECI', 'GITHUB_ACTIONS']
        return any(os.getenv(var) for var in ci_vars)

    @staticmethod
    def get_project_root() -> Path:
        """Get project root directory"""
        current_path = Path(__file__).resolve()
        return current_path.parent.parent


class ScreenshotHelper:
    """Utility class for taking screenshots during tests"""

    @staticmethod
    def take_screenshot(driver, test_name: str, step_name: str = "", custom_path: str = None) -> str:
        """Take a screenshot and save it to the screenshots directory

        Args:
            driver: WebDriver instance
            test_name: Name of the test (usually request.node.name)
            step_name: Optional step name for more specific screenshot naming
            custom_path: Optional custom path to save screenshot

        Returns:
            str: Path where screenshot was saved
        """
        from utils.config import Config

        if custom_path:
            screenshot_path = Path(custom_path)
            screenshot_path.parent.mkdir(parents=True, exist_ok=True)
        else:
            # Create descriptive filename
            timestamp = datetime.now().strftime("%H%M%S")
            if step_name:
                filename = f"{test_name}_{step_name}_{timestamp}.png"
            else:
                filename = f"{test_name}_{timestamp}.png"
            screenshot_path = Config.SCREENSHOT_DIR / filename

        try:
            # Ensure directory exists
            screenshot_path.parent.mkdir(parents=True, exist_ok=True)

            # Take screenshot
            driver.save_screenshot(str(screenshot_path))
            print(f"Screenshot saved: {screenshot_path}")
            return str(screenshot_path)
        except Exception as e:
            error_msg = f"Failed to save screenshot: {e}"
            print(error_msg)
            return error_msg

    @staticmethod
    def take_screenshot_on_failure(driver, test_name: str) -> str:
        """Take screenshot specifically for test failures"""
        return ScreenshotHelper.take_screenshot(driver, test_name, "failure")

    @staticmethod
    def take_screenshot_on_success(driver, test_name: str) -> str:
        """Take screenshot specifically for test success (optional)"""
        return ScreenshotHelper.take_screenshot(driver, test_name, "success")

    @staticmethod
    def get_screenshot_count() -> int:
        """Get count of screenshots in the screenshots directory"""
        from utils.config import Config
        if Config.SCREENSHOT_DIR.exists():
            return len(list(Config.SCREENSHOT_DIR.glob("*.png")))
        return 0

    @staticmethod
    def clear_old_screenshots(days_old: int = 7) -> int:
        """Clear screenshots older than specified days

        Args:
            days_old: Number of days to keep screenshots

        Returns:
            int: Number of screenshots deleted
        """
        from utils.config import Config

        if not Config.SCREENSHOT_DIR.exists():
            return 0

        cutoff_date = datetime.now() - timedelta(days=days_old)
        deleted_count = 0

        for screenshot_file in Config.SCREENSHOT_DIR.glob("*.png"):
            if screenshot_file.stat().st_mtime < cutoff_date.timestamp():
                screenshot_file.unlink()
                deleted_count += 1

        if deleted_count > 0:
            print(f"Cleaned up {deleted_count} old screenshots")

        return deleted_count


def generate_test_user(role: str = "user") -> Dict[str, Any]:
    """Generate test user data"""
    return {
        "username": TestDataGenerator.generate_random_string(8, f"test_{role}_"),
        "email": TestDataGenerator.generate_random_email(),
        "password": "TestPass123!",
        "first_name": "Test",
        "last_name": f"{role.title()}",
        "phone": TestDataGenerator.generate_random_phone(),
        "role": role
    }


def generate_test_bin(location: str = "Test Location") -> Dict[str, Any]:
    """Generate test bin data"""
    return {
        "bin_id": TestDataGenerator.generate_bin_id(),
        "location": location,
        "latitude": TestDataGenerator.generate_random_coordinates()["latitude"],
        "longitude": TestDataGenerator.generate_random_coordinates()["longitude"],
        "capacity": random.randint(50, 200),
        "bin_type": random.choice(["recycling", "organic", "general"]),
        "status": "active"
    }


def generate_test_vehicle() -> Dict[str, Any]:
    """Generate test vehicle data"""
    return {
        "vehicle_id": TestDataGenerator.generate_vehicle_id(),
        "license_plate": f"TEST{random.randint(100, 999)}{random.choice(['ABC', 'XYZ'])}",
        "vehicle_type": random.choice(["truck", "van", "pickup"]),
        "capacity": random.randint(1000, 5000),
        "driver_name": f"Driver {TestDataGenerator.generate_random_string(5)}",
        "driver_phone": TestDataGenerator.generate_random_phone(),
        "status": "active"
    }
