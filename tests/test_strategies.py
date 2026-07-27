import pytest
import pandas as pd
from qprp.strategies.base import BaseStrategy

class DummyStrategy(BaseStrategy):
    def _validate_parameters(self) -> None:
        if "fast" not in self.parameters:
            raise ValueError("Missing 'fast' parameter")
            
    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        return pd.DataFrame({'Close': 1.0}, index=data.index)

def test_base_strategy_validation():
    # Should raise error from _validate_parameters
    with pytest.raises(ValueError, match="Missing 'fast'"):
        DummyStrategy({"slow": 20})
        
    # Should succeed
    strategy = DummyStrategy({"fast": 10})
    assert strategy.parameters["fast"] == 10
    
    # Test metadata
    meta = strategy.get_metadata()
    assert meta["strategy_name"] == "DummyStrategy"
    assert meta["parameters"]["fast"] == 10

def test_base_strategy_signals():
    strategy = DummyStrategy({"fast": 10})
    df = pd.DataFrame({"Close": [1, 2, 3]})
    signals = strategy.generate_signals(df)
    assert len(signals) == 3
    assert all(signals == 1.0)
