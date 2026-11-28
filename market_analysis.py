"""Statistical Market Analysis Engine.

Downloads adjusted market prices and computes descriptive return/risk statistics.
This is an educational research tool, not investment advice.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

TRADING_DAYS = 252


def download_prices(tickers: list[str], start: str, end: str | None = None) -> pd.DataFrame:
    """Download adjusted close prices for the requested tickers."""
    try:
        import yfinance as yf
    except ImportError as exc:
        raise ImportError("Install project dependencies with: python -m pip install -r requirements.txt") from exc

    raw = yf.download(
        tickers=tickers,
        start=start,
        end=end,
        auto_adjust=True,
        progress=False,
        group_by="column",
    )
    if raw.empty:
        raise ValueError("No market data returned. Check ticker symbols and date range.")

    # yfinance returns a MultiIndex for multiple tickers and a flat frame for one.
    if isinstance(raw.columns, pd.MultiIndex):
        if "Close" in raw.columns.get_level_values(0):
            prices = raw["Close"].copy()
        else:
            raise ValueError("Downloaded data did not contain Close prices.")
    else:
        close_col = "Close" if "Close" in raw.columns else None
        if close_col is None:
            raise ValueError("Downloaded data did not contain Close prices.")
        prices = raw[[close_col]].rename(columns={close_col: tickers[0]})

    prices = prices.dropna(how="all").sort_index()
    prices = prices.dropna(axis=1, how="all")
    if prices.empty:
        raise ValueError("No usable price observations were found.")
    return prices


def calculate_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Calculate simple daily percentage returns."""
    return prices.pct_change(fill_method=None).dropna(how="all")


def summarize_returns(returns: pd.DataFrame) -> pd.DataFrame:
    """Create annualized descriptive statistics for each return series."""
    rows: dict[str, dict[str, float]] = {}
    for ticker in returns.columns:
        series = returns[ticker].dropna()
        if series.empty:
            continue
        annualized_return = (1 + series).prod() ** (TRADING_DAYS / len(series)) - 1
        annualized_volatility = series.std(ddof=1) * np.sqrt(TRADING_DAYS)
        downside = series[series < 0]
        downside_volatility = downside.std(ddof=1) * np.sqrt(TRADING_DAYS) if len(downside) > 1 else np.nan
        rows[ticker] = {
            "Observations": float(len(series)),
            "Annualized Return": annualized_return,
            "Annualized Volatility": annualized_volatility,
            "Sharpe Ratio (rf=0)": (annualized_return / annualized_volatility) if annualized_volatility else np.nan,
            "Downside Volatility": downside_volatility,
            "Skewness": stats.skew(series, bias=False) if len(series) > 2 else np.nan,
            "Excess Kurtosis": stats.kurtosis(series, fisher=True, bias=False) if len(series) > 3 else np.nan,
            "Historical VaR 95% (daily)": series.quantile(0.05),
            "Historical CVaR 95% (daily)": series[series <= series.quantile(0.05)].mean(),
        }
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("Ticker")


def calculate_drawdowns(prices: pd.DataFrame) -> pd.DataFrame:
    """Calculate drawdown from each series' running price peak."""
    running_peak = prices.cummax()
    return prices.div(running_peak).sub(1)


def save_charts(prices: pd.DataFrame, returns: pd.DataFrame, output_dir: Path) -> None:
    """Save normalized prices, rolling volatility, and return correlation charts."""
    output_dir.mkdir(parents=True, exist_ok=True)

    normalized = prices.div(prices.iloc[0]).mul(100)
    ax = normalized.plot(figsize=(12, 6), title="Normalized Price Performance (Start = 100)")
    ax.set_ylabel("Indexed price")
    ax.set_xlabel("Date")
    plt.tight_layout()
    plt.savefig(output_dir / "normalized_prices.png", dpi=160)
    plt.close()

    rolling_vol = returns.rolling(21).std() * np.sqrt(TRADING_DAYS)
    ax = rolling_vol.plot(figsize=(12, 6), title="21-Day Rolling Annualized Volatility")
    ax.set_ylabel("Annualized volatility")
    ax.set_xlabel("Date")
    plt.tight_layout()
    plt.savefig(output_dir / "rolling_volatility.png", dpi=160)
    plt.close()

    corr = returns.corr()
    fig, ax = plt.subplots(figsize=(8, 6))
    image = ax.imshow(corr, vmin=-1, vmax=1, cmap="coolwarm")
    ax.set_xticks(range(len(corr.columns)), corr.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(corr.index)), corr.index)
    ax.set_title("Daily Return Correlation Matrix")
    fig.colorbar(image, ax=ax, label="Correlation")
    fig.tight_layout()
    fig.savefig(output_dir / "correlation_matrix.png", dpi=160)
    plt.close(fig)

    drawdowns = calculate_drawdowns(prices)
    ax = drawdowns.plot(figsize=(12, 6), title="Historical Drawdowns")
    ax.set_ylabel("Drawdown")
    ax.set_xlabel("Date")
    plt.tight_layout()
    plt.savefig(output_dir / "drawdowns.png", dpi=160)
    plt.close()


def run_analysis(tickers: list[str], start: str, end: str | None, output_dir: Path) -> pd.DataFrame:
    prices = download_prices(tickers, start, end)
    returns = calculate_returns(prices)
    summary = summarize_returns(returns)
    output_dir.mkdir(parents=True, exist_ok=True)
    prices.to_csv(output_dir / "adjusted_prices.csv")
    returns.to_csv(output_dir / "daily_returns.csv")
    summary.to_csv(output_dir / "statistics_summary.csv")
    save_charts(prices, returns, output_dir)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze historical market returns and risk.")
    parser.add_argument("--tickers", nargs="+", default=["SPY", "QQQ", "KO", "ECHO"])
    parser.add_argument("--start", default="2021-01-01", help="Start date (YYYY-MM-DD).")
    parser.add_argument("--end", default=None, help="End date (YYYY-MM-DD), exclusive.")
    parser.add_argument("--output", default="outputs", help="Directory for CSV files and charts.")
    args = parser.parse_args()
    summary = run_analysis(args.tickers, args.start, args.end, Path(args.output))
    pd.set_option("display.max_columns", None)
    print("\nSTATISTICAL MARKET ANALYSIS\n")
    print(summary.to_string(float_format=lambda value: f"{value:,.4f}"))
    print(f"\nFiles saved to: {args.output}/")


if __name__ == "__main__":
    main()
