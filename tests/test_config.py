import pytest
import yaml
from pathlib import Path
from qprp.config.loader import load_config, merge_configs, validate_config, ConfigurationError

def test_load_config_valid(tmp_path):
    config_data = {"data": {"assets": ["GOLD", "SPX"]}, "research": {"seed": 42}}
    file_path = tmp_path / "test_config.yaml"
    with open(file_path, "w") as f:
        yaml.dump(config_data, f)
        
    loaded = load_config(file_path)
    assert loaded["research"]["seed"] == 42
    assert "SPX" in loaded["data"]["assets"]

def test_load_config_invalid_yaml(tmp_path):
    file_path = tmp_path / "bad.yaml"
    with open(file_path, "w") as f:
        f.write("research: [unclosed list")
        
    with pytest.raises(ConfigurationError):
        load_config(file_path)

def test_load_config_not_dict(tmp_path):
    file_path = tmp_path / "list.yaml"
    with open(file_path, "w") as f:
        f.write("- item1\n- item2")
        
    with pytest.raises(ConfigurationError, match="must contain a top-level dictionary"):
        load_config(file_path)

def test_merge_configs():
    base = {"a": 1, "b": {"c": 2, "d": 3}}
    override = {"b": {"c": 99}, "e": 4}
    
    result = merge_configs(base, override)
    assert result["a"] == 1
    assert result["b"]["c"] == 99
    assert result["b"]["d"] == 3
    assert result["e"] == 4

def test_validate_config():
    config = {"data": {}, "research": {}}
    validate_config(config, ["data", "research"])
    
    with pytest.raises(ConfigurationError, match="Missing required configuration sections"):
        validate_config(config, ["strategies"])
