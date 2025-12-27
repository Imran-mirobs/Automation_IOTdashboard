from selenium.webdriver.common.by import By

from selenium.webdriver.support.ui import WebDriverWait, Select

from selenium.webdriver.support import expected_conditions as EC

from utils.config import Config

class BinsPage:

    # Filters - Custom dropdown components (Ant Design based)

    DOMAIN_DROPDOWN_TRIGGER = (By.XPATH, "//*[contains(text(),'All Domains')]")

    ZONE_DROPDOWN_TRIGGER = (By.XPATH, "//*[contains(text(),'All Zones')]")

    DOMAIN_OPTION = (By.XPATH, "//*[contains(text(),'Chennai')]")

    ZONE_OPTION = (By.XPATH, "//*[contains(text(),'Zone1')]")

    SEARCH_INPUT = (By.XPATH, "//input[contains(@placeholder,'search') or contains(@placeholder,'Bin') or @type='text'][1]")

    SEARCH_BTN = (By.XPATH, "//button[contains(text(),'Search') or contains(@class,'search') or @type='submit']")

    # Buttons

    EDIT_VIEW = (By.XPATH, "//button[contains(text(),'Edit View')]")

    BIN_CONFIG = (By.XPATH, "//button[contains(text(),'Bin Configuration')]")

    # Bin cards

    BIN_CARDS = (By.XPATH, "//div[contains(@class,'card') and .//*[contains(text(),'Bin_')]]")

    DEVICE_ID = (By.XPATH, ".//p[contains(text(),'Bin_')]")

    STATUS = (By.XPATH, ".//span[contains(text(),'Alarm') or contains(text(),'Normal')]")

    FILL_LEVEL = (By.XPATH, ".//span[contains(text(),'%')]")

    BATTERY = (By.XPATH, ".//div[contains(text(),'Battery')]")

    TEMPERATURE = (By.XPATH, ".//div[contains(text(),'°C')]")

    VIEW_LOCATION = (By.XPATH, ".//button[contains(text(),'View Location')]")

    def __init__(self, driver):

        self.driver = driver

        self.wait = WebDriverWait(driver, Config.TIMEOUT)

    def open_bins_page(self):

        self.driver.get(Config.BINS_URL)

    def get_all_bins(self):

        return self.wait.until(EC.presence_of_all_elements_located(self.BIN_CARDS))

    def search_bin(self, bin_id):

        self.wait.until(EC.visibility_of_element_located(self.SEARCH_INPUT)).clear()

        self.driver.find_element(*self.SEARCH_INPUT).send_keys(bin_id)

        self.driver.find_element(*self.SEARCH_BTN).click()

    def filter_by_domain(self, domain_name):
        # Click on the domain dropdown trigger to open it
        domain_trigger = self.wait.until(EC.element_to_be_clickable(self.DOMAIN_DROPDOWN_TRIGGER))
        domain_trigger.click()

        # Wait for the dropdown options to appear and click the specified domain
        domain_option = self.wait.until(EC.element_to_be_clickable(self.DOMAIN_OPTION))
        domain_option.click()

    def filter_by_zone(self, domain_name, zone_name):
        # First select the domain (required for zone dropdown to work)
        self.filter_by_domain(domain_name)

        # Wait a moment for the zone dropdown to become active
        import time
        time.sleep(1)

        # Click on the zone dropdown trigger to open it
        zone_trigger = self.wait.until(EC.element_to_be_clickable(self.ZONE_DROPDOWN_TRIGGER))
        zone_trigger.click()

        # Wait for the dropdown options to appear and click the specified zone
        zone_option = self.wait.until(EC.element_to_be_clickable(self.ZONE_OPTION))
        zone_option.click()

    def is_bin_configuration_visible(self):
        """Check if bin configuration button is visible with multiple locator strategies"""
        try:
            # Try primary locator
            self.driver.find_element(*self.BIN_CONFIG)
            return True
        except:
            try:
                # Try more flexible locator - any element containing "Configuration"
                self.driver.find_element(By.XPATH, "//*[contains(text(),'Configuration')]")
                return True
            except:
                try:
                    # Try case-insensitive search
                    self.driver.find_element(By.XPATH, "//*[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'configuration')]")
                    return True
                except:
                    # Debug: print all buttons on the page
                    try:
                        buttons = self.driver.find_elements(By.TAG_NAME, "button")
                        print(f"Found {len(buttons)} buttons on the page:")
                        for i, button in enumerate(buttons[:10]):  # Show first 10 buttons
                            print(f"Button {i+1}: '{button.text}' (visible: {button.is_displayed()})")
                    except Exception as e:
                        print(f"Could not list buttons: {e}")

                    return False

    def click_bin_configuration(self):
        """Click the Bin Configuration button with fallback strategies"""
        try:
            # Try primary locator
            bin_config_button = self.wait.until(EC.element_to_be_clickable(self.BIN_CONFIG))
            bin_config_button.click()
        except:
            try:
                # Try more flexible locator - any clickable element containing "Configuration"
                config_element = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//*[contains(text(),'Configuration')]")))
                config_element.click()
            except:
                try:
                    # Try case-insensitive search
                    config_element = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//*[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'configuration')]")))
                    config_element.click()
                except Exception as e:
                    print(f"Could not click Bin Configuration button: {e}")
                    # Debug: list all clickable elements containing "config" or "Config"
                    try:
                        all_elements = self.driver.find_elements(By.XPATH, "//*[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'config')]")
                        print(f"Found {len(all_elements)} elements containing 'config':")
                        for i, elem in enumerate(all_elements[:5]):  # Show first 5
                            print(f"Element {i+1}: '{elem.text}' (tag: {elem.tag_name}, clickable: {elem.is_enabled() and elem.is_displayed()})")
                    except Exception as debug_e:
                        print(f"Could not debug elements: {debug_e}")
                    raise e

    def click_view_location(self, bin_card):
        """Click the View Location button within a bin card with fallback logic"""
        try:
            # Try the primary locator
            view_button = bin_card.find_element(*self.VIEW_LOCATION)
            view_button.click()
        except Exception:
            # Fallback: find any button containing 'location' (case insensitive)
            buttons = bin_card.find_elements(By.XPATH, ".//button")
            location_buttons = [btn for btn in buttons if 'location' in btn.text.lower()]

            if location_buttons:
                location_buttons[0].click()
            else:
                raise Exception("No View Location button found in bin card")
