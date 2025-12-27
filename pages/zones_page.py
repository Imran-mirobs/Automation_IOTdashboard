from selenium.webdriver.common.by import By

from selenium.webdriver.support.ui import WebDriverWait

from selenium.webdriver.support import expected_conditions as EC





class ZonesPage:

    CREATE_ZONE_BTN = (By.XPATH, "//button[contains(text(),'Create Zone')]")

    ZONE_NAME_INPUT = (By.XPATH, "//input[@placeholder='Zone Name']")

    OK_BTN = (By.XPATH, "//button[text()='OK']")

    MANAGE_BINS_BTN = (By.XPATH, "//button[contains(text(),'Manage Bins') or contains(text(),'Bins') or contains(@class,'manage') or contains(@id,'manage')]")

    MODAL = (By.XPATH, "//div[contains(@class,'modal')]")



    def __init__(self, driver):

        self.driver = driver

        self.wait = WebDriverWait(driver, 10)



    def create_zone(self, zone_name):
        print(f"Attempting to create zone: '{zone_name}'")

        # Wait for and click the Create Zone button
        try:
            create_btn = self.wait.until(EC.element_to_be_clickable(self.CREATE_ZONE_BTN))
            print("Found Create Zone button, clicking it")
            create_btn.click()
            time.sleep(1)  # Wait for modal to appear
        except Exception as e:
            print(f"Error finding Create Zone button: {e}")
            # Try alternative selectors
            try:
                alt_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(),'Create') and contains(text(),'Zone')]")
                if alt_buttons:
                    print(f"Found {len(alt_buttons)} alternative Create Zone buttons")
                    alt_buttons[0].click()
                    time.sleep(1)
                else:
                    raise Exception("No Create Zone button found")
            except Exception as e2:
                print(f"Error with alternative selector: {e2}")
                raise e

        # Wait for and fill the zone name input
        try:
            name_input = self.wait.until(EC.visibility_of_element_located(self.ZONE_NAME_INPUT))
            print("Found zone name input, entering name")
            name_input.send_keys(zone_name)
        except Exception as e:
            print(f"Error finding zone name input: {e}")
            raise e

        # Click the OK/Save button
        try:
            ok_buttons = self.driver.find_elements(*self.OK_BTN)
            for btn in ok_buttons:
                if btn.is_displayed() and btn.is_enabled():
                    print("Found OK button, clicking it")
                    btn.click()
                    time.sleep(2)  # Wait for zone creation to complete
                    print(f"Zone creation completed for: '{zone_name}'")
                    return True
            print("No suitable OK button found")
            return False
        except Exception as e:
            print(f"Error clicking OK button: {e}")
            return False



    def open_manage_bins(self):

        self.wait.until(EC.element_to_be_clickable(self.MANAGE_BINS_BTN)).click()



    def is_manage_bins_modal_open(self):

        return self.wait.until(EC.visibility_of_element_located(self.MODAL))
