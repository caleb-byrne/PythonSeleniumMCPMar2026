# Python Selenium Test Framework

A pytest-based Selenium test framework using Page Object Model (POM) for testing [demoqa.com](https://demoqa.com/).

## Features

- **Page Object Model** - Clean separation of page logic and test code
- **Explicit Waits** - No flaky implicit waits, all waits are explicit
- **Multi-browser Support** - Chrome, Firefox, Safari, Edge
- **Configuration Management** - YAML-based config with environment overrides
- **Allure Reporting** - Rich HTML test reports
- **Screenshot on Failure** - Automatic screenshot capture for failed tests
- **Data-driven Testing** - JSON-based test data management

## Project Structure

```
PythonSeleniumMCPMar2026/
├── config/
│   ├── config.yaml              # Base configuration
│   └── environments/
│       ├── dev.yaml             # Dev environment overrides
│       └── staging.yaml         # Staging environment overrides
├── data/
│   └── test_data.json           # Test data fixtures
├── pages/
│   ├── __init__.py
│   └── base_page.py             # Base page with common methods
├── tests/
│   ├── __init__.py
│   └── conftest.py              # Pytest fixtures
├── utils/
│   ├── __init__.py
│   ├── config_loader.py         # YAML config parser
│   ├── driver_factory.py        # WebDriver factory
│   └── screenshot_helper.py     # Screenshot utilities
├── reports/                     # Test reports output
├── requirements.txt
├── pytest.ini
└── README.md
```

## Setup

### Prerequisites

- Python 3.9+
- Chrome, Firefox, Safari, or Edge browser installed

### Installation

1. Clone the repository:
   ```bash
   cd /path/to/PythonSeleniumMCPMar2026
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # or
   venv\Scripts\activate     # On Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Install Allure command-line tool (for viewing reports):
   ```bash
   brew install allure  # On macOS
   # or see https://docs.qameta.io/allure/#_installing_a_commandline
   ```

## Running Tests

### Basic Test Execution

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_elements.py

# Run specific test
pytest tests/test_elements.py::TestTextBox::test_fill_form
```

### Browser Selection

```bash
# Run with Chrome (default)
pytest --browser=chrome

# Run with Firefox
pytest --browser=firefox

# Run with Edge
pytest --browser=edge

# Run in headless mode
pytest --headless
```

### Test Markers

```bash
# Run smoke tests only
pytest -m smoke

# Run regression tests
pytest -m regression

# Run specific page tests
pytest -m forms
pytest -m elements
pytest -m bookstore
```

### Environment Selection

```bash
# Run against dev environment
pytest --env=dev

# Run against staging
pytest --env=staging
```

## Viewing Reports

### Allure Reports

```bash
# Generate and open Allure report
allure serve reports/allure-results

# Or generate static report
allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report
```

## Creating Page Objects

Page objects should inherit from `BasePage` and include locators as class attributes:

```python
from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class LoginPage(BasePage):
    # === Locators ===
    USERNAME_INPUT = (By.ID, "userName")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login")
    ERROR_MESSAGE = (By.ID, "name")

    # === Methods ===
    def enter_username(self, username: str):
        self.type_text(self.USERNAME_INPUT, username)

    def enter_password(self, password: str):
        self.type_text(self.PASSWORD_INPUT, password)

    def click_login(self):
        self.click(self.LOGIN_BUTTON)

    def login(self, username: str, password: str):
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()

    def get_error_message(self) -> str:
        return self.get_text(self.ERROR_MESSAGE)
```

## Writing Tests

```python
import pytest
import allure
from pages.login_page import LoginPage


@allure.feature("Authentication")
@allure.story("User Login")
class TestLogin:

    @pytest.mark.smoke
    @allure.title("Valid login with correct credentials")
    def test_valid_login(self, driver, base_url):
        login_page = LoginPage(driver)
        login_page.navigate_to(f"{base_url}/login")
        
        login_page.login("validuser", "validpassword")
        
        assert "profile" in login_page.get_current_url()

    @pytest.mark.regression
    @allure.title("Invalid login shows error message")
    def test_invalid_login(self, driver, base_url):
        login_page = LoginPage(driver)
        login_page.navigate_to(f"{base_url}/login")
        
        login_page.login("invalid", "wrongpass")
        
        assert login_page.is_displayed(LoginPage.ERROR_MESSAGE)
```

## Configuration

### Environment Variables

Override config values using environment variables:

```bash
export BASE_URL="https://staging.demoqa.com"
export TEST_ENV="staging"
```

### Config File

Edit `config/config.yaml` for base settings:

```yaml
base_url: "https://demoqa.com"

browser:
  default: "chrome"
  headless: false
  window_size:
    width: 1920
    height: 1080

timeouts:
  explicit_wait: 10
  page_load: 30
```

## Using Selenium MCP for Test Generation

This framework is designed to work with Selenium MCP server for generating page objects and tests based on actual DOM inspection.

### Workflow

1. Launch Selenium MCP server
2. Navigate to target page on demoqa.com
3. Inspect elements to capture accurate locators
4. Generate page object with real locators and methods
5. Create tests based on actual page interactions

This approach ensures:
- Accurate locators captured from live DOM
- Methods that reflect actual page functionality
- Tests that validate real user workflows

## Contributing

1. Create page objects with embedded locators
2. Use explicit waits (never implicit)
3. Follow existing naming conventions
4. Add appropriate Allure annotations
5. Include both positive and negative test cases
