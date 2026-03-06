"""
Login Page
Page Object for demoqa.com/login
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage, Locator


class LoginPage(BasePage):
    """Page Object for the Login page."""

    # URL
    URL = "/login"

    # Locators - captured from live DOM
    USERNAME_INPUT: Locator = (By.ID, "userName")
    PASSWORD_INPUT: Locator = (By.ID, "password")
    LOGIN_BUTTON: Locator = (By.ID, "login")
    NEW_USER_BUTTON: Locator = (By.ID, "newUser")

    # Error/validation messages
    VALIDATION_ERROR: Locator = (By.ID, "name")  # Error message element
    INVALID_CREDENTIALS_ERROR: Locator = (By.ID, "name")

    def __init__(self, driver: WebDriver):
        """Initialize LoginPage."""
        super().__init__(driver)
        self.log.debug("LoginPage initialized")

    def navigate_to_login(self) -> "LoginPage":
        """Navigate to the login page."""
        base_url = self.config.get("base_url", "https://demoqa.com")
        url = f"{base_url}{self.URL}"
        self.log.info(f"Navigating to login page: {url}")
        self.navigate_to(url)
        return self

    def enter_username(self, username: str) -> "LoginPage":
        """
        Enter username.

        Args:
            username: Username to enter
        """
        self.log.debug(f"Entering username: {username}")
        self.wait_for_element_visible(self.USERNAME_INPUT)
        self.type_text(self.USERNAME_INPUT, username)
        return self

    def enter_password(self, password: str) -> "LoginPage":
        """
        Enter password.

        Args:
            password: Password to enter
        """
        self.log.debug("Entering password: ****")
        self.type_text(self.PASSWORD_INPUT, password)
        return self

    def click_login(self) -> None:
        """Click the Login button."""
        self.log.info("Clicking login button")
        self.click(self.LOGIN_BUTTON)

    def click_new_user(self) -> None:
        """Click the New User button."""
        self.log.info("Clicking new user button")
        self.click(self.NEW_USER_BUTTON)

    def login(self, username: str, password: str) -> None:
        """
        Perform complete login.

        Args:
            username: Username to login with
            password: Password to login with
        """
        self.log.info(f"Performing login for user: {username}")
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()
        self.log.info("Login action completed")

    def is_login_page_displayed(self) -> bool:
        """Check if login page is displayed."""
        is_displayed = self.is_displayed(self.USERNAME_INPUT)
        self.log.debug(f"Login page displayed: {is_displayed}")
        return is_displayed

    def get_validation_error_text(self) -> str:
        """Get validation error text if present."""
        try:
            text = self.get_text(self.VALIDATION_ERROR)
            self.log.debug(f"Validation error: {text}")
            return text
        except Exception as e:
            self.log.debug(f"No validation error found: {e}")
            return ""
