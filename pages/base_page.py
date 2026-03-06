"""
Base Page
Base class for all Page Objects with common methods, explicit wait wrappers,
comprehensive logging, and robust error handling.
"""

from typing import List, Tuple, Optional

from selenium.common.exceptions import (
    TimeoutException as SeleniumTimeoutException,
    NoSuchElementException,
    ElementClickInterceptedException,
    StaleElementReferenceException,
    NoAlertPresentException,
    WebDriverException
)
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait, Select

from utils.config_loader import get_config
from utils.screenshot_helper import ScreenshotHelper
from utils.logger import LoggerMixin
from utils.exceptions import (
    ElementNotFoundError,
    ElementNotVisibleError,
    ElementNotClickableError,
    ElementStaleError,
    ElementInteractionError,
    AlertNotPresentError,
    PageNavigationError,
    WaitTimeoutError
)


# Type alias for locators (e.g., (By.ID, "element-id"))
Locator = Tuple[str, str]


class BasePage(LoggerMixin):
    """
    Base class for all Page Objects.

    Provides common methods for interacting with web elements using
    explicit waits, comprehensive logging, and robust error handling.
    """

    def __init__(self, driver: WebDriver):
        """
        Initialize the BasePage.

        Args:
            driver: WebDriver instance
        """
        self.driver = driver
        self.config = get_config()
        self.screenshot_helper = ScreenshotHelper(driver)
        self._default_timeout = self.config.get("timeouts.explicit_wait", 10)
        self._retry_attempts = self.config.get("retry.max_attempts", 3)
        self.log.debug(f"Initialized {self.__class__.__name__}")

    def _format_locator(self, locator: Locator) -> str:
        """Format locator for logging."""
        return f"({locator[0]}, '{locator[1]}')"

    # === Navigation ===

    def navigate_to(self, url: str) -> None:
        """
        Navigate to a URL.

        Args:
            url: URL to navigate to

        Raises:
            PageNavigationError: If navigation fails
        """
        self.log.info(f"Navigating to: {url}")
        try:
            self.driver.get(url)
            self.log.debug(f"Successfully navigated to: {url}")
        except WebDriverException as e:
            self.log.error(f"Failed to navigate to {url}: {e}")
            raise PageNavigationError(url, details=str(e))

    def get_current_url(self) -> str:
        """Get the current page URL."""
        url = self.driver.current_url
        self.log.debug(f"Current URL: {url}")
        return url

    def get_page_title(self) -> str:
        """Get the current page title."""
        title = self.driver.title
        self.log.debug(f"Page title: {title}")
        return title

    def refresh_page(self) -> None:
        """Refresh the current page."""
        self.log.info("Refreshing page")
        self.driver.refresh()

    def go_back(self) -> None:
        """Navigate back in browser history."""
        self.log.info("Navigating back")
        self.driver.back()

    def go_forward(self) -> None:
        """Navigate forward in browser history."""
        self.log.info("Navigating forward")
        self.driver.forward()

    # === Wait Methods ===

    def wait_for_element_visible(
        self,
        locator: Locator,
        timeout: Optional[int] = None
    ) -> WebElement:
        """
        Wait for element to be visible.

        Args:
            locator: Tuple of (By, value)
            timeout: Wait timeout in seconds

        Returns:
            WebElement when visible

        Raises:
            ElementNotVisibleError: If element not visible within timeout
        """
        timeout = timeout or self._default_timeout
        self.log.debug(
            f"Waiting for element visible: {self._format_locator(locator)} (timeout: {timeout}s)")

        try:
            wait = WebDriverWait(self.driver, timeout)
            element = wait.until(EC.visibility_of_element_located(locator))
            self.log.debug(f"Element visible: {self._format_locator(locator)}")
            return element
        except SeleniumTimeoutException:
            self.log.error(
                f"Element not visible after {timeout}s: {self._format_locator(locator)}")
            raise ElementNotVisibleError(locator, timeout)

    def wait_for_element_clickable(
        self,
        locator: Locator,
        timeout: Optional[int] = None
    ) -> WebElement:
        """
        Wait for element to be clickable.

        Args:
            locator: Tuple of (By, value)
            timeout: Wait timeout in seconds

        Returns:
            WebElement when clickable

        Raises:
            ElementNotClickableError: If element not clickable within timeout
        """
        timeout = timeout or self._default_timeout
        self.log.debug(
            f"Waiting for element clickable: {self._format_locator(locator)} (timeout: {timeout}s)")

        try:
            wait = WebDriverWait(self.driver, timeout)
            element = wait.until(EC.element_to_be_clickable(locator))
            self.log.debug(
                f"Element clickable: {self._format_locator(locator)}")
            return element
        except SeleniumTimeoutException:
            self.log.error(
                f"Element not clickable after {timeout}s: {self._format_locator(locator)}")
            raise ElementNotClickableError(locator, timeout)

    def wait_for_element_present(
        self,
        locator: Locator,
        timeout: Optional[int] = None
    ) -> WebElement:
        """
        Wait for element to be present in DOM (may not be visible).

        Args:
            locator: Tuple of (By, value)
            timeout: Wait timeout in seconds

        Returns:
            WebElement when present

        Raises:
            ElementNotFoundError: If element not present within timeout
        """
        timeout = timeout or self._default_timeout
        self.log.debug(
            f"Waiting for element present: {self._format_locator(locator)} (timeout: {timeout}s)")

        try:
            wait = WebDriverWait(self.driver, timeout)
            element = wait.until(EC.presence_of_element_located(locator))
            self.log.debug(f"Element present: {self._format_locator(locator)}")
            return element
        except SeleniumTimeoutException:
            self.log.error(
                f"Element not found after {timeout}s: {self._format_locator(locator)}")
            raise ElementNotFoundError(locator, timeout)

    def wait_for_element_invisible(
        self,
        locator: Locator,
        timeout: Optional[int] = None
    ) -> bool:
        """
        Wait for element to become invisible or not present.

        Args:
            locator: Tuple of (By, value)
            timeout: Wait timeout in seconds

        Returns:
            True when element is invisible

        Raises:
            WaitTimeoutError: If element still visible within timeout
        """
        timeout = timeout or self._default_timeout
        self.log.debug(
            f"Waiting for element invisible: {self._format_locator(locator)} (timeout: {timeout}s)")

        try:
            wait = WebDriverWait(self.driver, timeout)
            result = wait.until(EC.invisibility_of_element_located(locator))
            self.log.debug(
                f"Element invisible: {self._format_locator(locator)}")
            return result
        except SeleniumTimeoutException:
            self.log.warning(
                f"Element still visible after {timeout}s: {self._format_locator(locator)}")
            raise WaitTimeoutError(
                f"element {self._format_locator(locator)} to become invisible", timeout)

    def wait_for_text_present(
        self,
        locator: Locator,
        text: str,
        timeout: Optional[int] = None
    ) -> bool:
        """
        Wait for text to be present in element.

        Args:
            locator: Tuple of (By, value)
            text: Text to wait for
            timeout: Wait timeout in seconds

        Returns:
            True when text is present

        Raises:
            WaitTimeoutError: If text not present within timeout
        """
        timeout = timeout or self._default_timeout
        self.log.debug(
            f"Waiting for text '{text}' in: {self._format_locator(locator)}")

        try:
            wait = WebDriverWait(self.driver, timeout)
            result = wait.until(
                EC.text_to_be_present_in_element(locator, text))
            self.log.debug(f"Text '{text}' found in element")
            return result
        except SeleniumTimeoutException:
            self.log.error(f"Text '{text}' not found after {timeout}s")
            raise WaitTimeoutError(f"text '{text}' to appear", timeout)

    def wait_for_url_contains(
        self,
        url_fragment: str,
        timeout: Optional[int] = None
    ) -> bool:
        """
        Wait for URL to contain specific text.

        Args:
            url_fragment: Text that URL should contain
            timeout: Wait timeout in seconds

        Returns:
            True when URL contains the fragment

        Raises:
            WaitTimeoutError: If URL doesn't contain fragment within timeout
        """
        timeout = timeout or self._default_timeout
        self.log.debug(f"Waiting for URL to contain: '{url_fragment}'")

        try:
            wait = WebDriverWait(self.driver, timeout)
            result = wait.until(EC.url_contains(url_fragment))
            self.log.debug(f"URL contains '{url_fragment}'")
            return result
        except SeleniumTimeoutException:
            current_url = self.driver.current_url
            self.log.error(
                f"URL '{current_url}' doesn't contain '{url_fragment}' after {timeout}s")
            raise WaitTimeoutError(f"URL to contain '{url_fragment}'", timeout)

    # === Element Interaction Methods ===

    def click(self, locator: Locator, timeout: Optional[int] = None) -> None:
        """
        Click an element with retry logic for intercepted clicks.

        Args:
            locator: Tuple of (By, value)
            timeout: Wait timeout in seconds

        Raises:
            ElementNotClickableError: If click fails after retries
        """
        self.log.info(f"Clicking element: {self._format_locator(locator)}")

        for attempt in range(self._retry_attempts):
            try:
                element = self.wait_for_element_clickable(locator, timeout)
                element.click()
                self.log.debug(f"Click successful on attempt {attempt + 1}")
                return
            except ElementClickInterceptedException as e:
                self.log.warning(
                    f"Click intercepted (attempt {attempt + 1}/{self._retry_attempts}): {e}")
                if attempt == self._retry_attempts - 1:
                    self.log.error(
                        f"Click failed after {self._retry_attempts} attempts")
                    raise ElementInteractionError("click", locator, str(e))
                # Try scrolling to element and retry
                self.scroll_to_element(locator)
            except StaleElementReferenceException as e:
                self.log.warning(
                    f"Stale element (attempt {attempt + 1}/{self._retry_attempts})")
                if attempt == self._retry_attempts - 1:
                    raise ElementStaleError(locator, str(e))

    def type_text(
        self,
        locator: Locator,
        text: str,
        clear_first: bool = True,
        timeout: Optional[int] = None
    ) -> None:
        """
        Type text into an input element.

        Args:
            locator: Tuple of (By, value)
            text: Text to type
            clear_first: Clear the field before typing
            timeout: Wait timeout in seconds

        Raises:
            ElementInteractionError: If typing fails
        """
        # Mask sensitive data in logs
        display_text = "****" if any(word in locator[1].lower()
                                     for word in ['password', 'pwd', 'secret']) else text
        self.log.info(
            f"Typing '{display_text}' into: {self._format_locator(locator)}")

        try:
            element = self.wait_for_element_visible(locator, timeout)
            if clear_first:
                element.clear()
                self.log.debug("Cleared existing text")
            element.send_keys(text)
            self.log.debug("Text entered successfully")
        except Exception as e:
            self.log.error(f"Failed to type text: {e}")
            raise ElementInteractionError("type into", locator, str(e))

    def clear(self, locator: Locator, timeout: Optional[int] = None) -> None:
        """
        Clear an input element.

        Args:
            locator: Tuple of (By, value)
            timeout: Wait timeout in seconds
        """
        self.log.debug(f"Clearing element: {self._format_locator(locator)}")
        element = self.wait_for_element_visible(locator, timeout)
        element.clear()

    def get_text(
        self,
        locator: Locator,
        timeout: Optional[int] = None
    ) -> str:
        """
        Get text from an element.

        Args:
            locator: Tuple of (By, value)
            timeout: Wait timeout in seconds

        Returns:
            Element text content
        """
        self.log.debug(f"Getting text from: {self._format_locator(locator)}")
        element = self.wait_for_element_visible(locator, timeout)
        text = element.text
        self.log.debug(
            f"Got text: '{text[:50]}{'...' if len(text) > 50 else ''}'")
        return text

    def get_attribute(
        self,
        locator: Locator,
        attribute: str,
        timeout: Optional[int] = None
    ) -> Optional[str]:
        """
        Get an attribute value from an element.

        Args:
            locator: Tuple of (By, value)
            attribute: Attribute name
            timeout: Wait timeout in seconds

        Returns:
            Attribute value or None
        """
        self.log.debug(
            f"Getting attribute '{attribute}' from: {self._format_locator(locator)}")
        element = self.wait_for_element_present(locator, timeout)
        value = element.get_attribute(attribute)
        self.log.debug(f"Attribute '{attribute}' = '{value}'")
        return value

    def is_displayed(
        self,
        locator: Locator,
        timeout: Optional[int] = None
    ) -> bool:
        """
        Check if element is displayed.

        Args:
            locator: Tuple of (By, value)
            timeout: Wait timeout in seconds (default: 2)

        Returns:
            True if element is displayed, False otherwise
        """
        try:
            timeout = timeout if timeout is not None else 2
            element = self.wait_for_element_visible(locator, timeout)
            is_visible = element.is_displayed()
            self.log.debug(
                f"Element displayed: {is_visible} - {self._format_locator(locator)}")
            return is_visible
        except (ElementNotVisibleError, ElementNotFoundError, NoSuchElementException):
            self.log.debug(
                f"Element not displayed: {self._format_locator(locator)}")
            return False

    def is_enabled(
        self,
        locator: Locator,
        timeout: Optional[int] = None
    ) -> bool:
        """
        Check if element is enabled.

        Args:
            locator: Tuple of (By, value)
            timeout: Wait timeout in seconds

        Returns:
            True if element is enabled, False otherwise
        """
        try:
            element = self.wait_for_element_present(locator, timeout)
            is_enabled = element.is_enabled()
            self.log.debug(
                f"Element enabled: {is_enabled} - {self._format_locator(locator)}")
            return is_enabled
        except (ElementNotFoundError, NoSuchElementException):
            self.log.debug(
                f"Element not found for enabled check: {self._format_locator(locator)}")
            return False

    def is_selected(
        self,
        locator: Locator,
        timeout: Optional[int] = None
    ) -> bool:
        """
        Check if element (checkbox/radio) is selected.

        Args:
            locator: Tuple of (By, value)
            timeout: Wait timeout in seconds

        Returns:
            True if element is selected, False otherwise
        """
        try:
            element = self.wait_for_element_present(locator, timeout)
            is_selected = element.is_selected()
            self.log.debug(
                f"Element selected: {is_selected} - {self._format_locator(locator)}")
            return is_selected
        except (ElementNotFoundError, NoSuchElementException):
            self.log.debug(
                f"Element not found for selected check: {self._format_locator(locator)}")
            return False

    # === Multiple Elements ===

    def find_elements(
        self,
        locator: Locator,
        timeout: Optional[int] = None
    ) -> List[WebElement]:
        """
        Find all elements matching locator.

        Args:
            locator: Tuple of (By, value)
            timeout: Wait timeout in seconds

        Returns:
            List of WebElements (empty if none found)
        """
        self.log.debug(f"Finding elements: {self._format_locator(locator)}")
        try:
            timeout = timeout or self._default_timeout
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.presence_of_element_located(locator))
            elements = self.driver.find_elements(*locator)
            self.log.debug(f"Found {len(elements)} elements")
            return elements
        except SeleniumTimeoutException:
            self.log.debug(
                f"No elements found for: {self._format_locator(locator)}")
            return []

    def get_element_count(self, locator: Locator) -> int:
        """
        Get count of elements matching locator.

        Args:
            locator: Tuple of (By, value)

        Returns:
            Number of matching elements
        """
        count = len(self.driver.find_elements(*locator))
        self.log.debug(
            f"Element count for {self._format_locator(locator)}: {count}")
        return count
        element = self.wait_for_element_visible(locator, timeout)
        select = Select(element)
        select.select_by_visible_text(text)

    def select_by_value(
        self,
        locator: Locator,
        value: str,
        timeout: Optional[int] = None
    ) -> None:
        """
        Select dropdown option by value attribute.

        Args:
            locator: Tuple of (By, value)
            value: Value attribute of option
            timeout: Wait timeout in seconds
        """
        element = self.wait_for_element_visible(locator, timeout)
        select = Select(element)
        select.select_by_value(value)

    def select_by_index(
        self,
        locator: Locator,
        index: int,
        timeout: Optional[int] = None
    ) -> None:
        """
        Select dropdown option by index.

        Args:
            locator: Tuple of (By, value)
            index: Index of option (0-based)
            timeout: Wait timeout in seconds
        """
        element = self.wait_for_element_visible(locator, timeout)
        select = Select(element)
        select.select_by_index(index)

    # === Scrolling ===

    def scroll_to_element(self, locator: Locator) -> WebElement:
        """
        Scroll element into view.

        Args:
            locator: Tuple of (By, value)

        Returns:
            The scrolled-to element
        """
        element = self.wait_for_element_present(locator)
        self.driver.execute_script(
            "arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});",
            element
        )
        return element

    def scroll_to_top(self) -> None:
        """Scroll to top of page."""
        self.driver.execute_script("window.scrollTo(0, 0);")

    def scroll_to_bottom(self) -> None:
        """Scroll to bottom of page."""
        self.driver.execute_script(
            "window.scrollTo(0, document.body.scrollHeight);"
        )

    # === Actions ===

    def hover(self, locator: Locator, timeout: Optional[int] = None) -> None:
        """
        Hover over an element.

        Args:
            locator: Tuple of (By, value)
            timeout: Wait timeout in seconds
        """
        element = self.wait_for_element_visible(locator, timeout)
        ActionChains(self.driver).move_to_element(element).perform()

    def double_click(
        self,
        locator: Locator,
        timeout: Optional[int] = None
    ) -> None:
        """
        Double-click an element.

        Args:
            locator: Tuple of (By, value)
            timeout: Wait timeout in seconds
        """
        element = self.wait_for_element_clickable(locator, timeout)
        ActionChains(self.driver).double_click(element).perform()

    def right_click(
        self,
        locator: Locator,
        timeout: Optional[int] = None
    ) -> None:
        """
        Right-click an element.

        Args:
            locator: Tuple of (By, value)
            timeout: Wait timeout in seconds
        """
        element = self.wait_for_element_clickable(locator, timeout)
        ActionChains(self.driver).context_click(element).perform()

    def drag_and_drop(
        self,
        source_locator: Locator,
        target_locator: Locator,
        timeout: Optional[int] = None
    ) -> None:
        """
        Drag element from source to target.

        Args:
            source_locator: Locator for source element
            target_locator: Locator for target element
            timeout: Wait timeout in seconds
        """
        source = self.wait_for_element_visible(source_locator, timeout)
        target = self.wait_for_element_visible(target_locator, timeout)
        ActionChains(self.driver).drag_and_drop(source, target).perform()

    # === Keyboard ===

    def press_enter(self, locator: Locator) -> None:
        """Press Enter key on element."""
        element = self.wait_for_element_visible(locator)
        element.send_keys(Keys.ENTER)

    def press_tab(self, locator: Locator) -> None:
        """Press Tab key on element."""
        element = self.wait_for_element_visible(locator)
        element.send_keys(Keys.TAB)

    def press_escape(self) -> None:
        """Press Escape key."""
        ActionChains(self.driver).send_keys(Keys.ESCAPE).perform()

    # === JavaScript Execution ===

    def execute_script(self, script: str, *args) -> any:
        """
        Execute JavaScript.

        Args:
            script: JavaScript code to execute
            *args: Arguments to pass to script

        Returns:
            Result of script execution
        """
        return self.driver.execute_script(script, *args)

    def js_click(self, locator: Locator) -> None:
        """
        Click element using JavaScript (for obscured elements).

        Args:
            locator: Tuple of (By, value)
        """
        element = self.wait_for_element_present(locator)
        self.driver.execute_script("arguments[0].click();", element)

    # === Frames/Windows ===

    def switch_to_frame(self, locator: Locator) -> None:
        """
        Switch to iframe.

        Args:
            locator: Tuple of (By, value)
        """
        frame = self.wait_for_element_present(locator)
        self.driver.switch_to.frame(frame)

    def switch_to_default_content(self) -> None:
        """Switch back to main document from iframe."""
        self.driver.switch_to.default_content()

    def switch_to_window(self, window_handle: str) -> None:
        """
        Switch to window by handle.

        Args:
            window_handle: Window handle string
        """
        self.driver.switch_to.window(window_handle)

    def get_window_handles(self) -> List[str]:
        """Get all window handles."""
        return self.driver.window_handles

    def get_current_window_handle(self) -> str:
        """Get current window handle."""
        return self.driver.current_window_handle

    # === Alerts ===

    def accept_alert(self, timeout: Optional[int] = None) -> None:
        """
        Accept (OK) an alert.

        Raises:
            AlertNotPresentError: If no alert is present
        """
        timeout = timeout or self._default_timeout
        self.log.info("Accepting alert")
        try:
            wait = WebDriverWait(self.driver, timeout)
            alert = wait.until(EC.alert_is_present())
            alert_text = alert.text
            alert.accept()
            self.log.debug(f"Alert accepted with text: '{alert_text}'")
        except SeleniumTimeoutException:
            self.log.error(f"No alert present after {timeout}s")
            raise AlertNotPresentError(timeout)

    def dismiss_alert(self, timeout: Optional[int] = None) -> None:
        """
        Dismiss (Cancel) an alert.

        Raises:
            AlertNotPresentError: If no alert is present
        """
        timeout = timeout or self._default_timeout
        self.log.info("Dismissing alert")
        try:
            wait = WebDriverWait(self.driver, timeout)
            alert = wait.until(EC.alert_is_present())
            alert_text = alert.text
            alert.dismiss()
            self.log.debug(f"Alert dismissed with text: '{alert_text}'")
        except SeleniumTimeoutException:
            self.log.error(f"No alert present after {timeout}s")
            raise AlertNotPresentError(timeout)

    def get_alert_text(self, timeout: Optional[int] = None) -> str:
        """
        Get alert text.

        Raises:
            AlertNotPresentError: If no alert is present
        """
        timeout = timeout or self._default_timeout
        self.log.debug("Getting alert text")
        try:
            wait = WebDriverWait(self.driver, timeout)
            alert = wait.until(EC.alert_is_present())
            text = alert.text
            self.log.debug(f"Alert text: '{text}'")
            return text
        except SeleniumTimeoutException:
            self.log.error(f"No alert present after {timeout}s")
            raise AlertNotPresentError(timeout)

    def send_keys_to_alert(
        self,
        text: str,
        timeout: Optional[int] = None
    ) -> None:
        """
        Send keys to alert prompt.

        Args:
            text: Text to send
            timeout: Wait timeout in seconds

        Raises:
            AlertNotPresentError: If no alert is present
        """
        timeout = timeout or self._default_timeout
        self.log.info(f"Sending keys to alert: '{text}'")
        try:
            wait = WebDriverWait(self.driver, timeout)
            alert = wait.until(EC.alert_is_present())
            alert.send_keys(text)
            self.log.debug("Keys sent to alert")
        except SeleniumTimeoutException:
            self.log.error(f"No alert present after {timeout}s")
            raise AlertNotPresentError(timeout)

    def take_screenshot(self, name: Optional[str] = None) -> Optional[str]:
        """
        Take a screenshot.

        Args:
            name: Screenshot name (without extension)

        Returns:
            Path to saved screenshot or None
        """
        self.log.info(f"Taking screenshot: {name or 'unnamed'}")
        path = self.screenshot_helper.capture(name)
        if path:
            self.log.debug(f"Screenshot saved: {path}")
        return path
