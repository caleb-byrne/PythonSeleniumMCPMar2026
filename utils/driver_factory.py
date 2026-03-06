"""
Driver Factory
Handles WebDriver instantiation for different browsers with configurable options,
comprehensive logging, and robust error handling.
"""

from typing import Optional

from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.safari.options import Options as SafariOptions
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager

from utils.config_loader import get_config
from utils.logger import get_logger
from utils.exceptions import (
    DriverInitializationError,
    UnsupportedBrowserError
)

logger = get_logger(__name__)


class DriverFactory:
    """Factory class for creating WebDriver instances."""

    SUPPORTED_BROWSERS = ["chrome", "firefox", "safari", "edge"]

    @staticmethod
    def create_driver(
        browser: Optional[str] = None,
        headless: Optional[bool] = None
    ) -> WebDriver:
        """
        Create a WebDriver instance for the specified browser.

        Args:
            browser: Browser name (chrome, firefox, safari, edge).
                    Defaults to config value.
            headless: Run browser in headless mode. Defaults to config value.

        Returns:
            WebDriver instance

        Raises:
            UnsupportedBrowserError: If browser is not supported
            DriverInitializationError: If driver creation fails
        """
        config = get_config()

        # Get browser from parameter, config, or default to chrome
        browser_name = (browser or config.get(
            "browser.default", "chrome")).lower()

        # Get headless setting
        is_headless = headless if headless is not None else config.get(
            "browser.headless", False)

        # Get window size
        width = config.get("browser.window_size.width", 1920)
        height = config.get("browser.window_size.height", 1080)

        logger.info(
            f"Creating {browser_name} driver (headless: {is_headless})")

        if browser_name not in DriverFactory.SUPPORTED_BROWSERS:
            logger.error(f"Unsupported browser: {browser_name}")
            raise UnsupportedBrowserError(
                browser_name,
                DriverFactory.SUPPORTED_BROWSERS
            )

        try:
            # Create driver based on browser type
            if browser_name == "chrome":
                driver = DriverFactory._create_chrome_driver(is_headless)
            elif browser_name == "firefox":
                driver = DriverFactory._create_firefox_driver(is_headless)
            elif browser_name == "safari":
                driver = DriverFactory._create_safari_driver()
            elif browser_name == "edge":
                driver = DriverFactory._create_edge_driver(is_headless)

            # Set window size
            driver.set_window_size(width, height)
            logger.debug(f"Window size set to {width}x{height}")

            # Set page load timeout
            page_load_timeout = config.get("timeouts.page_load", 30)
            driver.set_page_load_timeout(page_load_timeout)
            logger.debug(f"Page load timeout set to {page_load_timeout}s")

            logger.info(
                f"{browser_name.capitalize()} driver created successfully")
            return driver

        except Exception as e:
            logger.error(f"Failed to create {browser_name} driver: {e}")
            raise DriverInitializationError(browser_name, str(e))

    @staticmethod
    def _create_chrome_driver(headless: bool) -> WebDriver:
        """Create Chrome WebDriver instance."""
        logger.debug("Configuring Chrome options")
        options = ChromeOptions()

        if headless:
            options.add_argument("--headless=new")

        # Common Chrome options
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-infobars")
        options.add_experimental_option("excludeSwitches", ["enable-logging"])

        logger.debug("Installing ChromeDriver via webdriver-manager")
        service = ChromeService(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=options)

    @staticmethod
    def _create_firefox_driver(headless: bool) -> WebDriver:
        """Create Firefox WebDriver instance."""
        logger.debug("Configuring Firefox options")
        options = FirefoxOptions()

        if headless:
            options.add_argument("--headless")

        logger.debug("Installing GeckoDriver via webdriver-manager")
        service = FirefoxService(GeckoDriverManager().install())
        return webdriver.Firefox(service=service, options=options)

    @staticmethod
    def _create_safari_driver() -> WebDriver:
        """
        Create Safari WebDriver instance.
        Note: Safari doesn't support headless mode.
        """
        logger.debug("Configuring Safari options")
        logger.warning("Safari does not support headless mode")
        options = SafariOptions()
        return webdriver.Safari(options=options)

    @staticmethod
    def _create_edge_driver(headless: bool) -> WebDriver:
        """Create Edge WebDriver instance."""
        logger.debug("Configuring Edge options")
        options = EdgeOptions()

        if headless:
            options.add_argument("--headless=new")

        # Common Edge options
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")

        logger.debug("Installing EdgeDriver via webdriver-manager")
        service = EdgeService(EdgeChromiumDriverManager().install())
        return webdriver.Edge(service=service, options=options)
