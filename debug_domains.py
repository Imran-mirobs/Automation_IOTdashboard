from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.login_page import LoginPage
from pages.domains_page import DomainsPage
import time

options = Options()
options.add_argument('--headless')
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')

driver = webdriver.Chrome(options=options)
try:
    # Login
    login = LoginPage(driver)
    login.navigate_to_login()
    login.login('TestQR', 'Rohan@007')

    # Wait for dashboard
    WebDriverWait(driver, 10).until(lambda d: "dashboard" in d.current_url)
    print(f"After login, current URL: {driver.current_url}")

    # Navigate to domains page
    domains = DomainsPage(driver)
    print(f"Before open_domains_page, current URL: {driver.current_url}")
    domains.open_domains_page()
    print(f"After open_domains_page, current URL: {driver.current_url}")

    time.sleep(3)  # Wait for page to load

    # Check page title/source for debugging
    print(f"Page title: {driver.title}")
    print(f"Current URL: {driver.current_url}")

    # Check if we're actually on domains page
    if "domain" in driver.current_url.lower():
        print("SUCCESS: On domains page")
    else:
        print("ERROR: Not on domains page")

    # Check all buttons on the page
    buttons = driver.find_elements(By.TAG_NAME, 'button')
    print(f'Found {len(buttons)} buttons:')
    for i, btn in enumerate(buttons):
        text = btn.text.strip()
        class_attr = btn.get_attribute('class')
        id_attr = btn.get_attribute('id')
        print(f'{i+1}. Text: "{text}", Class: "{class_attr}", ID: "{id_attr}"')

    # Try to simulate the full create domain flow
    print('\nTesting the create domain flow:')

    # Find and click Create Domain button
    buttons = driver.find_elements(By.TAG_NAME, 'button')
    create_btn = None
    for button in buttons:
        if 'Create Domain' in button.text and button.is_displayed() and button.is_enabled():
            create_btn = button
            break

    if create_btn:
        print("Found Create Domain button, clicking it...")
        create_btn.click()

        # Wait for modal/form to appear
        time.sleep(2)

        print("After clicking Create Domain, checking for modal/form elements...")

        # Check all buttons again
        buttons_after = driver.find_elements(By.TAG_NAME, 'button')
        print(f"Found {len(buttons_after)} buttons after clicking Create Domain:")
        for i, btn in enumerate(buttons_after):
            text = btn.text.strip()
            if text:  # Only show buttons with text
                print(f'{i+1}. Text: "{text}", Displayed: {btn.is_displayed()}, Enabled: {btn.is_enabled()}')

        # Check for input fields
        inputs = driver.find_elements(By.TAG_NAME, 'input')
        print(f"\nFound {len(inputs)} input fields:")
        for i, inp in enumerate(inputs):
            placeholder = inp.get_attribute('placeholder') or ''
            if placeholder:
                print(f'{i+1}. Placeholder: "{placeholder}"')

        # Check for textareas
        textareas = driver.find_elements(By.TAG_NAME, 'textarea')
        print(f"\nFound {len(textareas)} textarea fields:")
        for i, ta in enumerate(textareas):
            placeholder = ta.get_attribute('placeholder') or ''
            print(f'{i+1}. Placeholder: "{placeholder}"')

        # Try to find OK/Save/Submit buttons with various text
        ok_buttons = []
        for btn in buttons_after:
            text = btn.text.strip().lower()
            if any(word in text for word in ['ok', 'save', 'submit', 'create', 'add', 'confirm']):
                ok_buttons.append(btn)

        print(f"\nFound {len(ok_buttons)} potential OK/Save buttons:")
        for i, btn in enumerate(ok_buttons):
            print(f'{i+1}. Text: "{btn.text}", Displayed: {btn.is_displayed()}, Enabled: {btn.is_enabled()}')

        # Try to fill out and submit the form
        print("\nTrying to fill out the form...")
        try:
            # Fill domain name with timestamp
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            domain_name = f"TestDomain_{timestamp}"

            domain_input = driver.find_element(By.XPATH, "//input[@placeholder='Domain Name']")
            domain_input.clear()
            domain_input.send_keys(domain_name)
            print(f"Filled domain name: {domain_name}")

            # Fill description
            desc_textarea = driver.find_element(By.XPATH, "//textarea")
            desc_textarea.clear()
            desc_textarea.send_keys("Automation domain")
            print("Filled description")

            # Click OK
            for btn in ok_buttons:
                if 'ok' in btn.text.lower():
                    btn.click()
                    print("Clicked OK button")
                    break

            # Wait a bit for the domain to be created
            time.sleep(3)

            # Check for success/error messages
            print("\nChecking for success/error messages after submission:")
            success_messages = driver.find_elements(By.XPATH, "//*[contains(text(), 'success') or contains(text(), 'created') or contains(text(), 'Success') or contains(text(), 'Created')]")
            error_messages = driver.find_elements(By.XPATH, "//*[contains(text(), 'error') or contains(text(), 'failed') or contains(text(), 'Error') or contains(text(), 'Failed') or contains(text(), 'already exists') or contains(text(), 'blocked')]")

            print(f"Found {len(success_messages)} success messages:")
            for msg in success_messages:
                print(f"  Success: '{msg.text}'")

            print(f"Found {len(error_messages)} error messages:")
            for msg in error_messages:
                print(f"  Error: '{msg.text}'")

            # Check for any table elements
            print("\nChecking for table elements:")
            tables = driver.find_elements(By.TAG_NAME, "table")
            print(f"Found {len(tables)} table elements")

            tbody_elements = driver.find_elements(By.TAG_NAME, "tbody")
            print(f"Found {len(tbody_elements)} tbody elements")

            tr_elements = driver.find_elements(By.TAG_NAME, "tr")
            print(f"Found {len(tr_elements)} tr elements")

            # Check table rows with different selectors
            print("\nTrying different table row selectors:")
            selectors = [
                "//table/tbody/tr",
                "//tbody/tr",
                "//tr",
                "//table//tr",
                ".//tr",
            ]

            for selector in selectors:
                try:
                    rows = driver.find_elements(By.XPATH, selector)
                    if rows:
                        print(f"Selector '{selector}' found {len(rows)} rows:")
                        for i, row in enumerate(rows[:5]):  # Show first 5 rows
                            print(f"  Row {i+1}: '{row.text}'")
                        break
                except Exception as e:
                    print(f"Selector '{selector}' failed: {e}")

            # Look for other elements that might contain domains
            print("\nLooking for domain display elements:")

            # Check for divs that might contain domains
            domain_divs = driver.find_elements(By.XPATH, "//div[contains(@class, 'domain') or contains(@class, 'card') or contains(@class, 'item')]")
            print(f"Found {len(domain_divs)} potential domain/card/item divs")

            # Check for list items
            list_items = driver.find_elements(By.TAG_NAME, "li")
            print(f"Found {len(list_items)} list items")

            # Check for any elements containing the domain name
            all_elements = driver.find_elements(By.XPATH, f"//*[contains(text(), '{domain_name}')]")
            print(f"Found {len(all_elements)} elements containing '{domain_name}':")
            for elem in all_elements:
                print(f"  Element: {elem.tag_name}, Text: '{elem.text}'")

            # Look at the page source for any mention of domains
            page_source = driver.page_source
            if domain_name in page_source:
                print(f"✓ '{domain_name}' found in page source")
            else:
                print(f"✗ '{domain_name}' NOT found in page source")

            # Try refreshing the page
            print("\nRefreshing page to check if domain appears...")
            driver.refresh()
            time.sleep(3)

            # Check again after refresh
            all_elements_after = driver.find_elements(By.XPATH, f"//*[contains(text(), '{domain_name}')]")
            print(f"After refresh, found {len(all_elements_after)} elements containing '{domain_name}'")
            for elem in all_elements_after:
                print(f"  Element: {elem.tag_name}, Text: '{elem.text}'")

            domain_present = len(all_elements_after) > 0
            print(f"\nDomain '{domain_name}' present after refresh: {domain_present}")

        except Exception as e:
            print(f"Error during form submission: {e}")

    else:
        print("Create Domain button not found!")

    # Try to find create domain button with different selectors
    print('\nTrying different selectors for Create Domain button:')

    selectors = [
        (By.XPATH, '//button[contains(text(),"Create")]'),
        (By.XPATH, '//button[contains(text(),"Add")]'),
        (By.XPATH, '//button[contains(text(),"New")]'),
        (By.XPATH, '//button[contains(@class,"create")]'),
        (By.XPATH, '//button[contains(@id,"create")]'),
        (By.CSS_SELECTOR, 'button[class*="create"]'),
        (By.CSS_SELECTOR, 'button[id*="create"]'),
    ]

    for by, selector in selectors:
        try:
            elements = driver.find_elements(by, selector)
            if elements:
                for elem in elements:
                    print(f'Found with {by}: "{selector}" - Text: "{elem.text}", Enabled: {elem.is_enabled()}')
        except Exception as e:
            print(f'Error with {by}: {selector} - {e}')

finally:
    driver.quit()
