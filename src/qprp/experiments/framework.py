import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

logger = logging.getLogger(__name__)

class ExperimentContext:
    """
    Manages the lifecycle and output persistence of a research experiment.
    """
    
    def __init__(self, experiment_id: str, base_dir: str | Path = "results"):
        self.experiment_id = experiment_id
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        self.base_dir = Path(base_dir)
        self.exp_dir = self.base_dir / "experiments" / self.experiment_id
        
        # We don't append timestamp to the main directory to keep structure stable
        # i.e., results/experiments/EXP-001/
        self._create_directories()
        
    def _create_directories(self) -> None:
        """Creates the permanent repository structure for experiment outputs."""
        self.exp_dir.mkdir(parents=True, exist_ok=True)
        (self.base_dir / "reports").mkdir(parents=True, exist_ok=True)
        (self.base_dir / "logs").mkdir(parents=True, exist_ok=True)
        
    def get_log_file(self) -> Path:
        """Returns a path for the execution log of this experiment run."""
        return self.base_dir / "logs" / f"{self.experiment_id}_{self.timestamp}.log"
        
    def save_config(self, config: Dict[str, Any]) -> None:
        """Saves a snapshot of the configuration used for the experiment."""
        path = self.exp_dir / "config_snapshot.json"
        with open(path, "w") as f:
            json.dump(config, f, indent=4)
        logger.info(f"Saved config snapshot to {path}")
            
    def save_metadata(self, metadata: Dict[str, Any]) -> None:
        """Saves experiment execution metadata (e.g. timestamps, strategy used)."""
        full_metadata = {
            "experiment_id": self.experiment_id,
            "timestamp": self.timestamp,
            **metadata
        }
        path = self.exp_dir / "metadata.json"
        with open(path, "w") as f:
            json.dump(full_metadata, f, indent=4)
        logger.info(f"Saved metadata to {path}")
            
    def save_metrics(self, metrics: Dict[str, float]) -> None:
        """Saves computed scientific metrics."""
        path = self.exp_dir / "metrics.json"
        with open(path, "w") as f:
            json.dump(metrics, f, indent=4)
        logger.info(f"Saved metrics to {path}")
