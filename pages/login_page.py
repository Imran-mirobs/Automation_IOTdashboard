from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from utils.config import Config
from utils.helpers import NetworkHelper
import time


class LoginPage:
    """Page Object Model for Login Page"""

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

        # Locators - Updated for https://vps.sensiq.in/login
        self.username_input = (By.XPATH, "//input[@placeholder='Enter your username']")
        self.password_input = (By.XPATH, "//input[@placeholder='Password']")
        self.terms_checkbox = (By.XPATH, "//input[@type='checkbox']")
        self.login_button = (By.XPATH, "//button[normalize-space()='Login']")
        self.logout_button = (By.ID, "logout-btn")
        self.error_message = (By.CLASS_NAME, "error-message")
        self.username_error = (By.ID, "username-error")
        self.password_error = (By.ID, "password-error")
        self.forgot_password_link = (By.ID, "forgot-password")

    def navigate_to_login(self, max_retries=3):
        """Navigate to login page with retry logic"""
        login_url = Config.BASE_URL if Config.BASE_URL.endswith('/login') else f"{Config.BASE_URL}/login"

        # Check URL accessibility before attempting navigation
        print(f"Checking URL accessibility: {login_url}")
        url_status = NetworkHelper.get_url_status(login_url, timeout=5)
        if not url_status["accessible"]:
            print(f"Warning: URL {login_url} may not be accessible. Status: {url_status}")
        else:
            print(f"URL {login_url} is accessible (status: {url_status.get('status_code', 'unknown')})")

        for attempt in range(max_retries):
            try:
                print(f"Attempting to navigate to login page (attempt {attempt + 1}/{max_retries}): {login_url}")
                self.driver.get(login_url)

                # Wait for page to be ready (check if body element exists)
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )

                # Additional check - wait for a key login element or just verify page loaded
                try:
                    WebDriverWait(self.driver, 5).until(
                        lambda driver: driver.execute_script("return document.readyState") == "complete"
                    )
                except:
                    pass  # Continue even if readyState check fails

                print(f"Successfully navigated to login page on attempt {attempt + 1}")
                return

            except (TimeoutException, WebDriverException) as e:
                print(f"Navigation attempt {attempt + 1} failed: {str(e)}")
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
                    print(f"Waiting {wait_time} seconds before retry...")
                    time.sleep(wait_time)

                    # Try refreshing the page on retry
                    try:
                        self.driver.refresh()
                    except:
                        pass
                else:
                    print(f"All {max_retries} navigation attempts failed")
                    raise e

    def enter_username(self, username):
        """Enter username"""
        username_field = self.wait.until(
            EC.presence_of_element_located(self.username_input)
        )
        username_field.clear()
        username_field.send_keys(username)

    def enter_password(self, password):
        """Enter password"""
        password_field = self.wait.until(
            EC.presence_of_element_located(self.password_input)
        )
        password_field.clear()
        password_field.send_keys(password)

    def click_login(self):
        """Click login button"""
        login_btn = self.wait.until(
            EC.element_to_be_clickable(self.login_button)
        )
        login_btn.click()

    def click_logout(self):
        """Click logout button"""
        logout_btn = self.wait.until(
            EC.element_to_be_clickable(self.logout_button)
        )
        logout_btn.click()

    def get_error_message(self):
        """Get error message text"""
        try:
            error_element = self.wait.until(
                EC.presence_of_element_located(self.error_message)
            )
            return error_element.text
        except:
            return ""

    def get_username_error(self):
        """Get username field error"""
        try:
            error_element = self.wait.until(
                EC.presence_of_element_located(self.username_error)
            )
            return error_element.text
        except:
            return ""

    def get_password_error(self):
        """Get password field error"""
        try:
            error_element = self.wait.until(
                EC.presence_of_element_located(self.password_error)
            )
            return error_element.text
        except:
            return ""

    def is_login_button_enabled(self):
        """Check if login button is enabled"""
        try:
            login_btn = self.wait.until(
                EC.presence_of_element_located(self.login_button)
            )
            return login_btn.is_enabled()
        except:
            return False

    def accept_terms_and_conditions(self):
        """Accept terms and conditions checkbox"""
        try:
            checkbox = self.wait.until(
                EC.element_to_be_clickable(self.terms_checkbox)
            )
            if not checkbox.is_selected():
                checkbox.click()
        except:
            # If checkbox is not found or already selected, continue
            pass

    def click_forgot_password(self):
        """Click forgot password link"""
        forgot_link = self.wait.until(
            EC.element_to_be_clickable(self.forgot_password_link)
        )
        forgot_link.click()

    def get_page_title(self):
        """Get page title"""
        return self.driver.title

    def is_login_page_loaded(self):
        """Check if login page is properly loaded"""
        try:
            self.wait.until(
                EC.presence_of_element_located(self.username_input)
            )
            self.wait.until(
                EC.presence_of_element_located(self.password_input)
            )
            self.wait.until(
                EC.presence_of_element_located(self.login_button)
            )
            return True
        except:
            return False

    def login(self, username, password):
        """Convenience method to perform complete login"""
        self.enter_username(username)
        self.enter_password(password)
        self.accept_terms_and_conditions()
        self.click_login()

    def get_current_url(self):
        """Get current URL"""
        return self.driver.current_url

    def wait_for_login_success(self):
        """Wait for successful login (dashboard load)"""
        self.wait.until(
            lambda driver: "dashboard" in driver.current_url.lower()
        )

    def wait_for_login_error(self):
        """Wait for login error to appear"""
        self.wait.until(
            EC.presence_of_element_located(self.error_message)
        )
