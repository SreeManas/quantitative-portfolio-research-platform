import os
import json
from pathlib import Path
from qprp.experiments.framework import ExperimentContext

def test_experiment_context(tmp_path):
    ctx = ExperimentContext(experiment_id="TEST-001", base_dir=tmp_path)
    
    assert ctx.experiment_id == "TEST-001"
    assert (tmp_path / "experiments" / "TEST-001").exists()
    assert (tmp_path / "reports").exists()
    assert (tmp_path / "logs").exists()
    
    config = {"a": 1}
    ctx.save_config(config)
    
    with open(tmp_path / "experiments" / "TEST-001" / "config_snapshot.json", "r") as f:
        loaded_config = json.load(f)
    assert loaded_config["a"] == 1
    
    metadata = {"strategy": "TestStrategy"}
    ctx.save_metadata(metadata)
    
    with open(tmp_path / "experiments" / "TEST-001" / "metadata.json", "r") as f:
        loaded_meta = json.load(f)
    assert loaded_meta["experiment_id"] == "TEST-001"
    assert loaded_meta["strategy"] == "TestStrategy"
    assert "timestamp" in loaded_meta
    
    metrics = {"sharpe": 2.5}
    ctx.save_metrics(metrics)
    with open(tmp_path / "experiments" / "TEST-001" / "metrics.json", "r") as f:
        loaded_metrics = json.load(f)
    assert loaded_metrics["sharpe"] == 2.5
