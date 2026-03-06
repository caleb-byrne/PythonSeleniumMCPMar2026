"""
Logger Module
Centralized logging configuration for the test framework.
Provides structured logging with multiple output formats.
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import yaml


def _load_logging_config() -> Dict[str, Any]:
    """
    Load logging configuration directly from config.yaml.

    This avoids circular imports with config_loader.
    """
    config_path = Path(__file__).parent.parent / "config" / "config.yaml"
    try:
        with open(config_path, "r") as f:
            config = yaml.safe_load(f) or {}
            return config.get("logging", {})
    except Exception:
        return {}


class FrameworkLogger:
    """
    Centralized logger for the test framework.

    Provides:
    - Console output with color coding
    - File output with detailed formatting
    - Integration with Allure reporting
    """

    _loggers: dict = {}
    _initialized: bool = False
    _log_dir: Optional[Path] = None

    # ANSI color codes for console output
    COLORS = {
        'DEBUG': '\033[36m',     # Cyan
        'INFO': '\033[32m',      # Green
        'WARNING': '\033[33m',   # Yellow
        'ERROR': '\033[31m',     # Red
        'CRITICAL': '\033[35m',  # Magenta
        'RESET': '\033[0m'       # Reset
    }

    @classmethod
    def _setup_logging(cls) -> None:
        """Initialize logging configuration."""
        if cls._initialized:
            return

        log_config = _load_logging_config()

        # Get log directory
        log_dir = log_config.get("directory", "reports/logs")
        project_root = Path(__file__).parent.parent
        cls._log_dir = project_root / log_dir
        cls._log_dir.mkdir(parents=True, exist_ok=True)

        # Get log level from config
        log_level_str = log_config.get("level", "INFO").upper()
        log_level = getattr(logging, log_level_str, logging.INFO)

        # Configure root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(log_level)

        cls._initialized = True

    @classmethod
    def get_logger(cls, name: str) -> logging.Logger:
        """
        Get or create a logger with the specified name.

        Args:
            name: Logger name (typically module or class name)

        Returns:
            Configured Logger instance
        """
        cls._setup_logging()

        if name in cls._loggers:
            return cls._loggers[name]

        logger = logging.getLogger(name)

        # Only add handlers if this logger doesn't have any
        if not logger.handlers:
            log_config = _load_logging_config()
            log_level_str = log_config.get("level", "INFO").upper()
            log_level = getattr(logging, log_level_str, logging.INFO)

            # Console handler with colors
            console_handler = ColoredConsoleHandler()
            console_handler.setLevel(log_level)
            console_format = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
            console_handler.setFormatter(logging.Formatter(
                console_format, datefmt="%H:%M:%S"))
            logger.addHandler(console_handler)

            # File handler (if enabled)
            if log_config.get("file_enabled", True):
                timestamp = datetime.now().strftime("%Y%m%d")
                log_file = cls._log_dir / f"test_run_{timestamp}.log"

                file_handler = logging.FileHandler(
                    log_file, mode='a', encoding='utf-8')
                # Capture everything in file
                file_handler.setLevel(logging.DEBUG)
                file_format = (
                    "%(asctime)s | %(levelname)-8s | %(name)-30s | "
                    "%(filename)s:%(lineno)d | %(message)s"
                )
                file_handler.setFormatter(logging.Formatter(file_format))
                logger.addHandler(file_handler)

            # Prevent propagation to root logger
            logger.propagate = False

        cls._loggers[name] = logger
        return logger


class ColoredConsoleHandler(logging.StreamHandler):
    """Custom console handler with colored output."""

    def __init__(self):
        super().__init__(sys.stdout)

    def emit(self, record):
        try:
            # Add color to the level name
            color = FrameworkLogger.COLORS.get(record.levelname, '')
            reset = FrameworkLogger.COLORS['RESET']

            # Store original level name
            original_levelname = record.levelname

            # Colorize the level name
            record.levelname = f"{color}{record.levelname}{reset}"

            # Format and emit
            msg = self.format(record)
            self.stream.write(msg + self.terminator)
            self.flush()

            # Restore original level name
            record.levelname = original_levelname

        except Exception:
            self.handleError(record)


class LoggerMixin:
    """
    Mixin class to add logging capability to any class.

    Usage:
        class MyClass(LoggerMixin):
            def my_method(self):
                self.log.info("Doing something")
    """

    @property
    def log(self) -> logging.Logger:
        """Get logger for this class."""
        if not hasattr(self, '_logger'):
            self._logger = FrameworkLogger.get_logger(self.__class__.__name__)
        return self._logger


def get_logger(name: str) -> logging.Logger:
    """
    Convenience function to get a logger.

    Args:
        name: Logger name

    Returns:
        Configured Logger instance
    """
    return FrameworkLogger.get_logger(name)
