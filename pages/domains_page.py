import time

from selenium.webdriver.common.by import By

from selenium.webdriver.support.ui import WebDriverWait

from selenium.webdriver.support import expected_conditions as EC





class DomainsPage:

    URL = "/domain-management"



    CREATE_DOMAIN_BTN = (By.XPATH, "//button[contains(text(),'Create Domain')]")

    DOMAIN_ROWS = (By.XPATH, "//table/tbody/tr")

    DOMAIN_NAME_INPUT = (By.XPATH, "//div[contains(@class,'ant-modal')]//input[@placeholder='Domain Name']")

    DOMAIN_DESC_INPUT = (By.XPATH, "//div[contains(@class,'ant-modal')]//textarea")

    OK_BTN = (By.XPATH, "//button[contains(text(),'OK') or contains(text(),'Save') or contains(text(),'Submit') or contains(text(),'Create') or contains(@class,'ok') or contains(@class,'submit')]")

    ERROR_MSG = (By.XPATH, "//*[contains(@class,'error')]")

    # Edit domain selectors
    EDIT_DOMAIN_BTN = (By.XPATH, "//button[contains(text(),'Edit') or contains(@title,'Edit') or contains(@class,'edit')]")
    EDIT_MODAL_TITLE = (By.XPATH, "//*[contains(text(),'Edit Domain') or contains(text(),'Update Domain')]")

    # Delete domain selectors
    DELETE_DOMAIN_BTN = (By.XPATH, "//button[contains(text(),'Delete') or contains(@title,'Delete') or contains(@class,'delete')]")
    CONFIRM_DELETE_BTN = (By.XPATH, "//button[contains(text(),'Confirm') or contains(text(),'Delete') or contains(text(),'Yes') or contains(@class,'confirm')]")
    CANCEL_DELETE_BTN = (By.XPATH, "//button[contains(text(),'Cancel') or contains(text(),'No') or contains(@class,'cancel')]")

    # Zone count selectors
    ZONE_COUNT_DISPLAY = (By.XPATH, "//*[contains(text(),'Zones:') or contains(text(),'Zone Count:') or contains(@class,'zone-count')]")

    # Action menu selectors
    ACTION_MENU_BTN = (By.XPATH, "//button[contains(@class,'action') or contains(@class,'menu') or contains(text(),'...') or contains(text(),'⋮') or contains(text(),'⋯')]")
    RENAME_DOMAIN_BTN = (By.XPATH, "//button[contains(text(),'Rename Domain') or contains(text(),'Rename') or contains(@title,'Rename Domain')]")
    VIEW_ZONES_BTN = (By.XPATH, "//button[contains(text(),'View Zones') or contains(text(),'View Zone') or contains(@title,'View Zones')]")



    def __init__(self, driver):

        self.driver = driver

        self.wait = WebDriverWait(driver, 3)  # Reduced from 10s to 3s for better performance



    def open_domains_page(self):

        self.driver.get(self.driver.current_url.split("/dashboard")[0] + self.URL)



    def is_domain_list_displayed(self):

        return len(self.driver.find_elements(*self.DOMAIN_ROWS)) > 0



    def click_create_domain(self):
        # Ensure we're on the domains page and wait for it to load
        self.wait.until(lambda d: "domain" in d.current_url.lower())

        # Check if any modals are still open and try to close them first
        try:
            open_modals = self.driver.find_elements(By.XPATH, "//div[contains(@class,'ant-modal') and not(contains(@class,'ant-modal-mask-hidden'))]")
            if open_modals:
                print(f"Found {len(open_modals)} open modals, attempting to close them")
                # Try to close modals
                close_buttons = self.driver.find_elements(By.XPATH, "//button[contains(@class,'ant-modal-close') or contains(@aria-label,'Close')]")
                for close_btn in close_buttons:
                    if close_btn.is_displayed():
                        try:
                            close_btn.click()
                            print("Closed a modal")
                            break
                        except Exception as e:
                            print(f"Could not close modal: {e}")
                            continue
        except Exception as e:
            print(f"Error checking for open modals: {e}")

        # Find the Create Domain button by iterating through all buttons
        # This handles dynamic content that may cause StaleElementReferenceException
        max_attempts = 2  # Reduced from 5 to 2 for better performance
        for attempt in range(max_attempts):
            try:
                buttons = self.driver.find_elements(By.TAG_NAME, 'button')
                print(f"Attempt {attempt + 1}: Found {len(buttons)} buttons on page")
                for button in buttons:
                    try:
                        text = button.text.strip()
                        is_displayed = button.is_displayed()
                        is_enabled = button.is_enabled()
                        print(f"  Button: text='{text}', displayed={is_displayed}, enabled={is_enabled}")
                        if 'Create Domain' in text and is_displayed and is_enabled:
                            print(f"Found Create Domain button: '{text}'")
                            # Wait for the button to be clickable and click it
                            self.wait.until(EC.element_to_be_clickable(button))
                            button.click()
                            # Wait for modal to appear
                            self.wait.until(EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'ant-modal') and not(contains(@class,'ant-modal-mask-hidden'))]")))
                            return
                    except Exception as e:
                        print(f"Error checking button: {e}")
                        # Element became stale, continue to next button
                        continue
                # If we get here, no suitable button was found, wait a bit and retry
                print(f"No Create Domain button found in attempt {attempt + 1}, waiting...")
                # Removed sleep - using implicit waits instead
            except Exception as e:
                print(f"Error in attempt {attempt + 1}: {e}")
                # Removed sleep - using implicit waits instead

        # Fallback to original XPath if not found after retries
        print("Using fallback XPath selector for Create Domain button")
        try:
            create_btn = self.wait.until(EC.element_to_be_clickable(self.CREATE_DOMAIN_BTN))
            print(f"Found Create Domain button with fallback selector: '{create_btn.text}'")
            create_btn.click()
            # Wait for modal to appear
            self.wait.until(EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'ant-modal') and not(contains(@class,'ant-modal-mask-hidden'))]")))
        except Exception as e:
            print(f"Fallback selector also failed: {e}")
            # Last resort: try to find any button containing "Create"
            try:
                all_buttons = self.driver.find_elements(By.TAG_NAME, 'button')
                for btn in all_buttons:
                    if btn.is_displayed() and 'Create' in btn.text:
                        print(f"Last resort: clicking button with text '{btn.text}'")
                        btn.click()
                        # Wait for modal to appear
                        self.wait.until(EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'ant-modal') and not(contains(@class,'ant-modal-mask-hidden'))]")))
                        return
            except Exception as e2:
                print(f"Last resort also failed: {e2}")
                raise e



    def create_domain(self, name, description=""):
        print(f"Creating domain: '{name}' with description: '{description}'")

        self.click_create_domain()

        # Wait for the modal to appear before trying to access input fields
        try:
            # Wait for modal container to appear and be visible
            self.wait.until(EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'ant-modal') and contains(@class,'ant-modal-mask')]")))
            print("Modal appeared after clicking Create Domain")
            # Modal content should render with WebDriverWait - no sleep needed
        except Exception as e:
            print(f"Warning: Could not detect modal appearance: {e}")
            # Try alternative modal detection
            try:
                self.wait.until(lambda d: len(d.find_elements(By.XPATH, "//div[contains(@class,'ant-modal')]")) > 0)
                print("Modal detected with alternative method")
                # Modal content should render with WebDriverWait - no sleep needed
            except Exception as e2:
                print(f"Still could not detect modal: {e2}")

        # Wait for and fill the name input with increased timeout and multiple fallback strategies
        name_input = None
        try:
            # First try: Original XPath within modal
            name_input = self.wait.until(EC.visibility_of_element_located(self.DOMAIN_NAME_INPUT))
            print(f"Found domain name input using modal XPath")
        except Exception as e:
            print(f"Primary XPath failed: {e}")
            # Second try: Find any input with the correct placeholder (more robust after page changes)
            try:
                name_input = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//input[@placeholder='Domain Name']")))
                print(f"Found domain name input using fallback placeholder XPath")
            except Exception as e2:
                print(f"Fallback placeholder XPath also failed: {e2}")
                # Third try: Find any visible input that might be the domain name input
                try:
                    all_inputs = self.driver.find_elements(By.TAG_NAME, 'input')
                    print(f"Found {len(all_inputs)} input elements on page, searching for domain input:")
                    for i, inp in enumerate(all_inputs):
                        try:
                            placeholder = inp.get_attribute('placeholder') or ''
                            input_type = inp.get_attribute('type') or ''
                            is_visible = inp.is_displayed()
                            print(f"  Input {i}: placeholder='{placeholder}', type='{input_type}', visible={is_visible}")
                            if placeholder == 'Domain Name' and is_visible:
                                name_input = inp
                                print(f"Found domain name input by enumeration: Input {i}")
                                break
                        except Exception as inp_e:
                            print(f"  Input {i}: could not read attributes: {inp_e}")
                            continue

                    if not name_input:
                        print("Could not find domain name input with any method")
                        raise Exception("Domain name input field not found with any detection method")
                except Exception as e3:
                    print(f"Error during input enumeration: {e3}")
                    raise e

        if name_input:
            name_input.send_keys(name)
            print(f"Entered domain name: '{name}'")
        else:
            raise Exception("Failed to locate domain name input field")

        if description:
            desc_input = self.driver.find_element(*self.DOMAIN_DESC_INPUT)
            desc_input.send_keys(description)
            print(f"Entered description: '{description}'")

        # Wait for the create modal to be fully loaded and find the submit button within it
        max_attempts = 5
        for attempt in range(max_attempts):
            try:
                # Look for buttons specifically in modal contexts or with specific classes
                modal_buttons = self.driver.find_elements(By.XPATH, "//div[contains(@class,'ant-modal')]//button | //div[contains(@class,'modal')]//button")
                regular_buttons = self.driver.find_elements(By.TAG_NAME, 'button')

                # Check modal buttons first
                all_buttons_to_check = modal_buttons + regular_buttons

                for button in all_buttons_to_check:
                    try:
                        if button.is_displayed() and button.is_enabled():
                            text = button.text.strip().lower()
                            classes = button.get_attribute('class') or ''
                            print(f"Checking button: text='{button.text}', classes='{classes}'")

                            # Look for submit buttons in modals - these typically have primary styling
                            if (any(word in text for word in ['ok', 'save', 'submit', 'create']) or
                                'ant-btn-primary' in classes or 'btn-primary' in classes):
                                print(f"Attempting to click button with text: '{button.text}'")
                                # Try to scroll to the button if needed
                                self.driver.execute_script("arguments[0].scrollIntoView(true);", button)
                                button.click()
                                # Wait for the domain to be created and any notifications to appear
                                # Using WebDriverWait instead of sleep

                                # Check for any error messages that might have appeared
                                error_msg = self.get_error_message()
                                if error_msg:
                                    print(f"Error message after domain creation: '{error_msg}'")
                                    return False

                                print(f"Domain creation completed for: '{name}'")
                                return True
                    except Exception as e:
                        print(f"Error clicking button '{button.text}': {e}")
                        continue
                # Removed sleep - using implicit waits
            except Exception as e:
                print(f"Error in create attempt {attempt + 1}: {e}")
                # Removed sleep - using implicit waits

        # Fallback to original selector
        try:
            print("Using fallback selector for create button")
            self.wait.until(EC.element_to_be_clickable(self.OK_BTN)).click()
            # Wait for modal to close instead of fixed sleep
            self.wait.until(EC.invisibility_of_element_located((By.XPATH, "//div[contains(@class,'ant-modal') and not(contains(@class,'ant-modal-mask-hidden'))]")))

            # Check if any modals are still open and try to close them
            try:
                modal_close_buttons = self.driver.find_elements(By.XPATH, "//button[contains(@class,'ant-modal-close') or contains(@class,'modal-close') or contains(@aria-label,'Close')]")
                for close_btn in modal_close_buttons:
                    if close_btn.is_displayed():
                        print("Found modal close button, clicking it")
                        close_btn.click()
                        break
            except Exception as e:
                print(f"Error closing modal: {e}")

            print(f"Domain creation completed (fallback) for: '{name}'")
            return True
        except Exception as e:
            print(f"Domain creation failed for: '{name}': {e}")
            return False



    def is_domain_present(self, domain_name):
        # Domains are displayed in div elements, not table rows
        # Look for any element containing the domain name
        elements = self.driver.find_elements(By.XPATH, f"//*[contains(text(), '{domain_name}')]")

        print(f"Looking for domain '{domain_name}', found {len(elements)} elements containing this text")

        # Filter out error messages that might also contain the domain name
        valid_elements = []
        for element in elements:
            text = element.text
            print(f"Element text: '{text}'")
            if domain_name in text and "already exists" not in text.lower() and "blocked" not in text.lower():
                valid_elements.append(element)
                print(f"Valid element found: '{text}'")

        # Return true if we found at least one valid element
        result = len(valid_elements) > 0
        print(f"is_domain_present('{domain_name}') returning: {result}")
        return result



    def get_error_message(self):
        """Get error message from the page, trying multiple selectors"""
        try:
            # Try the original selector first - no sleep needed
            error_elements = self.driver.find_elements(*self.ERROR_MSG)
            if error_elements:
                text = error_elements[0].text.strip()
                if text:
                    print(f"Found error message with original selector: '{text}'")
                    return text

            # Try broader error message selectors
            error_selectors = [
                (By.XPATH, "//*[contains(@class,'ant-notification')]"),  # Ant Design notifications
                (By.XPATH, "//*[contains(@class,'notification')]"),
                (By.XPATH, "//*[contains(@class,'alert')]"),
                (By.XPATH, "//*[contains(@class,'message')]"),
                (By.XPATH, "//*[contains(text(),'already exists')]"),
                (By.XPATH, "//*[contains(text(),'duplicate')]"),
                (By.XPATH, "//*[contains(text(),'error')]"),
                (By.XPATH, "//*[contains(text(),'Error')]"),
                (By.XPATH, "//div[contains(@role,'alert')]"),
                (By.XPATH, "//div[contains(@class,'ant-message')]"),
                # Add more specific selectors for common UI frameworks
                (By.XPATH, "//div[contains(@class,'ant-form-item-explain-error')]"),  # Ant Design form errors
                (By.XPATH, "//div[contains(@class,'error-message')]"),
                (By.XPATH, "//span[contains(@class,'error')]"),
                (By.XPATH, "//p[contains(@class,'error')]"),
                (By.XPATH, "//div[contains(@class,'toast-error')]"),
                (By.XPATH, "//div[contains(@class,'snackbar-error')]"),
                # Look for modal/dialog error messages
                (By.XPATH, "//div[contains(@class,'modal')]//*[contains(text(),'already exists')]"),
                (By.XPATH, "//div[contains(@class,'dialog')]//*[contains(text(),'already exists')]"),
                # Check for any visible text containing error keywords
                (By.XPATH, "//*[contains(text(),'already exists') or contains(text(),'duplicate') or contains(text(),'error') or contains(text(),'Error')]"),
            ]

            for by, selector in error_selectors:
                try:
                    elements = self.driver.find_elements(by, selector)
                    for elem in elements:
                        if elem.is_displayed():
                            text = elem.text.strip()
                            if text and ('already exists' in text.lower() or 'duplicate' in text.lower() or 'error' in text.lower()):
                                print(f"Found error message with selector '{selector}': '{text}'")
                                return text
                except Exception as e:
                    print(f"Error checking selector {selector}: {e}")
                    continue

            # Additional check: look for specific error message elements that might be dynamic
            # Only check elements that are likely to contain actual error messages
            try:
                # Look for elements that are specifically error-related (not navigation or general content)
                error_indicators = [
                    (By.XPATH, "//div[contains(@class,'ant-form-item-explain-error')]"),  # Ant Design form errors
                    (By.XPATH, "//div[contains(@class,'error-message')]"),
                    (By.XPATH, "//span[contains(@class,'error')]"),
                    (By.XPATH, "//p[contains(@class,'error')]"),
                    (By.XPATH, "//div[contains(@class,'toast-error')]"),
                    (By.XPATH, "//div[contains(@class,'snackbar-error')]"),
                    (By.XPATH, "//div[contains(@class,'alert-error')]"),
                    (By.XPATH, "//div[contains(@role,'alert') and contains(@class,'error')]"),
                    # Look for modal/dialog error messages specifically
                    (By.XPATH, "//div[contains(@class,'ant-modal')]//*[contains(text(),'already exists')]"),
                    (By.XPATH, "//div[contains(@class,'modal')]//*[contains(text(),'already exists')]"),
                    (By.XPATH, "//div[contains(@class,'ant-modal')]//*[contains(text(),'duplicate')]"),
                    (By.XPATH, "//div[contains(@class,'modal')]//*[contains(text(),'duplicate')]"),
                ]

                for by, selector in error_indicators:
                    try:
                        elements = self.driver.find_elements(by, selector)
                        for elem in elements:
                            if elem.is_displayed():
                                text = elem.text.strip()
                                if text:
                                    print(f"Found error message with specific selector '{selector}': '{text}'")
                                    return text
                    except Exception as e:
                        print(f"Error checking specific error selector {selector}: {e}")
                        continue
            except Exception as e:
                print(f"Error checking specific error indicators: {e}")

            print("No error message found with any selector")
            return ""
        except Exception as e:
            print(f"Error in get_error_message: {e}")
            return ""

    def edit_domain(self, old_domain_name, new_domain_name, new_description=""):
        """Edit an existing domain by finding its row and clicking 'Rename Domain' in actions menu"""
        try:
            # Find the domain row containing the specific domain name
            domain_rows = self.driver.find_elements(By.XPATH, f"//tr[contains(.,'{old_domain_name}')]")

            if not domain_rows:
                print(f"Domain '{old_domain_name}' not found in table rows")
                return False

            # Get the first matching row
            domain_row = domain_rows[0]

            # Look for the three action buttons in the row: View Zones (primary), Rename Domain (default/outlined), Delete (dangerous)
            # Based on the CSS classes observed, the rename button is the second one (index 1) with default/outlined styling

            all_buttons_in_row = domain_row.find_elements(By.XPATH, ".//button")

            if len(all_buttons_in_row) < 3:
                print(f"Expected at least 3 buttons in row, but found {len(all_buttons_in_row)}")
                return False

            # The rename domain button should be the second button (index 1) - the default/outlined one
            rename_button = all_buttons_in_row[1]

            print(f"Found {len(all_buttons_in_row)} buttons in row. Using button at index 1 (0-based) as rename button")
            print(f"Rename button classes: '{rename_button.get_attribute('class')}'")

            if rename_button.is_displayed() and rename_button.is_enabled():
                rename_button.click()
                print("Clicked rename button, waiting for modal...")
                # Wait for modal to open
                self.wait.until(EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'ant-modal') and not(contains(@class,'ant-modal-mask-hidden'))]")))
            else:
                print("Rename button not displayed or not enabled")
                return False

            # Check if edit modal opened - try multiple ways to detect it
            modal_opened = False
            try:
                # First try the specific edit modal title
                self.wait.until(EC.visibility_of_element_located(self.EDIT_MODAL_TITLE))
                print("Edit modal opened successfully (found title)")
                modal_opened = True
            except:
                print("Edit modal title not found, trying alternative detection...")

            # If title not found, try to detect modal by looking for input fields or modal containers
            if not modal_opened:
                try:
                    # Look for modal container or input fields that should be visible in edit modal
                    modal_selectors = [
                        (By.XPATH, "//div[contains(@class,'ant-modal') and contains(@class,'ant-modal-mask-hidden')=false]"),
                        (By.XPATH, "//div[contains(@class,'modal') and contains(@style,'display: block')]"),
                        (By.XPATH, "//input[@placeholder='Domain Name']"),  # The name input should be visible
                        (By.XPATH, "//textarea"),  # The description textarea should be visible
                    ]

                    for by, selector in modal_selectors:
                        try:
                            elements = self.driver.find_elements(by, selector)
                            for elem in elements:
                                if elem.is_displayed():
                                    print(f"Found modal element with selector: {selector}")
                                    modal_opened = True
                                    break
                            if modal_opened:
                                break
                        except:
                            continue

                except Exception as e:
                    print(f"Error checking for modal: {e}")

            if not modal_opened:
                print("Edit modal did not open - no modal elements found")
                return False

            # Update domain name
            name_input = self.wait.until(EC.visibility_of_element_located(self.DOMAIN_NAME_INPUT))
            current_value = name_input.get_attribute('value')
            print(f"Current domain name input value: '{current_value}'")

            # Clear the input field more thoroughly
            name_input.click()  # Focus the field
            name_input.clear()
            # If clear didn't work, try sending Ctrl+A + Delete
            if name_input.get_attribute('value'):
                from selenium.webdriver.common.keys import Keys
                name_input.send_keys(Keys.CONTROL + 'a')  # Select all
                name_input.send_keys(Keys.DELETE)  # Delete selected text

            name_input.send_keys(new_domain_name)
            updated_value = name_input.get_attribute('value')
            print(f"Updated domain name input value: '{updated_value}'")

            # Update description if provided
            if new_description:
                desc_input = self.driver.find_element(*self.DOMAIN_DESC_INPUT)
                current_desc = desc_input.get_attribute('value')
                print(f"Current description value: '{current_desc}'")

                # Clear the description field more thoroughly
                desc_input.click()  # Focus the field
                desc_input.clear()
                # If clear didn't work, try sending Ctrl+A + Delete
                if desc_input.get_attribute('value'):
                    desc_input.send_keys(Keys.CONTROL + 'a')  # Select all
                    desc_input.send_keys(Keys.DELETE)  # Delete selected text

                desc_input.send_keys(new_description)
                updated_desc = desc_input.get_attribute('value')
                print(f"Updated description value: '{updated_desc}'")

            # Save changes
            save_result = self.save_domain_changes()
            if save_result:
                print("Save operation completed successfully")
                # Changes should be reflected through WebDriverWait - no sleep needed
                return True
            else:
                print("Save operation failed")
                return False
        except Exception as e:
            print(f"Error editing domain: {e}")
            return False

    def save_domain_changes(self):
        """Save domain changes by clicking OK/Save button"""
        max_attempts = 3
        for attempt in range(max_attempts):
            try:
                buttons = self.driver.find_elements(By.TAG_NAME, 'button')
                for button in buttons:
                    try:
                        text = button.text.strip().lower()
                        if any(word in text for word in ['ok', 'save', 'update', 'submit']) and button.is_displayed() and button.is_enabled():
                            print(f"Found save button with text: '{button.text}'")
                            self.wait.until(EC.element_to_be_clickable(button))
                            button.click()
                            # Wait for modal to close (save operation complete)
                            self.wait.until(EC.invisibility_of_element_located((By.XPATH, "//div[contains(@class,'ant-modal') and not(contains(@class,'ant-modal-mask-hidden'))]")))
                            return True
                    except Exception as e:
                        print(f"Error clicking save button: {e}")
                        continue
                # Removed sleep - using implicit waits
            except Exception as e:
                print(f"Error in save attempt {attempt + 1}: {e}")
                # Removed sleep - using implicit waits

        # Fallback to original selector
        try:
            print("Using fallback selector for save button")
            self.wait.until(EC.element_to_be_clickable(self.OK_BTN)).click()
            # Wait for modal to close (save operation complete)
            self.wait.until(EC.invisibility_of_element_located((By.XPATH, "//div[contains(@class,'ant-modal') and not(contains(@class,'ant-modal-mask-hidden'))]")))
            return True
        except Exception as e:
            print(f"Fallback save failed: {e}")
            return False

    def delete_domain(self, domain_name):
        """Delete a domain by finding its row and clicking the delete button in that row"""
        try:
            # Find the domain row containing the specific domain name
            domain_rows = self.driver.find_elements(By.XPATH, f"//tr[contains(.,'{domain_name}')]")

            if not domain_rows:
                print(f"Domain '{domain_name}' not found in table rows")
                return False

            # Get the first matching row
            domain_row = domain_rows[0]

            # Find delete button specifically within this row
            # Look for the three action buttons in the row: View Zones (primary), Rename Domain (default/outlined), Delete (dangerous)
            # Based on the CSS classes observed, the delete button is the third one (index 2) with danger/destructive styling

            all_buttons_in_row = domain_row.find_elements(By.XPATH, ".//button")

            if len(all_buttons_in_row) < 3:
                print(f"Expected at least 3 buttons in row for domain '{domain_name}', but found {len(all_buttons_in_row)}")
                return False

            # The delete domain button should be the third button (index 2) - the danger/destructive one
            delete_button = all_buttons_in_row[2]

            print(f"Found {len(all_buttons_in_row)} buttons in row. Using button at index 2 (0-based) as delete button")
            print(f"Delete button classes: '{delete_button.get_attribute('class')}'")

            if delete_button.is_displayed() and delete_button.is_enabled():
                delete_button.click()
                # Wait for confirmation modal to appear
                self.wait.until(EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'ant-modal') and not(contains(@class,'ant-modal-mask-hidden'))]")))

                # Look for confirmation modal and confirm deletion
                try:
                    # Modal should already be visible from previous WebDriverWait

                    # Try multiple selectors for confirm button, prioritizing buttons within modals
                    confirm_selectors = [
                        # First priority: buttons specifically in modal contexts
                        (By.XPATH, "//div[contains(@class,'ant-modal')]//button[contains(text(),'Delete') or contains(text(),'Yes') or contains(text(),'Confirm')]"),
                        (By.XPATH, "//div[contains(@class,'modal')]//button[contains(text(),'Delete') or contains(text(),'Yes') or contains(text(),'Confirm')]"),
                        # Second priority: any visible delete/confirm buttons (but not the original row button)
                        (By.XPATH, "//button[contains(text(),'Delete') and not(ancestor::tr) and not(ancestor::tbody)]"),
                        (By.XPATH, "//button[contains(text(),'Yes') and not(ancestor::tr) and not(ancestor::tbody)]"),
                        # Third priority: dangerous buttons in modals
                        (By.XPATH, "//div[contains(@class,'ant-modal')]//button[contains(@class,'ant-btn-dangerous')]"),
                        (By.XPATH, "//div[contains(@class,'modal')]//button[contains(@class,'btn-danger')]"),
                        # Fallback: original selectors
                        (By.XPATH, "//button[contains(text(),'Confirm') or contains(text(),'Delete') or contains(text(),'Yes') or contains(text(),'OK')]"),
                        self.CONFIRM_DELETE_BTN
                    ]

                    for by, selector in confirm_selectors:
                        try:
                            confirm_buttons = self.driver.find_elements(by, selector)
                            for confirm_btn in confirm_buttons:
                                if confirm_btn.is_displayed() and confirm_btn.is_enabled():
                                    # Additional check: make sure this button is not the original delete button in the row
                                    # by checking if it's within a modal or not within a table row
                                    try:
                                        # Check if button is within a modal
                                        modal_ancestor = confirm_btn.find_element(By.XPATH, "ancestor::div[contains(@class,'ant-modal')]")
                                        is_in_modal = True
                                    except:
                                        is_in_modal = False

                                    try:
                                        # Check if button is within a table row (which would be the original delete button)
                                        row_ancestor = confirm_btn.find_element(By.XPATH, "ancestor::tr")
                                        is_in_row = True
                                    except:
                                        is_in_row = False

                                    # Only click if it's in a modal and not in a table row, or if it's clearly a modal button
                                    if is_in_modal or not is_in_row:
                                        print(f"Clicking confirm button with text: '{confirm_btn.text}' (in modal: {is_in_modal}, in row: {is_in_row})")
                                        # Try to scroll the button into view and wait for it to be clickable
                                        self.driver.execute_script("arguments[0].scrollIntoView(true);", confirm_btn)
                                        self.wait.until(EC.element_to_be_clickable(confirm_btn))
                                        confirm_btn.click()
                                        # Wait for modal to close instead of fixed sleep
                                        self.wait.until(EC.invisibility_of_element_located((By.XPATH, "//div[contains(@class,'ant-modal') and not(contains(@class,'ant-modal-mask-hidden'))]")))
                                        return True
                        except Exception as e:
                            print(f"Error with confirm selector {selector}: {e}")
                            continue

                    print("No suitable confirm button found")
                    return False

                except Exception as e:
                    print(f"Error during confirmation: {e}")
                    return False
            else:
                print("Delete button not displayed or not enabled")
                return False

        except Exception as e:
            print(f"Error deleting domain '{domain_name}': {e}")
            return False

    def cancel_delete_domain(self):
        """Cancel domain deletion by clicking cancel button"""
        try:
            cancel_buttons = self.driver.find_elements(*self.CANCEL_DELETE_BTN)
            for button in cancel_buttons:
                if button.is_displayed() and button.is_enabled():
                    button.click()
                    return True
            return False
        except Exception as e:
            print(f"Error canceling delete: {e}")
            return False

    def view_zones(self, domain_name):
        """Navigate to zones page for a specific domain by clicking the View Zones button"""
        try:
            # Find the domain row containing the specific domain name
            domain_rows = self.driver.find_elements(By.XPATH, f"//tr[contains(.,'{domain_name}')]")

            if not domain_rows:
                print(f"Domain '{domain_name}' not found in table rows")
                return False

            # Get the first matching row
            domain_row = domain_rows[0]

            # Find the three action buttons in the row: View Zones (first), Rename Domain (second), Delete (third)
            all_buttons_in_row = domain_row.find_elements(By.XPATH, ".//button")

            if len(all_buttons_in_row) < 3:
                print(f"Expected at least 3 buttons in row for domain '{domain_name}', but found {len(all_buttons_in_row)}")
                return False

            # The view zones button should be the first button (index 0)
            view_zones_button = all_buttons_in_row[0]

            print(f"Found {len(all_buttons_in_row)} buttons in row. Using button at index 0 (0-based) as view zones button")
            print(f"View zones button classes: '{view_zones_button.get_attribute('class')}'")

            if view_zones_button.is_displayed() and view_zones_button.is_enabled():
                view_zones_button.click()
                # Wait for navigation to zones page
                self.wait.until(lambda d: "zone" in d.current_url.lower())
                print(f"Successfully navigated to zones page for domain '{domain_name}'")
                return True
            else:
                print("View zones button not displayed or not enabled")
                return False

        except Exception as e:
            print(f"Error viewing zones for domain '{domain_name}': {e}")
            return False

    def get_domain_zone_count(self, domain_name):
        """Get the zone count for a specific domain"""
        try:
            # Look for zone count display elements
            zone_count_elements = self.driver.find_elements(*self.ZONE_COUNT_DISPLAY)
            for element in zone_count_elements:
                if element.is_displayed():
                    text = element.text
                    # Extract number from text like "Zones: 5" or "Zone Count: 3"
                    import re
                    numbers = re.findall(r'\d+', text)
                    if numbers:
                        return int(numbers[0])
            return 0
        except Exception as e:
            print(f"Error getting zone count: {e}")
            return 0

    def get_all_domain_zone_counts(self):
        """Get zone counts for all domains on the page"""
        zone_counts = {}
        try:
            # This is a simplified implementation - would need more specific selectors
            # based on actual page structure
            zone_count_elements = self.driver.find_elements(*self.ZONE_COUNT_DISPLAY)
            for element in zone_count_elements:
                if element.is_displayed():
                    text = element.text
                    # Try to associate with domain name (this is a basic implementation)
                    # In practice, you'd need to find the parent container that has both domain name and zone count
                    import re
                    numbers = re.findall(r'\d+', text)
                    if numbers:
                        # This is a placeholder - actual implementation would need to find domain names
                        zone_counts[f"domain_{len(zone_counts) + 1}"] = int(numbers[0])
            return zone_counts
        except Exception as e:
            print(f"Error getting all zone counts: {e}")
            return zone_counts
