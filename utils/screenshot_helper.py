"""
Screenshot Helper
Utility for capturing and managing screenshots during test execution.
"""

import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from selenium.webdriver.remote.webdriver import WebDriver

from utils.config_loader import get_config
from utils.logger import get_logger

logger = get_logger(__name__)


class ScreenshotHelper:
    """Helper class for capturing screenshots."""

    def __init__(self, driver: WebDriver):
        """
        Initialize the ScreenshotHelper.

        Args:
            driver: WebDriver instance
        """
        self.driver = driver
        self.config = get_config()
        self._screenshot_dir = self._get_screenshot_directory()

    def _get_screenshot_directory(self) -> Path:
        """Get the screenshot directory path, creating it if necessary."""
        config_dir = self.config.get(
            "screenshots.directory", "reports/screenshots")

        # Get project root (parent of utils directory)
        project_root = Path(__file__).parent.parent
        screenshot_dir = project_root / config_dir

        # Create directory if it doesn't exist
        screenshot_dir.mkdir(parents=True, exist_ok=True)

        return screenshot_dir

    def capture(
        self,
        name: Optional[str] = None,
        include_timestamp: bool = True
    ) -> Optional[str]:
        """
        Capture a screenshot.

        Args:
            name: Screenshot name (without extension). Defaults to 'screenshot'.
            include_timestamp: Whether to include timestamp in filename.

        Returns:
            Path to the saved screenshot, or None if capture failed.
        """
        try:
            # Build filename
            base_name = name or "screenshot"

            if include_timestamp:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                filename = f"{base_name}_{timestamp}.png"
            else:
                filename = f"{base_name}.png"

            # Full path
            filepath = self._screenshot_dir / filename

            # Capture screenshot
            self.driver.save_screenshot(str(filepath))
            logger.debug(f"Screenshot captured: {filepath}")

            return str(filepath)

        except Exception as e:
            logger.error(f"Failed to capture screenshot: {e}")
            return None

    def capture_on_failure(self, test_name: str) -> Optional[str]:
        """
        Capture a screenshot for a failed test.

        Args:
            test_name: Name of the failed test

        Returns:
            Path to the saved screenshot, or None if capture failed.
        """
        logger.info(f"Capturing failure screenshot for test: {test_name}")
        # Sanitize test name for filename
        safe_name = "".join(
            c if c.isalnum() or c in "-_" else "_" for c in test_name)
        return self.capture(name=f"FAILED_{safe_name}")

    def capture_element(
        self,
        element,
        name: Optional[str] = None
    ) -> Optional[str]:
        """
        Capture a screenshot of a specific element.

        Args:
            element: WebElement to capture
            name: Screenshot name (without extension)

        Returns:
            Path to the saved screenshot, or None if capture failed.
        """
        try:
            # Build filename
            base_name = name or "element"
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            filename = f"{base_name}_{timestamp}.png"

            # Full path
            filepath = self._screenshot_dir / filename

            # Capture element screenshot
            element.screenshot(str(filepath))
            logger.debug(f"Element screenshot captured: {filepath}")

            return str(filepath)

        except Exception as e:
            logger.error(f"Failed to capture element screenshot: {e}")
            return None

    @property
    def screenshot_directory(self) -> Path:
        """Get the current screenshot directory."""
        return self._screenshot_dir
