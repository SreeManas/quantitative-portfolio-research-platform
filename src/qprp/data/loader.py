import logging
from pathlib import Path
from typing import Dict, Union

import pandas as pd

from qprp.data.validation import validate_ohlcv, DataValidationError

logger = logging.getLogger(__name__)

def load_csv(file_path: Union[str, Path]) -> pd.DataFrame:
    """
    Loads an OHLCV dataset from a CSV file and validates its integrity.
    
    Args:
        file_path: Path to the CSV file.
        
    Returns:
        A validated pandas DataFrame with a DatetimeIndex and OHLCV columns.
        
    Raises:
        FileNotFoundError: If the file does not exist.
        DataValidationError: If the loaded data fails validation or cannot be parsed.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Data file not found: {path}")
        
    try:
        # Load the CSV, assuming the first column is the datetime index
        df = pd.read_csv(path, index_col=0, parse_dates=True)
    except Exception as e:
        raise DataValidationError(f"Failed to parse CSV {path}: {str(e)}") from e
        
    try:
        validate_ohlcv(df)
    except DataValidationError as e:
        raise DataValidationError(f"Validation failed for {path}: {str(e)}") from e
        
    logger.info(f"Successfully loaded and validated {path} ({len(df)} rows)")
    return df

def load_multiple_csvs(file_paths: Dict[str, Union[str, Path]]) -> Dict[str, pd.DataFrame]:
    """
    Loads multiple OHLCV datasets from CSV files and ensures they all pass validation.
    
    Args:
        file_paths: Dictionary mapping asset names/tickers to their file paths.
        
    Returns:
        Dictionary mapping asset names to validated DataFrames.
    """
    datasets = {}
    for asset_name, path in file_paths.items():
        datasets[asset_name] = load_csv(path)
    return datasets
