# IoT Automation Test Framework

This framework provides comprehensive testing for IoT applications with both UI and API test automation.

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Update Test Credentials
Edit `test_data/users.json` and replace placeholder credentials with your actual login details:
```json
{
  "valid_user": {
    "username": "your_actual_username",
    "password": "your_actual_password",
    "email": "user@sensiq.in"
  }
}
```

### 3. Run Login Test
```bash
# Simple standalone test
python login_test.py

# Or run with pytest
pytest tests/ui/test_login.py::TestLogin::test_valid_login -v
```

## 📁 Project Structure

```
├── tests/
│   ├── ui/                 # UI automation tests
│   │   ├── test_login.py
│   │   ├── test_bins_page.py
│   │   ├── test_domains.py
│   └── api/                # API automation tests
│   └── api/                # API automation tests
│       ├── test_auth_api.py
│       ├── test_bins_api.py
│       └── test_vehicle_api.py
├── pages/                  # Page Object Models
│   ├── login_page.py
│   ├── bins_page.py
│   ├── domains_page.py
│   └── zones_page.py
├── utils/                  # Utilities
│   ├── config.py
│   ├── api_client.py
│   └── helpers.py
├── test_data/              # Test data files
│   └── users.json
├── conftest.py             # Pytest configuration
├── pytest.ini             # Pytest settings
├── requirements.txt       # Dependencies
└── login_test.py          # Standalone login test
```

## 🧪 Running Tests

### All Tests
```bash
pytest
```

### UI Tests Only
```bash
pytest -m ui
```

### API Tests Only
```bash
pytest -m api
```

### Specific Test
```bash
pytest tests/ui/test_login.py::TestLogin::test_valid_login -v
```

### With Browser Headless
```bash
pytest --headless
```

### Generate HTML Report
```bash
pytest --html=reports/report.html
```

## 🔧 Configuration

### Environment Variables
- `BASE_URL`: Application URL (default: https://vps.sensiq.in)
- `BROWSER`: Browser type (chrome, firefox, edge)
- `HEADLESS`: Run browser in headless mode (true/false)
- `TEST_TYPE`: Test type to run (ui, api, all)

### Example Usage
```bash
# Run tests in headless mode with custom URL
BASE_URL=https://your-app.com BROWSER=firefox HEADLESS=true pytest -m ui
```

## 📱 UI Test Elements

The framework is configured for the SensIQ IoT application with these elements:

- **Username**: `//input[@placeholder='Enter your username']`
- **Password**: `//input[@placeholder='Password']`
- **Terms Checkbox**: `//input[@type='checkbox']`
- **Login Button**: `//button[normalize-space()='Login']`

## 🔗 API Testing

API tests use the `APIClient` class which provides:
- Automatic authentication
- Request/response logging
- Error handling
- Retry logic

## 📊 Reports

Test reports are generated in the `reports/` directory:
- `report.html`: HTML test report
- `junit.xml`: JUnit XML for CI/CD integration

## 🐛 Debugging

### Screenshots on Failure
Screenshots are automatically captured on test failures and saved in the `screenshots/` directory.

### Browser Developer Tools
For debugging UI tests, you can run tests in non-headless mode:
```bash
pytest --headless=false
```

## 🤝 Contributing

1. Follow the Page Object Model pattern for new UI tests
2. Add appropriate test data to `test_data/` directory
3. Include proper assertions and error handling
4. Add docstrings to all test methods

## 📝 Notes

- Update credentials in `test_data/users.json` before running tests
- The framework uses XPath locators for robust element identification
- API tests require valid authentication tokens
- All tests include proper wait conditions to handle dynamic content


