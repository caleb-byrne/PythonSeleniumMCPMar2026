"""
Test Data Loader
Utility for loading and managing test data from JSON/YAML files.
Supports nested access with dot notation and environment-specific overrides.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional, Union

import yaml
from dotenv import load_dotenv

from utils.exceptions import (
    TestDataNotFoundError,
    InvalidTestDataError,
    ConfigFileNotFoundError
)
from utils.logger import get_logger

# Load environment variables
load_dotenv()

logger = get_logger(__name__)


class TestDataLoader:
    """
    Loads and manages test data from JSON and YAML files.
    
    Features:
    - Supports JSON and YAML formats
    - Dot notation access (e.g., "users.valid_user.username")
    - Environment variable substitution
    - Caching for performance
    - Environment-specific overrides
    """

    _instance: Optional["TestDataLoader"] = None
    _data: Dict[str, Any] = {}
    _loaded_files: set = set()

    def __new__(cls) -> "TestDataLoader":
        """Singleton pattern for consistent data access."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self) -> None:
        """Initialize the loader and load default data files."""
        self._data = {}
        self._loaded_files = set()
        self._data_dir = self._get_data_directory()
        
        # Auto-load test_data.json if it exists
        default_file = self._data_dir / "test_data.json"
        if default_file.exists():
            self._load_file(default_file)
            logger.debug(f"Auto-loaded default test data from {default_file}")

    def _get_data_directory(self) -> Path:
        """Get the path to the data directory."""
        return Path(__file__).parent.parent / "data"

    def _load_file(self, file_path: Path) -> Dict[str, Any]:
        """
        Load data from a JSON or YAML file.
        
        Args:
            file_path: Path to the data file
            
        Returns:
            Loaded data dictionary
            
        Raises:
            ConfigFileNotFoundError: If file doesn't exist
            InvalidTestDataError: If file format is invalid
        """
        if not file_path.exists():
            raise ConfigFileNotFoundError(str(file_path))

        file_key = str(file_path)
        if file_key in self._loaded_files:
            return {}

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                if file_path.suffix.lower() == '.json':
                    data = json.load(f)
                elif file_path.suffix.lower() in ['.yaml', '.yml']:
                    data = yaml.safe_load(f)
                else:
                    raise InvalidTestDataError(
                        str(file_path),
                        f"Unsupported file format: {file_path.suffix}"
                    )

            # Apply environment variable substitution
            data = self._substitute_env_vars(data)
            
            # Merge with existing data
            self._data = self._deep_merge(self._data, data)
            self._loaded_files.add(file_key)
            
            logger.debug(f"Loaded test data from {file_path}")
            return data

        except json.JSONDecodeError as e:
            raise InvalidTestDataError(str(file_path), f"Invalid JSON: {e}")
        except yaml.YAMLError as e:
            raise InvalidTestDataError(str(file_path), f"Invalid YAML: {e}")

    def _substitute_env_vars(self, data: Any) -> Any:
        """
        Recursively substitute environment variables in data.
        
        Supports format: ${VAR_NAME} or ${VAR_NAME:default}
        
        Args:
            data: Data to process
            
        Returns:
            Data with environment variables substituted
        """
        import re
        pattern = re.compile(r"\$\{([^}:]+)(?::([^}]*))?\}")

        if isinstance(data, str):
            match = pattern.search(data)
            if match:
                env_var = match.group(1)
                default = match.group(2)
                env_value = os.getenv(env_var, default)
                if env_value is not None:
                    return pattern.sub(env_value, data)
            return data
        elif isinstance(data, dict):
            return {k: self._substitute_env_vars(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._substitute_env_vars(item) for item in data]
        return data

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

    def load(self, filename: str) -> "TestDataLoader":
        """
        Load additional data file.
        
        Args:
            filename: Name of the file in the data directory
            
        Returns:
            Self for chaining
        """
        file_path = self._data_dir / filename
        self._load_file(file_path)
        return self

    def get(
        self,
        key: str,
        default: Any = None,
        required: bool = False
    ) -> Any:
        """
        Get a value using dot notation.
        
        Args:
            key: Dot-notated key (e.g., "users.valid_user.username")
            default: Default value if key not found
            required: If True, raises exception when key not found
            
        Returns:
            The value at the key path
            
        Raises:
            TestDataNotFoundError: If required=True and key not found
        """
        keys = key.split(".")
        value = self._data

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                if required:
                    raise TestDataNotFoundError(key, "test_data.json")
                logger.debug(f"Test data key not found: {key}, using default: {default}")
                return default

        return value

    def get_user(self, user_type: str = "valid_user") -> Dict[str, str]:
        """
        Get user credentials by type.
        
        Args:
            user_type: Type of user (e.g., "valid_user", "invalid_user")
            
        Returns:
            Dictionary with username and password
            
        Raises:
            TestDataNotFoundError: If user type not found
        """
        user_data = self.get(f"users.{user_type}")
        if not user_data:
            raise TestDataNotFoundError(
                f"users.{user_type}",
                "test_data.json",
                "Check that user credentials are configured"
            )
        return user_data

    def get_username(self, user_type: str = "valid_user") -> str:
        """Get username for a user type."""
        return self.get_user(user_type).get("username", "")

    def get_password(self, user_type: str = "valid_user") -> str:
        """Get password for a user type."""
        return self.get_user(user_type).get("password", "")

    def reload(self) -> "TestDataLoader":
        """
        Reload all data files.
        
        Returns:
            Self for chaining
        """
        loaded_files = list(self._loaded_files)
        self._data = {}
        self._loaded_files = set()
        
        for file_path in loaded_files:
            self._load_file(Path(file_path))
        
        logger.info("Test data reloaded")
        return self

    @property
    def data(self) -> Dict[str, Any]:
        """Get the complete data dictionary."""
        return self._data


# Convenience functions
def get_test_data() -> TestDataLoader:
    """Get the TestDataLoader singleton instance."""
    return TestDataLoader()


def get_user_credentials(user_type: str = "valid_user") -> Dict[str, str]:
    """
    Quick access to user credentials.
    
    Args:
        user_type: Type of user
        
    Returns:
        Dictionary with username and password
    """
    return get_test_data().get_user(user_type)
