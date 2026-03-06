"""
Custom Exceptions
Framework-specific exceptions for better error handling and debugging.
"""

from typing import Optional, Tuple


# Type alias for locators
Locator = Tuple[str, str]


class FrameworkException(Exception):
    """Base exception for all framework-specific exceptions."""

    def __init__(self, message: str, details: Optional[str] = None):
        self.message = message
        self.details = details
        super().__init__(self._format_message())

    def _format_message(self) -> str:
        if self.details:
            return f"{self.message}\nDetails: {self.details}"
        return self.message


# === Element Exceptions ===

class ElementException(FrameworkException):
    """Base exception for element-related errors."""

    def __init__(
        self,
        message: str,
        locator: Optional[Locator] = None,
        details: Optional[str] = None
    ):
        self.locator = locator
        locator_info = f" [Locator: {locator}]" if locator else ""
        super().__init__(f"{message}{locator_info}", details)


class ElementNotFoundError(ElementException):
    """Raised when an element cannot be found in the DOM."""

    def __init__(
        self,
        locator: Locator,
        timeout: Optional[int] = None,
        details: Optional[str] = None
    ):
        timeout_info = f" within {timeout}s" if timeout else ""
        message = f"Element not found{timeout_info}"
        super().__init__(message, locator, details)


class ElementNotVisibleError(ElementException):
    """Raised when an element exists but is not visible."""

    def __init__(
        self,
        locator: Locator,
        timeout: Optional[int] = None,
        details: Optional[str] = None
    ):
        timeout_info = f" within {timeout}s" if timeout else ""
        message = f"Element not visible{timeout_info}"
        super().__init__(message, locator, details)


class ElementNotClickableError(ElementException):
    """Raised when an element is not clickable."""

    def __init__(
        self,
        locator: Locator,
        timeout: Optional[int] = None,
        details: Optional[str] = None
    ):
        timeout_info = f" within {timeout}s" if timeout else ""
        message = f"Element not clickable{timeout_info}"
        super().__init__(message, locator, details)


class ElementStaleError(ElementException):
    """Raised when an element reference is stale."""

    def __init__(
        self,
        locator: Locator,
        details: Optional[str] = None
    ):
        message = "Element reference is stale (element was removed from DOM)"
        super().__init__(message, locator, details)


class ElementInteractionError(ElementException):
    """Raised when interaction with an element fails."""

    def __init__(
        self,
        action: str,
        locator: Locator,
        details: Optional[str] = None
    ):
        message = f"Failed to {action} element"
        super().__init__(message, locator, details)


# === Page Exceptions ===

class PageException(FrameworkException):
    """Base exception for page-related errors."""
    pass


class PageNotLoadedError(PageException):
    """Raised when a page fails to load properly."""

    def __init__(
        self,
        page_name: str,
        url: Optional[str] = None,
        details: Optional[str] = None
    ):
        url_info = f" (URL: {url})" if url else ""
        message = f"Page '{page_name}' failed to load{url_info}"
        super().__init__(message, details)


class PageNavigationError(PageException):
    """Raised when navigation to a page fails."""

    def __init__(
        self,
        target_url: str,
        current_url: Optional[str] = None,
        details: Optional[str] = None
    ):
        current_info = f" (current: {current_url})" if current_url else ""
        message = f"Failed to navigate to '{target_url}'{current_info}"
        super().__init__(message, details)


class UnexpectedPageError(PageException):
    """Raised when on an unexpected page."""

    def __init__(
        self,
        expected_page: str,
        actual_url: str,
        details: Optional[str] = None
    ):
        message = f"Expected to be on '{expected_page}', but current URL is '{actual_url}'"
        super().__init__(message, details)


# === Alert Exceptions ===

class AlertException(FrameworkException):
    """Base exception for alert-related errors."""
    pass


class AlertNotPresentError(AlertException):
    """Raised when an expected alert is not present."""

    def __init__(
        self,
        timeout: Optional[int] = None,
        details: Optional[str] = None
    ):
        timeout_info = f" within {timeout}s" if timeout else ""
        message = f"Alert not present{timeout_info}"
        super().__init__(message, details)


class UnexpectedAlertError(AlertException):
    """Raised when an unexpected alert appears."""

    def __init__(
        self,
        alert_text: str,
        details: Optional[str] = None
    ):
        message = f"Unexpected alert appeared: '{alert_text}'"
        super().__init__(message, details)


# === Driver Exceptions ===

class DriverException(FrameworkException):
    """Base exception for WebDriver-related errors."""
    pass


class DriverInitializationError(DriverException):
    """Raised when WebDriver fails to initialize."""

    def __init__(
        self,
        browser: str,
        details: Optional[str] = None
    ):
        message = f"Failed to initialize {browser} WebDriver"
        super().__init__(message, details)


class DriverNotAvailableError(DriverException):
    """Raised when WebDriver is not available or has been closed."""

    def __init__(self, details: Optional[str] = None):
        message = "WebDriver is not available or has been closed"
        super().__init__(message, details)


class UnsupportedBrowserError(DriverException):
    """Raised when an unsupported browser is requested."""

    def __init__(
        self,
        browser: str,
        supported_browsers: list,
        details: Optional[str] = None
    ):
        message = (
            f"Browser '{browser}' is not supported. "
            f"Supported browsers: {supported_browsers}"
        )
        super().__init__(message, details)


# === Configuration Exceptions ===

class ConfigurationException(FrameworkException):
    """Base exception for configuration-related errors."""
    pass


class ConfigFileNotFoundError(ConfigurationException):
    """Raised when a configuration file is not found."""

    def __init__(
        self,
        config_file: str,
        details: Optional[str] = None
    ):
        message = f"Configuration file not found: '{config_file}'"
        super().__init__(message, details)


class ConfigKeyError(ConfigurationException):
    """Raised when a required configuration key is missing."""

    def __init__(
        self,
        key: str,
        details: Optional[str] = None
    ):
        message = f"Required configuration key not found: '{key}'"
        super().__init__(message, details)


class InvalidConfigurationError(ConfigurationException):
    """Raised when configuration is invalid."""

    def __init__(
        self,
        key: str,
        value: any,
        reason: str,
        details: Optional[str] = None
    ):
        message = f"Invalid configuration value for '{key}': {value}. {reason}"
        super().__init__(message, details)


# === Test Data Exceptions ===

class TestDataException(FrameworkException):
    """Base exception for test data-related errors."""
    pass


class TestDataNotFoundError(TestDataException):
    """Raised when test data is not found."""

    def __init__(
        self,
        data_key: str,
        data_file: Optional[str] = None,
        details: Optional[str] = None
    ):
        file_info = f" in '{data_file}'" if data_file else ""
        message = f"Test data not found for key '{data_key}'{file_info}"
        super().__init__(message, details)


class InvalidTestDataError(TestDataException):
    """Raised when test data is invalid or malformed."""

    def __init__(
        self,
        data_key: str,
        reason: str,
        details: Optional[str] = None
    ):
        message = f"Invalid test data for key '{data_key}': {reason}"
        super().__init__(message, details)


# === Timeout Exceptions ===

class TimeoutException(FrameworkException):
    """Base exception for timeout-related errors."""

    def __init__(
        self,
        operation: str,
        timeout: int,
        details: Optional[str] = None
    ):
        message = f"Operation '{operation}' timed out after {timeout}s"
        super().__init__(message, details)


class PageLoadTimeoutError(TimeoutException):
    """Raised when a page fails to load within timeout."""

    def __init__(
        self,
        url: str,
        timeout: int,
        details: Optional[str] = None
    ):
        super().__init__(f"Loading page '{url}'", timeout, details)


class WaitTimeoutError(TimeoutException):
    """Raised when a wait condition is not met within timeout."""

    def __init__(
        self,
        condition: str,
        timeout: int,
        details: Optional[str] = None
    ):
        super().__init__(f"Waiting for '{condition}'", timeout, details)
