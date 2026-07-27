import logging
from pathlib import Path
from typing import Dict, List, Optional, Union
import pandas as pd
import yfinance as yf

logger = logging.getLogger(__name__)

class DataDownloadError(Exception):
    """Exception raised for errors during market data download."""
    pass

def download_asset(ticker: str, start_date: str, end_date: str) -> pd.DataFrame:
    """
    Downloads OHLCV data for a single asset from Yahoo Finance.
    
    Args:
        ticker: The ticker symbol (e.g., '^GSPC').
        start_date: Start date (YYYY-MM-DD).
        end_date: End date (YYYY-MM-DD).
        
    Returns:
        A pandas DataFrame containing Open, High, Low, Close, Volume with a DatetimeIndex.
        
    Raises:
        DataDownloadError: If download fails or data is missing required columns.
    """
    try:
        logger.info(f"Downloading {ticker} from {start_date} to {end_date}...")
        data = yf.download(ticker, start=start_date, end=end_date, progress=False)
        
        if data.empty:
            raise DataDownloadError(f"No data returned for ticker {ticker}.")
            
        # yfinance sometimes returns a multiindex for columns if multiple tickers are requested
        # Even for single tickers in newer versions (yfinance>=0.2.36), it might. Let's ensure it's flat.
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)
            
        required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
        missing = [col for col in required_cols if col not in data.columns]
        if missing:
            raise DataDownloadError(f"Missing expected OHLCV columns for {ticker}: {missing}")
            
        return data[required_cols] # Ensure standard ordering
    except Exception as e:
        if isinstance(e, DataDownloadError):
            raise
        logger.error(f"Failed to download {ticker}: {str(e)}")
        raise DataDownloadError(f"Failed to download {ticker}: {str(e)}") from e

def download_multiple_assets(tickers: List[str], start_date: str, end_date: str, 
                           save_dir: Optional[Union[str, Path]] = None) -> Dict[str, pd.DataFrame]:
    """
    Downloads OHLCV data for multiple assets and optionally saves them to disk.
    
    Args:
        tickers: List of ticker symbols.
        start_date: Start date (YYYY-MM-DD).
        end_date: End date (YYYY-MM-DD).
        save_dir: Optional directory to save raw CSV files.
        
    Returns:
        A dictionary mapping tickers to their OHLCV DataFrames.
        
    Raises:
        DataDownloadError: If any requested asset fails to download.
    """
    results = {}
    errors = []
    
    for ticker in tickers:
        try:
            df = download_asset(ticker, start_date, end_date)
            results[ticker] = df
            
            if save_dir:
                save_path = Path(save_dir)
                save_path.mkdir(parents=True, exist_ok=True)
                # Clean ticker for filename (e.g., ^GSPC -> GSPC, GC=F -> GC_F)
                clean_ticker = ticker.replace('^', '').replace('=', '_')
                file_path = save_path / f"{clean_ticker}_raw.csv"
                df.to_csv(file_path)
                logger.info(f"Saved {ticker} to {file_path}")
        except DataDownloadError as e:
            errors.append(str(e))
            
    if errors:
        error_msg = "\n".join(errors)
        logger.error(f"Some downloads failed:\n{error_msg}")
        raise DataDownloadError(f"Failed to download all requested assets:\n{error_msg}")
        
    return results
