# Statistical Market Analysis Engine

A Python research project for exploring historical equity returns, volatility, correlations, return distributions, and downside risk. It downloads adjusted market prices, computes statistical measures, and exports CSV files and charts.

> **Disclaimer:** This is an educational research project. Historical statistics are not forecasts, and this software is not investment advice.

## Features

- Historical adjusted-price downloads through `yfinance`
- Daily simple returns
- Annualized geometric return and volatility (252 trading days)
- Zero-risk-free-rate Sharpe ratio
- Downside volatility, skewness, and excess kurtosis
- Historical daily 95% Value at Risk (VaR) and Conditional VaR (CVaR)
- Rolling 21-trading-day annualized volatility
- Return correlation matrix
- Price drawdown analysis
- CSV exports and PNG charts

## Project structure

```text
statistical-market-analysis-engine/
├── src/
│   └── market_analysis.py
├── tests/
│   └── test_market_analysis.py
├── outputs/                 # generated locally; excluded from Git
├── .gitignore
├── README.md
└── requirements.txt
```

## Setup

Python 3.10 or newer is recommended.

```bash
git clone https://github.com/James-Roman-Code/statistical-market-analysis-engine.git
cd statistical-market-analysis-engine
python -m venv .venv
```

Activate the environment:

- macOS/Linux: `source .venv/bin/activate`
- Windows PowerShell: `.venv\Scripts\Activate.ps1`

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run

From the project root:

```bash
python -m src.market_analysis
```

Choose different securities and dates:

```bash
python -m src.market_analysis --tickers SPY QQQ IWM KO --start 2018-01-01
```

Specify an end date and output folder:

```bash
python -m src.market_analysis --tickers SPY QQQ --start 2020-01-01 --end 2025-01-01 --output research_output
```

The default universe is `SPY QQQ KO ECHO`. A ticker may have limited history or may not be available from the data provider. If one symbol fails to download, try running the analysis without it.

## Outputs

The output directory contains:

- `adjusted_prices.csv`
- `daily_returns.csv`
- `statistics_summary.csv`
- `normalized_prices.png`
- `rolling_volatility.png`
- `correlation_matrix.png`
- `drawdowns.png`

## Methodology and definitions

Let \(P_t\) denote the adjusted closing price on day \(t\). The simple daily return is:

\[
r_t = \frac{P_t}{P_{t-1}} - 1
\]

Annualized volatility is the sample standard deviation of daily returns multiplied by \(\sqrt{252}\). Annualized return is the compounded geometric return scaled to 252 trading days. The Sharpe ratio shown here assumes a zero risk-free rate; this is a simplifying assumption, not a claim that cash earns zero.

Historical 95% daily VaR is reported as the 5th percentile of daily returns, so it is generally a negative return threshold. Historical CVaR is the average return on observations at or below that threshold. These are historical estimates and can understate risk when market conditions change.

Drawdown is measured relative to the highest adjusted price observed up to each date. Correlations are calculated from overlapping daily return observations.

## Tests

```bash
python -m pytest
```

## Research limitations and next steps

- No transaction costs, taxes, slippage, or liquidity constraints are modeled.
- Annualization assumes 252 trading days per year.
- A zero risk-free rate is used in the displayed Sharpe ratio.
- Historical VaR/CVaR are sensitive to the sample period and do not guarantee future loss bounds.
- Data availability, ticker history, and adjusted-price methodology depend on the external data provider.

Planned extensions: benchmark-relative metrics, rolling correlations, formal normality tests, bootstrap confidence intervals, and a reproducible research notebook.
