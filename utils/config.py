import os
import json
from pathlib import Path


class Config:
    """Configuration class for test automation"""

    # Base URLs
    BASE_URL = os.getenv("BASE_URL", "https://vps.sensiq.in")
    API_BASE_URL = os.getenv("API_BASE_URL", f"{BASE_URL}/api")
    BINS_URL = os.getenv("BINS_URL", f"{BASE_URL}/smart-bins")

    # Browser configuration
    BROWSER = os.getenv("BROWSER", "chrome")
    HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
    WINDOW_SIZE = os.getenv("WINDOW_SIZE", "1920x1080")

    # Timeouts (Optimized for speed)
    TIMEOUT = int(os.getenv("TIMEOUT", "5"))  # Reduced from 30s to 5s for WebDriverWait
    IMPLICIT_WAIT = int(os.getenv("IMPLICIT_WAIT", "3"))  # Reduced from 10s to 3s
    EXPLICIT_WAIT = int(os.getenv("EXPLICIT_WAIT", "5"))  # Reduced from 30s to 5s
    PAGE_LOAD_TIMEOUT = int(os.getenv("PAGE_LOAD_TIMEOUT", "30"))  # Reduced from 60s to 30s

    # Test data paths
    ROOT_DIR = Path(__file__).parent.parent
    TEST_DATA_DIR = ROOT_DIR / "test_data"
    UTILS_DIR = ROOT_DIR / "utils"
    PAGES_DIR = ROOT_DIR / "pages"
    TESTS_DIR = ROOT_DIR / "tests"

    # API configuration
    API_TIMEOUT = int(os.getenv("API_TIMEOUT", "30"))
    API_RETRY_COUNT = int(os.getenv("API_RETRY_COUNT", "3"))

    # Database configuration (if needed)
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "5432"))
    DB_NAME = os.getenv("DB_NAME", "iot_autotest")
    DB_USER = os.getenv("DB_USER", "test_user")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "test_pass")

    # Test environment
    ENVIRONMENT = os.getenv("ENVIRONMENT", "test")
    TEST_TYPE = os.getenv("TEST_TYPE", "all")  # ui, api, or all

    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "test_execution.log")

    # Screenshots
    SCREENSHOT_ON_FAILURE = os.getenv("SCREENSHOT_ON_FAILURE", "true").lower() == "true"
    SCREENSHOT_DIR = ROOT_DIR / "screenshots"

    # Reports
    HTML_REPORT = os.getenv("HTML_REPORT", "true").lower() == "true"
    JUNIT_REPORT = os.getenv("JUNIT_REPORT", "true").lower() == "true"
    ALLURE_REPORT = os.getenv("ALLURE_REPORT", "false").lower() == "true"

    # Parallel execution
    PARALLEL_WORKERS = int(os.getenv("PARALLEL_WORKERS", "2"))
    MAX_WORKERS = int(os.getenv("MAX_WORKERS", "4"))

    # Email configuration for notifications
    EMAIL_ENABLED = os.getenv("EMAIL_ENABLED", "false").lower() == "true"
    EMAIL_SMTP_SERVER = os.getenv("EMAIL_SMTP_SERVER", "smtp.gmail.com")
    EMAIL_SMTP_PORT = int(os.getenv("EMAIL_SMTP_PORT", "587"))
    EMAIL_USERNAME = os.getenv("EMAIL_USERNAME", "")
    EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")
    EMAIL_RECIPIENTS = os.getenv("EMAIL_RECIPIENTS", "").split(",")

    @classmethod
    def load_from_file(cls, config_file=None):
        """Load configuration from JSON file"""
        if config_file is None:
            config_file = cls.ROOT_DIR / "config.json"

        if config_file.exists():
            with open(config_file, 'r') as f:
                config_data = json.load(f)

            # Update class attributes with file values
            for key, value in config_data.items():
                if hasattr(cls, key.upper()):
                    setattr(cls, key.upper(), value)

    @classmethod
    def get_browser_options(cls):
        """Get browser options based on configuration"""
        options = []

        if cls.HEADLESS:
            options.append("--headless")

        if cls.WINDOW_SIZE:
            options.append(f"--window-size={cls.WINDOW_SIZE}")

        # Common options for stability
        options.extend([
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--disable-gpu",
            "--disable-extensions",
            "--disable-plugins",
            "--disable-images",  # Speed up tests
            "--disable-javascript",  # Enable if JS is needed
            "--disable-web-security",
            "--allow-running-insecure-content"
        ])

        return options

    @classmethod
    def get_chrome_options(cls):
        """Get Chrome-specific options"""
        from selenium.webdriver.chrome.options import Options
        options = Options()

        if cls.HEADLESS:
            options.add_argument("--headless")

        options.add_argument(f"--window-size={cls.WINDOW_SIZE}")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-plugins")

        return options

    @classmethod
    def get_firefox_options(cls):
        """Get Firefox-specific options"""
        from selenium.webdriver.firefox.options import Options
        options = Options()

        if cls.HEADLESS:
            options.add_argument("--headless")

        return options

    @classmethod
    def get_database_url(cls):
        """Get database connection URL"""
        return f"postgresql://{cls.DB_USER}:{cls.DB_PASSWORD}@{cls.DB_HOST}:{cls.DB_PORT}/{cls.DB_NAME}"

    @classmethod
    def is_ui_test_enabled(cls):
        """Check if UI tests should run"""
        return cls.TEST_TYPE in ["ui", "all"]

    @classmethod
    def is_api_test_enabled(cls):
        """Check if API tests should run"""
        return cls.TEST_TYPE in ["api", "all"]

    @classmethod
    def should_generate_html_report(cls):
        """Check if HTML reports should be generated"""
        return cls.HTML_REPORT

    @classmethod
    def should_generate_junit_report(cls):
        """Check if JUnit reports should be generated"""
        return cls.JUNIT_REPORT

    @classmethod
    def should_take_screenshot_on_failure(cls):
        """Check if screenshots should be taken on failure"""
        return cls.SCREENSHOT_ON_FAILURE

    @classmethod
    def get_screenshot_path(cls, test_name):
        """Get path for saving screenshots"""
        cls.SCREENSHOT_DIR.mkdir(exist_ok=True)
        return cls.SCREENSHOT_DIR / f"{test_name}.png"
