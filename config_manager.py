import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional, Union

# Set up a logger for this module.
# By default, it uses a NullHandler, meaning it won't produce output
# unless a root logger or a handler for this logger is configured elsewhere
# in the application. This is good practice for library-like modules.
_logger = logging.getLogger(__name__)
_logger.addHandler(logging.NullHandler())


class ConfigManager:
    """
    Manages application configuration, loading from and saving to a JSON file.

    It provides dictionary-like access to settings and supports nested keys
    using dot notation (e.g., 'scraper_settings.user_agent').
    Default settings are provided if no configuration file exists or if
    certain settings are missing from the user's config.
    """

    _DEFAULT_CONFIG_NAME = "config.json"
    _DEFAULT_APP_DIR_NAME = ".localclimatehistory"

    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        """
        Initializes the ConfigManager.

        Args:
            config_path (Optional[Union[str, Path]]): The path to the configuration file.
                                          If None, a default path in the user's
                                          home directory will be used
                                          (~/.localclimatehistory/config.json).
        """
        self.config: Dict[str, Any] = {}
        self.config_path: Path

        if config_path:
            self.config_path = Path(config_path)
        else:
            self.config_path = self._get_default_config_path()

        self.load_config()

    def _get_default_config_path(self) -> Path:
        """
        Determines the default path for the configuration file.

        Returns:
            Path: The default configuration file path.
        """
        app_config_dir = Path.home() / self._DEFAULT_APP_DIR_NAME
        return app_config_dir / self._DEFAULT_CONFIG_NAME

    def _get_default_config(self) -> Dict[str, Any]:
        """
        Returns the default configuration dictionary.

        Returns:
            Dict[str, Any]: A dictionary containing default application settings.
        """
        return {
            "data_storage": {
                "base_dir": str(Path.home() / self._DEFAULT_APP_DIR_NAME / "data"),
                "sqlite_db_name": "local_climate_history.db",
                "export_subdir": "exports"
            },
            "scraper_settings": {
                "user_agent": "LocalClimateHistoryBot/1.0 (https://github.com/yourusername/LocalClimateHistory; contact@example.com)",
                "timeout": 15,  # seconds for HTTP requests
                "retries": 3,
                "backoff_factor": 0.5 # seconds for exponential backoff between retries
            },
            "logging": {
                "level": "INFO",
                "log_file": None  # Path to a log file, None for console/stderr only
            },
            "locations": {
                # Example: "default_location": {"city": "New York", "state": "NY", "country": "USA"}
                # Users can pre-define frequently used locations here
            }
        }

    def _merge_configs(self, base: Dict, new: Dict) -> Dict:
        """
        Recursively merges two dictionaries. Values from `new` override
        values from `base`. If a key in `new` is a dictionary and the
        corresponding key in `base` is also a dictionary, they are merged.
        Otherwise, the value from `new` replaces the one in `base`.

        Args:
            base (Dict): The base dictionary to merge into.
            new (Dict): The dictionary with new values to merge.

        Returns:
            Dict: The modified base dictionary with merged values.
        """
        for key, value in new.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                base[key] = self._merge_configs(base[key], value)
            else:
                base[key] = value
        return base

    def load_config(self) -> None:
        """
        Loads the configuration from the file specified by `self.config_path`.
        If the file does not exist, or if it's invalid JSON, the default
        configuration is used. User-defined settings override defaults.
        """
        self.config = self._get_default_config()

        if self.config_path.exists():
            try:
                user_config_text = self.config_path.read_text(encoding='utf-8')
                user_config = json.loads(user_config_text)
                if not isinstance(user_config, dict):
                    _logger.error(
                        f"Configuration file '{self.config_path}' is not a valid JSON object. "
                        "Using default configuration."
                    )
                    return # Use default config
                self.config = self._merge_configs(self.config, user_config)
                _logger.debug(f"Configuration loaded from {self.config_path}")
            except json.JSONDecodeError as e:
                _logger.error(
                    f"Error decoding JSON from '{self.config_path}': {e}. "
                    "Using default configuration."
                )
            except Exception as e:
                _logger.error(
                    f"An unexpected error occurred while loading config from '{self.config_path}': {e}. "
                    "Using default configuration."
                )
        else:
            _logger.info(f"Configuration file not found at {self.config_path}. Using default settings.")
            # Optionally, save the default config if it doesn't exist.
            # This makes it easy for users to find and edit it.
            try:
                self.save_config()
                _logger.info(f"Default configuration saved to {self.config_path} for future customization.")
            except Exception as e:
                _logger.warning(f"Could not save default configuration to {self.config_path}: {e}")

    def save_config(self) -> None:
        """
        Saves the current configuration to the file specified by `self.config_path`.
        Ensures the parent directory exists.
        """
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            self.config_path.write_text(json.dumps(self.config, indent=4), encoding='utf-8')
            _logger.debug(f"Configuration saved to {self.config_path}")
        except Exception as e:
            _logger.error(f"Error saving configuration to {self.config_path}: {e}")

    def _get_nested_value(self, d: Dict, keys: list[str], default: Any = None) -> Any:
        """Helper to get a nested value from a dictionary using a list of keys."""
        current = d
        for key in keys:
            if not isinstance(current, dict) or key not in current:
                return default
            current = current[key]
        return current

    def _set_nested_value(self, d: Dict, keys: list[str], value: Any) -> None:
        """Helper to set a nested value in a dictionary using a list of keys."""
        current = d
        for key in keys[:-1]:
            if not isinstance(current, dict):
                raise TypeError(f"Cannot set value: '{key}' in path is not a dictionary. Path: {' -> '.join(keys)}")
            if key not in current or not isinstance(current[key], dict):
                current[key] = {} # Create dict if it doesn't exist or isn't a dict
            current = current[key]
        
        if not isinstance(current, dict): # Ensure the final parent is a dict
             raise TypeError(f"Cannot set value: parent of '{keys[-1]}' is not a dictionary. Path: {' -> '.join(keys)}")
        current[keys[-1]] = value

    def get(self, key: str, default: Any = None) -> Any:
        """
        Retrieves a configuration value. Supports nested keys using dot notation.

        Args:
            key (str): The configuration key (e.g., "scraper_settings.timeout").
            default (Any): The default value to return if the key is not found.

        Returns:
            Any: The value associated with the key, or the default value if not found.
        """
        keys = key.split('.')
        return self._get_nested_value(self.config, keys, default)

    def set(self, key: str, value: Any) -> None:
        """
        Sets a configuration value. Supports nested keys using dot notation.

        Args:
            key (str): The configuration key (e.g., "scraper_settings.timeout").
            value (Any): The value to set.
        """
        keys = key.split('.')
        self._set_nested_value(self.config, keys, value)

    # Dictionary-like access methods
    def __getitem__(self, key: str) -> Any:
        """
        Allows config_manager['key'] access.
        Raises KeyError if the key does not exist.
        """
        # First, check if the key truly exists (even if its value is None)
        if not self.__contains__(key):
            raise KeyError(f"Configuration key '{key}' not found.")
        # If it exists, return its value
        return self.get(key)

    def __setitem__(self, key: str, value: Any) -> None:
        """Allows config_manager['key'] = value access."""
        self.set(key, value)

    def __contains__(self, key: str) -> bool:
        """
        Allows 'key' in config_manager check.
        Checks if a (potentially nested) key exists in the configuration.
        """
        keys = key.split('.')
        current = self.config
        for k in keys:
            if not isinstance(current, dict) or k not in current:
                return False
            current = current[k]
        return True

    def __repr__(self) -> str:
        """Returns a developer-friendly string representation of the ConfigManager."""
        return f"ConfigManager(path='{self.config_path}', config={json.dumps(self.config, indent=2)})"

    def __str__(self) -> str:
        """Returns a human-readable string representation of the current configuration."""
        return json.dumps(self.config, indent=2)