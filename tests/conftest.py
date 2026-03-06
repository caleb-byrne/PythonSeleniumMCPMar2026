"""
Pytest Configuration and Fixtures
Contains shared fixtures for driver management, screenshots, and Allure integration.
"""

import pytest
import allure
from typing import Generator

from utils.driver_factory import DriverFactory
from utils.config_loader import get_config
from utils.screenshot_helper import ScreenshotHelper
from utils.logger import get_logger
from utils.test_data_loader import get_test_data

logger = get_logger(__name__)


def pytest_addoption(parser):
    """Add custom command line options."""
    parser.addoption(
        "--browser",
        action="store",
        default=None,
        help="Browser to use for tests (chrome, firefox, safari, edge)"
    )
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run browser in headless mode"
    )
    parser.addoption(
        "--env",
        action="store",
        default=None,
        help="Environment to use (dev, staging)"
    )


@pytest.fixture(scope="session")
def config():
    """Provide configuration singleton."""
    return get_config()


@pytest.fixture(scope="function")
def driver(request) -> Generator:
    """
    Create WebDriver instance for each test function.

    Yields:
        WebDriver instance
    """
    # Get options from command line
    browser = request.config.getoption("--browser")
    headless = request.config.getoption("--headless")

    logger.info(f"Creating driver for test: {request.node.name}")

    # Create driver
    driver = DriverFactory.create_driver(browser=browser, headless=headless)

    yield driver

    # Teardown
    logger.info(f"Tearing down driver for test: {request.node.name}")
    driver.quit()


@pytest.fixture(scope="class")
def class_driver(request) -> Generator:
    """
    Create WebDriver instance shared across test class.

    Yields:
        WebDriver instance
    """
    browser = request.config.getoption("--browser")
    headless = request.config.getoption("--headless")

    logger.info(f"Creating class-scoped driver for: {request.cls.__name__}")

    driver = DriverFactory.create_driver(browser=browser, headless=headless)

    # Attach driver to the test class
    request.cls.driver = driver

    yield driver

    logger.info(
        f"Tearing down class-scoped driver for: {request.cls.__name__}")
    driver.quit()


@pytest.fixture(scope="function")
def base_url(config) -> str:
    """Provide base URL from configuration."""
    return config.get("base_url")


@pytest.fixture(scope="session")
def test_data():
    """Provide test data loader singleton."""
    logger.debug("Loading test data")
    return get_test_data()


# === Pytest Hooks ===

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Capture screenshot on test failure.

    This hook runs after each test phase (setup, call, teardown).
    """
    outcome = yield
    report = outcome.get_result()

    # Only capture screenshot on actual test failure (call phase)
    if report.when == "call" and report.failed:
        logger.error(f"Test FAILED: {item.name}")

        # Get driver from fixture if available
        driver = item.funcargs.get(
            "driver") or item.funcargs.get("class_driver")

        if driver:
            try:
                # Capture screenshot
                screenshot_helper = ScreenshotHelper(driver)
                screenshot_path = screenshot_helper.capture_on_failure(
                    item.name)

                if screenshot_path:
                    logger.info(f"Screenshot captured: {screenshot_path}")
                    # Attach screenshot to Allure report
                    allure.attach.file(
                        screenshot_path,
                        name=f"Screenshot - {item.name}",
                        attachment_type=allure.attachment_type.PNG
                    )
            except Exception as e:
                logger.error(f"Failed to capture screenshot on failure: {e}")
    elif report.when == "call" and report.passed:
        logger.info(f"Test PASSED: {item.name}")


def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "smoke: mark test as smoke test"
    )
    config.addinivalue_line(
        "markers", "regression: mark test as regression test"
    )
    config.addinivalue_line(
        "markers", "elements: mark test as elements page test"
    )
    config.addinivalue_line(
        "markers", "forms: mark test as forms page test"
    )
    config.addinivalue_line(
        "markers", "bookstore: mark test as bookstore application test"
    )
