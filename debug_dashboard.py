import sys
sys.path.append('.')
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json

# Setup Chrome options
options = Options()
options.add_argument('--headless')
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument('--window-size=1920,1080')

# Create driver
driver = webdriver.Chrome(options=options)

try:
    # Navigate to login page
    driver.get('https://vps.sensiq.in/login')
    print('Navigated to login page')

    # Load credentials
    with open('test_data/users.json', 'r') as f:
        users = json.load(f)
    valid_user = users['valid_user']

    # Login
    username_field = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//input[@placeholder='Enter your username']"))
    )
    username_field.send_keys(valid_user['username'])

    password_field = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//input[@placeholder='Password']"))
    )
    password_field.send_keys(valid_user['password'])

    # Accept terms if checkbox exists
    try:
        checkbox = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, "//input[@type='checkbox']"))
        )
        if not checkbox.is_selected():
            checkbox.click()
    except:
        pass

    # Click login
    login_btn = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Login']"))
    )
    login_btn.click()

    print('Login clicked')

    # Wait for dashboard URL
    WebDriverWait(driver, 15).until(
        lambda driver: "dashboard" in driver.current_url.lower()
    )
    print(f'Current URL after login: {driver.current_url}')

    # Wait a bit for page to load
    time.sleep(3)

    # Check for dashboard element
    try:
        dashboard_element = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.ID, "dashboard"))
        )
        print('Dashboard element with ID "dashboard" found')
    except:
        print('Dashboard element with ID "dashboard" NOT found')

    # Check page source for common dashboard elements
    page_source = driver.page_source
    print(f'Page title: {driver.title}')

    # Look for common dashboard indicators
    indicators = ['dashboard', 'bin', 'device', 'total', 'count', 'refresh']
    found_indicators = []
    for indicator in indicators:
        if indicator.lower() in page_source.lower():
            found_indicators.append(indicator)

    print(f'Found dashboard indicators in page source: {found_indicators}')

    # Get all elements with IDs
    elements_with_ids = driver.find_elements(By.XPATH, "//*[@id]")
    print(f'Found {len(elements_with_ids)} elements with IDs:')
    for elem in elements_with_ids[:20]:  # Show first 20
        print(f'  ID: {elem.get_attribute("id")}')

    # Get all elements with classes containing 'dashboard'
    dashboard_class_elements = driver.find_elements(By.XPATH, "//*[contains(@class, 'dashboard')]")
    print(f'Found {len(dashboard_class_elements)} elements with "dashboard" in class:')
    for elem in dashboard_class_elements:
        print(f'  Class: {elem.get_attribute("class")}, Tag: {elem.tag_name}')

finally:
    driver.quit()
