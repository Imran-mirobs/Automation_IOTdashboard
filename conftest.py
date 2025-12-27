import pytest
import json
import os
from pathlib import Path
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from utils.config import Config
from utils.api_client import APIClient
from pages.login_page import LoginPage


@pytest.fixture(scope="session")
def config():
    """Load configuration for the test session"""
    Config.load_from_file()
    return Config


@pytest.fixture(scope="session")
def api_client(config):
    """Create API client for the test session"""
    client = APIClient()
    yield client
    client.session.close()


@pytest.fixture(scope="function")
def authenticated_api_client(api_client):
    """Create authenticated API client for tests that need authentication"""
    # Load test user credentials
    test_data_path = Path(__file__).parent / "test_data" / "users.json"
    with open(test_data_path, 'r') as f:
        users = json.load(f)

    valid_user = users['valid_user']

    # Login and set token
    response = api_client.post(
        f"{Config.API_BASE_URL}/auth/login",
        data={
            "username": valid_user['username'],
            "password": valid_user['password']
        }
    )

    if response.status_code == 200:
        token = response.json()['token']
        api_client.set_auth_token(token)

    yield api_client

    # Cleanup - logout if needed
    try:
        api_client.post(f"{Config.API_BASE_URL}/auth/logout")
    except:
        pass


@pytest.fixture(scope="function")
def driver(config):
    """Create WebDriver instance for UI tests"""
    browser = config.BROWSER.lower()
    driver = None

    if browser == "chrome":
        options = ChromeOptions()
        if config.HEADLESS:
            options.add_argument("--headless")
        options.add_argument(f"--window-size={config.WINDOW_SIZE}")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        # Additional options to handle slow page loads
        options.add_argument("--disable-web-security")
        options.add_argument("--allow-running-insecure-content")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-plugins")
        options.add_argument("--disable-images")
        options.add_argument("--disable-plugins-discovery")
        options.add_argument("--ignore-certificate-errors")
        options.add_argument("--ignore-ssl-errors")
        options.add_argument("--ignore-certificate-errors-spki-list")
        options.add_argument("--ignore-ssl-errors-ignore-untrusted")
        # Additional performance optimizations
        options.add_argument("--disable-background-timer-throttling")
        options.add_argument("--disable-backgrounding-occluded-windows")
        options.add_argument("--disable-renderer-backgrounding")
        options.add_argument("--disable-features=TranslateUI")
        options.add_argument("--disable-ipc-flooding-protection")
        options.add_argument("--disable-component-extensions-with-background-pages")
        options.add_argument("--no-default-browser-check")
        options.add_argument("--no-first-run")
        options.add_argument("--disable-default-apps")
        options.add_argument("--disable-sync")
        options.add_argument("--disable-translate")
        options.add_argument("--hide-scrollbars")
        options.add_argument("--metrics-recording-only")
        options.add_argument("--mute-audio")
        options.add_argument("--no-crash-upload")
        options.add_argument("--disable-logging")
        options.add_argument("--disable-dev-tools")
        # Experimental options for better stability
        options.add_experimental_option("useAutomationExtension", False)
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        driver = webdriver.Chrome(options=options)

    elif browser == "firefox":
        options = FirefoxOptions()
        if config.HEADLESS:
            options.add_argument("--headless")
        driver = webdriver.Firefox(options=options)

    elif browser == "edge":
        options = EdgeOptions()
        if config.HEADLESS:
            options.add_argument("--headless")
        driver = webdriver.Edge(options=options)

    else:
        raise ValueError(f"Unsupported browser: {browser}")

    # Set timeouts
    driver.implicitly_wait(config.IMPLICIT_WAIT)
    driver.set_page_load_timeout(config.PAGE_LOAD_TIMEOUT)

    yield driver

    # Cleanup
    if driver:
        driver.quit()


@pytest.fixture(scope="function")
def logged_in_driver(driver):
    """Create WebDriver instance with user already logged in"""
    from pages.login_page import LoginPage

    # Load test user credentials
    test_data_path = Path(__file__).parent / "test_data" / "users.json"
    with open(test_data_path, 'r') as f:
        users = json.load(f)

    valid_user = users['valid_user']

    # Login
    login_page = LoginPage(driver)
    login_page.navigate_to_login()
    login_page.enter_username(valid_user['username'])
    login_page.enter_password(valid_user['password'])
    login_page.click_login()

    # Wait for dashboard to load
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.by import By

    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "dashboard"))
    )

    yield driver


@pytest.fixture(scope="function")
def test_data():
    """Load test data for tests"""
    test_data_path = Path(__file__).parent / "test_data" / "users.json"
    with open(test_data_path, 'r') as f:
        data = json.load(f)
    return data


@pytest.fixture(autouse=True)
def setup_test_environment(request, config):
    """Setup test environment and handle test results"""
    # Create screenshots directory if needed
    if config.SCREENSHOT_ON_FAILURE:
        config.SCREENSHOT_DIR.mkdir(exist_ok=True)

    yield


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to capture test results"""
    outcome = yield
    rep = outcome.get_result()

    # Set a report attribute for each phase of a call
    setattr(item, f"rep_{rep.when}", rep)

    # Take screenshot on test failure
    if rep.when == "call" and rep.failed:
        try:
            # Get driver from test function arguments
            driver = None
            if hasattr(item, 'funcargs') and 'driver' in item.funcargs:
                driver = item.funcargs['driver']

            if driver:
                from utils.config import Config
                screenshot_path = Config.get_screenshot_path(item.name)
                try:
                    driver.save_screenshot(str(screenshot_path))
                    print(f"Screenshot saved: {screenshot_path}")
                except Exception as e:
                    print(f"Failed to save screenshot: {e}")
        except Exception as e:
            print(f"❌ Screenshot hook error: {e}")


def pytest_configure(config):
    """Configure pytest with custom markers"""
    config.addinivalue_line("markers", "ui: mark test as UI test")
    config.addinivalue_line("markers", "api: mark test as API test")
    config.addinivalue_line("markers", "smoke: mark test as smoke test")
    config.addinivalue_line("markers", "regression: mark test as regression test")
    config.addinivalue_line("markers", "slow: mark test as slow running")
    config.addinivalue_line("markers", "integration: mark test as integration test")


def pytest_collection_modifyitems(config, items):
    """Modify test collection based on configuration"""
    test_type = Config.TEST_TYPE.lower()

    selected_items = []
    deselected_items = []

    for item in items:
        # Check test type markers
        is_ui_test = "ui" in [mark.name for mark in item.iter_markers()]
        is_api_test = "api" in [mark.name for mark in item.iter_markers()]

        # If no specific markers, assume both UI and API
        if not is_ui_test and not is_api_test:
            is_ui_test = True
            is_api_test = True

        # Filter based on test type
        if test_type == "ui" and not is_ui_test:
            deselected_items.append(item)
            continue
        elif test_type == "api" and not is_api_test:
            deselected_items.append(item)
            continue

        selected_items.append(item)

    if deselected_items:
        config.hook.pytest_deselected(items=deselected_items)

    items[:] = selected_items


@pytest.hookimpl(optionalhook=True)
def pytest_html_results_summary(prefix, summary, postfix):
    """Add custom summary to HTML report"""
    prefix.extend([
        f"<h1>🔗 IoT Automation Test Report</h1>"
        f"<div class='subtitle'>SensIQ IoT Platform - Automated Testing Suite</div>"
        f"</div>"
    ])


def pytest_html_report_title(report):
    """Set HTML report title"""
    report.title = "🔗 IoT Automation Test Report - SensIQ Platform"


def pytest_configure(config):
    """Configure pytest with custom markers and metadata"""
    config.addinivalue_line("markers", "ui: mark test as UI test")
    config.addinivalue_line("markers", "api: mark test as API test")
    config.addinivalue_line("markers", "smoke: mark test as smoke test")
    config.addinivalue_line("markers", "regression: mark test as regression test")
    config.addinivalue_line("markers", "slow: mark test as slow running")
    config.addinivalue_line("markers", "integration: mark test as integration test")
    config.addinivalue_line("markers", "sanity: mark test as sanity test")

    # Add metadata to HTML report
    if not hasattr(config, '_metadata'):
        config._metadata = {}

    config._metadata.update({
        'Project': 'IoT Automation Framework',
        'Platform': 'SensIQ IoT Platform',
        'Base URL': Config.BASE_URL,
        'Browser': Config.BROWSER,
        'Test Environment': Config.ENVIRONMENT,
        'Framework': 'Selenium + Pytest',
        'Generated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'Test Suite': 'IoT UI Automation',
        'Version': '1.0.0'
    })


@pytest.fixture(scope="session", autouse=True)
def session_setup_teardown():
    """Session level setup and teardown"""
    print(f"\nStarting IoT Automation Test Session")
    print(f"Environment: {Config.ENVIRONMENT}")
    print(f"Test Type: {Config.TEST_TYPE}")
    print(f"Browser: {Config.BROWSER}")
    print(f"Base URL: {Config.BASE_URL}")

    yield

    print("\nIoT Automation Test Session Completed")


@pytest.fixture(scope="function", autouse=True)
def test_setup_teardown(request):
    """Test level setup and teardown"""
    print(f"\nStarting test: {request.node.name}")

    yield

    print(f"Completed test: {request.node.name}")


@pytest.fixture
def login(driver):
    """Login fixture for UI tests"""
    with open("test_data/users.json") as f:
        user = json.load(f)["admin_user"]

    login_page = LoginPage(driver)
    login_page.navigate_to_login()
    login_page.login(user["username"], user["password"])


# Custom command line options
def pytest_addoption(parser):
    """Add custom command line options"""
    parser.addoption(
        "--env", action="store", default="test",
        help="Environment to run tests against (test, staging, prod)"
    )
    parser.addoption(
        "--browser", action="store", default="chrome",
        help="Browser to use for UI tests (chrome, firefox, edge)"
    )
    parser.addoption(
        "--headless", action="store_true", default=False,
        help="Run browser in headless mode"
    )
    parser.addoption(
        "--test-type", action="store", default="all",
        help="Type of tests to run (ui, api, all)"
    )


def pytest_configure(config):
    """Configure pytest based on command line options"""
    # Set environment variables from command line
    if config.getoption("--env"):
        os.environ["ENVIRONMENT"] = config.getoption("--env")
    if config.getoption("--browser"):
        os.environ["BROWSER"] = config.getoption("--browser")
    if config.getoption("--headless"):
        os.environ["HEADLESS"] = "true"
    if config.getoption("--test-type"):
        os.environ["TEST_TYPE"] = config.getoption("--test-type")

    # Reload config with new environment variables
    Config.load_from_file()
