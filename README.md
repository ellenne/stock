# Stock Strategy Backtesting Framework

A Python framework for backtesting trading strategies on stocks with proper walk-forward validation to avoid look-ahead bias.

## Features

- **Walk-Forward Backtesting**: Properly separates training and testing periods to simulate real-world conditions
- **No Look-Ahead Bias**: Training data is strictly separated from test data
- **Momentum Strategy**: Implements price momentum strategy with multiple selection criteria
- **Flexible Portfolio Types**: Supports long-only and dollar-neutral portfolios
- **Multiple Weighting Schemes**: Uniform, inverse volatility, and inverse variance weighting
- **Performance Metrics**: Comprehensive performance reporting and visualization

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

```python
from data_fetcher import DataFetcher
from strategies import MomentumStrategy, SelectionCriterion, PortfolioType, WeightingScheme
from backtester import WalkForwardBacktester
from reporting import BacktestReporter

# Initialize components
data_fetcher = DataFetcher()
strategy = MomentumStrategy(
    formation_period=12,
    skip_period=1,
    selection_criterion=SelectionCriterion.CUMULATIVE_RETURN,
    portfolio_type=PortfolioType.LONG_ONLY,
    top_decile=0.1
)

backtester = WalkForwardBacktester(
    strategy=strategy,
    data_fetcher=data_fetcher,
    train_window_months=12,
    test_window_months=1
)

# Run backtest
# CRITICAL: test_start_date ensures training uses ONLY data before this date
result = backtester.backtest(
    tickers=['AAPL', 'MSFT', 'GOOGL'],
    start_date='2023-01-01',  # Need enough history for formation period
    end_date='2024-12-31',
    test_start_date='2024-12-01'  # Test on Dec 2024, train on data before this
)

# Generate report
metrics = backtester.calculate_metrics(result)
reporter = BacktestReporter(result, metrics)
reporter.print_summary()
```

**Important**: The `test_start_date` parameter is critical - it ensures the strategy is trained using ONLY data before this date, preventing look-ahead bias.

## How It Works

### Walk-Forward Validation

The framework implements proper walk-forward backtesting:

1. **Training Period**: Uses historical data (e.g., Jan 2024 - Dec 2024) to:
   - Calculate momentum metrics (cumulative return, mean return, risk-adjusted return)
   - Select stocks based on performance
   - Generate portfolio weights

2. **Testing Period**: Tests the strategy on future data (e.g., Jan 2025) **without** using that period's data for training

3. **Forward Movement**: Moves forward in time and repeats the process

This simulates real-world conditions where you don't know future data when making trading decisions.

### Momentum Strategy

The momentum strategy selects stocks based on past performance:

- **Formation Period (T)**: Number of months to look back (default: 12)
- **Skip Period (S)**: Number of recent months to skip (default: 1)
- **Selection Criteria**:
  - Cumulative return: `R_cum = P(S) / P(S+T) - 1`
  - Mean return: `R_mean = mean(R_i)`
  - Risk-adjusted return: `R_risk_adj = R_mean / σ`

- **Portfolio Construction**:
  - Long-only: Buy top decile performers
  - Dollar-neutral: Buy top decile, short bottom decile

## Example Usage

See `main.py` for a complete example that:
1. Downloads historical data for multiple stocks
2. Runs walk-forward backtest
3. Generates performance reports and visualizations

Run the example:
```bash
python main.py
```

## Project Structure

- `data_fetcher.py`: Downloads and manages stock data
- `strategies.py`: Strategy implementations (base class and momentum strategy)
- `backtester.py`: Walk-forward backtesting engine
- `reporting.py`: Performance metrics and visualization
- `main.py`: Example usage script

## Strategy Parameters

### MomentumStrategy

- `formation_period` (int): Number of months in formation period (T)
- `skip_period` (int): Number of months to skip (S)
- `selection_criterion` (SelectionCriterion): How to rank stocks
- `portfolio_type` (PortfolioType): Long-only or dollar-neutral
- `top_decile` (float): Fraction of stocks to buy (e.g., 0.1 for top 10%)
- `bottom_decile` (float): Fraction of stocks to short (for dollar-neutral)
- `weighting_scheme` (WeightingScheme): How to weight stocks in portfolio

## Performance Metrics

The framework calculates comprehensive KPIs including:

### Capital Tracking
- Initial capital, final value, total profit/loss (in dollars)
- Total return percentage

### Return Metrics
- CAGR (Compound Annual Growth Rate)
- Annualized return
- Mean, median, best, and worst period returns

### Risk Metrics
- Volatility (monthly and annualized)
- Maximum drawdown (percentage and dollar amount)
- Downside deviation

### Risk-Adjusted Returns
- Sharpe Ratio
- Sortino Ratio
- Calmar Ratio

### Win/Loss Statistics
- Win rate
- Average win vs average loss
- Profit factor
- Expectancy

See `KPIs_EXPLAINED.md` for detailed explanations of all metrics.

## Strategy Comparison

Compare multiple strategies side-by-side:

```python
from strategy_comparison import StrategyComparison

# After running backtests for multiple strategies
comparison = StrategyComparison(results_dict, metrics_dict)
comparison.print_comparison()  # Detailed comparison table
comparison.plot_comparison()   # Visual charts
comparison.plot_metrics_radar()  # Radar chart
comparison.export_to_csv('comparison.csv')  # Export to CSV
```

See `compare_strategies.py` for a complete example.

## Notes

- The framework uses `yfinance` to download stock data
- Data is automatically adjusted for splits and dividends
- Returns are calculated monthly
- The backtester ensures no look-ahead bias by strictly separating train/test periods

