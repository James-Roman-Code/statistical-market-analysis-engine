import numpy as np
import pandas as pd

from src.market_analysis import calculate_drawdowns, calculate_returns, summarize_returns


def test_calculate_returns():
    prices = pd.DataFrame({"TEST": [100.0, 110.0, 99.0]})
    result = calculate_returns(prices)
    assert np.isclose(result.iloc[0, 0], 0.10)
    assert np.isclose(result.iloc[1, 0], -0.10)


def test_drawdown_from_peak():
    prices = pd.DataFrame({"TEST": [100.0, 120.0, 90.0]})
    result = calculate_drawdowns(prices)
    assert np.isclose(result.iloc[-1, 0], -0.25)


def test_summary_has_expected_metrics():
    returns = pd.DataFrame({"TEST": [0.01, -0.02, 0.015, 0.005, -0.01]})
    result = summarize_returns(returns)
    assert "Annualized Volatility" in result.columns
    assert "Historical VaR 95% (daily)" in result.columns
