from abc import ABC, abstractmethod
import pandas as pd
from typing import Any, Dict

class BaseStrategy(ABC):
    """
    Abstract base class for all trading strategies in the research platform.
    Ensures a consistent interface for executing experiments.
    """
    
    def __init__(self, parameters: Dict[str, Any]):
        """
        Initializes the strategy with a given set of parameters.
        """
        self.parameters = parameters
        self._validate_parameters()

    @abstractmethod
    def _validate_parameters(self) -> None:
        """
        Validates that all required parameters are present in self.parameters.
        Must be implemented by subclasses.
        """
        pass

    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generates trading signals for a given dataset.
        
        Args:
            data: Market data DataFrame.
            
        Returns:
            A pandas DataFrame of target positions or signals, indexed identically to 'data'.
            For single-asset strategies, this should be a 1-column DataFrame whose column 
            name aligns with the target asset in the market data.
        """
        pass
        
    def get_metadata(self) -> Dict[str, Any]:
        """
        Returns metadata about the strategy for experiment tracking.
        """
        return {
            "strategy_name": self.__class__.__name__,
            "parameters": self.parameters
        }
