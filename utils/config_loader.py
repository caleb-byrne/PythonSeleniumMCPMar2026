"""
Configuration Loader
Handles loading YAML configuration files with environment variable override support.
"""

import os
import re
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from dotenv import load_dotenv

from utils.exceptions import ConfigurationException
from utils.logger import get_logger

# Load .env file if present
load_dotenv()

logger = get_logger(__name__)


class ConfigLoader:
    """Loads and manages configuration from YAML files."""

    _instance: Optional["ConfigLoader"] = None
    _config: Dict[str, Any] = {}

    def __new__(cls) -> "ConfigLoader":
        """Singleton pattern to ensure single config instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._config:
            self._load_config()

    def _get_config_path(self) -> Path:
        """Get the path to the config directory."""
        return Path(__file__).parent.parent / "config"

    def _load_config(self, environment: Optional[str] = None) -> None:
        """
        Load configuration from YAML files.

        Args:
            environment: Optional environment name (dev, staging, etc.)

        Raises:
            ConfigurationException: If configuration cannot be loaded
        """
        config_path = self._get_config_path()
        logger.debug(f"Loading configuration from: {config_path}")

        # Load base config
        base_config_file = config_path / "config.yaml"
        if base_config_file.exists():
            try:
                with open(base_config_file, "r") as f:
                    self._config = yaml.safe_load(f) or {}
                logger.info(
                    f"Loaded base configuration from: {base_config_file}")
            except yaml.YAMLError as e:
                logger.error(
                    f"Failed to parse config file: {base_config_file}")
                raise ConfigurationException(
                    f"Invalid YAML in config file: {e}")
            except IOError as e:
                logger.error(f"Failed to read config file: {base_config_file}")
                raise ConfigurationException(f"Cannot read config file: {e}")
        else:
            logger.warning(f"Base config file not found: {base_config_file}")

        # Load environment-specific config if specified
        env = environment or os.getenv("TEST_ENV")
        if env:
            env_config_file = config_path / "environments" / f"{env}.yaml"
            if env_config_file.exists():
                try:
                    with open(env_config_file, "r") as f:
                        env_config = yaml.safe_load(f) or {}
                        self._config = self._deep_merge(
                            self._config, env_config)
                    logger.info(
                        f"Loaded environment config for '{env}' from: {env_config_file}")
                except yaml.YAMLError as e:
                    logger.error(
                        f"Failed to parse environment config: {env_config_file}")
                    raise ConfigurationException(
                        f"Invalid YAML in environment config: {e}")
            else:
                logger.warning(
                    f"Environment config not found for '{env}': {env_config_file}")

        # Apply environment variable overrides
        self._apply_env_overrides()
        logger.debug("Configuration loading complete")

    def _deep_merge(self, base: Dict, override: Dict) -> Dict:
        """
        Deep merge two dictionaries.

        Args:
            base: Base dictionary
            override: Dictionary with override values

        Returns:
            Merged dictionary
        """
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
        return result

    def _apply_env_overrides(self) -> None:
        """Apply environment variable overrides to config values."""
        # Pattern: ${VAR_NAME} or ${VAR_NAME:default}
        pattern = re.compile(r"\$\{([^}:]+)(?::([^}]*))?\}")

        def replace_env_vars(value: Any) -> Any:
            if isinstance(value, str):
                match = pattern.search(value)
                if match:
                    env_var = match.group(1)
                    default = match.group(2)
                    env_value = os.getenv(env_var, default)
                    if env_value is not None:
                        return pattern.sub(env_value, value)
            elif isinstance(value, dict):
                return {k: replace_env_vars(v) for k, v in value.items()}
            elif isinstance(value, list):
                return [replace_env_vars(item) for item in value]
            return value

        self._config = replace_env_vars(self._config)

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value using dot notation.

        Args:
            key: Configuration key (e.g., "browser.default")
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split(".")
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                logger.debug(
                    f"Config key '{key}' not found, using default: {default}")
                return default

        logger.debug(f"Retrieved config: {key}")
        return value

    def reload(self, environment: Optional[str] = None) -> None:
        """
        Reload configuration from files.

        Args:
            environment: Optional environment name
        """
        logger.info(
            f"Reloading configuration (environment: {environment or 'default'})")
        self._config = {}
        self._load_config(environment)

    @property
    def config(self) -> Dict[str, Any]:
        """Get the full configuration dictionary."""
        return self._config


# Convenience function for quick access
def get_config() -> ConfigLoader:
    """Get the ConfigLoader singleton instance."""
    return ConfigLoader()
