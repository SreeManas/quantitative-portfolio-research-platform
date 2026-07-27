import yaml
import logging
from pathlib import Path
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

class ConfigurationError(Exception):
    """Raised when configuration loading or validation fails."""
    pass

def load_config(file_path: str | Path) -> Dict[str, Any]:
    """
    Loads a YAML configuration file.
    
    Args:
        file_path: Path to the YAML file.
        
    Returns:
        A dictionary containing the configuration.
        
    Raises:
        ConfigurationError: If the file is not found or is invalid YAML.
    """
    path = Path(file_path)
    if not path.exists():
        raise ConfigurationError(f"Configuration file not found: {path}")
        
    try:
        with open(path, "r") as f:
            config = yaml.safe_load(f)
        if not isinstance(config, dict):
            raise ConfigurationError("YAML file must contain a top-level dictionary.")
        return config
    except yaml.YAMLError as e:
        raise ConfigurationError(f"Failed to parse YAML file {path}: {str(e)}") from e

def merge_configs(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """
    Recursively merges override dictionary into base dictionary.
    """
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_configs(result[key], value)
        else:
            result[key] = value
    return result

def validate_config(config: Dict[str, Any], required_keys: list[str]) -> None:
    """
    Validates that a configuration dictionary contains all required top-level keys.
    """
    missing = [key for key in required_keys if key not in config]
    if missing:
        raise ConfigurationError(f"Missing required configuration sections: {missing}")
