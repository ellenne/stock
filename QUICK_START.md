# Quick Start Guide - Running Your Strategy

## Step 1: Activate Virtual Environment

Open PowerShell in the project directory and activate the virtual environment:

```powershell
cd "C:\Users\lneri\Documents\15. Git Repo\stock"
.\my_venv\Scripts\Activate.ps1
```

You should see `(my_venv)` in your prompt.

## Step 2: Run a Single Strategy

### Option A: Run the Default Example (main.py)

```powershell
python main.py
```

This will:
- Download stock data for the configured tickers
- Run a momentum strategy backtest
- Display comprehensive performance metrics
- Show portfolio value charts

### Option B: Run Walk-Forward Example

```powershell
python example_walk_forward.py
```

This demonstrates proper walk-forward validation.

## Step 3: Compare Multiple Strategies

To compare different strategy variations:

```powershell
python compare_strategies.py
```

This will:
- Test 4 different momentum strategy variations
- Compare them side-by-side
- Generate comparison charts and tables
- Export results to CSV

## Step 4: Customize Your Strategy

Edit `main.py` to customize:

### Change Stocks
```python
tickers = ['AAPL', 'MSFT', 'GOOGL', ...]  # Add your stocks
```

### Change Initial Capital
```python
initial_capital = 100000.0  # Change to your desired amount
```

### Change Strategy Parameters
```python
strategy = MomentumStrategy(
    formation_period=12,  # Look back 12 months
    skip_period=1,        # Skip 1 month
    selection_criterion=SelectionCriterion.CUMULATIVE_RETURN,  # or RISK_ADJUSTED_RETURN
    portfolio_type=PortfolioType.LONG_ONLY,  # or DOLLAR_NEUTRAL
    top_decile=0.1,       # Top 10% of stocks
    weighting_scheme=WeightingScheme.UNIFORM  # or INVERSE_VOLATILITY
)
```

### Change Date Range
```python
data_start_date = '2023-01-01'  # Start date for data
data_end_date = '2024-12-31'    # End date
test_start_date = '2024-12-01'  # When to start testing
```

## What You'll See

### Console Output
- Data fetching progress
- Training/testing periods
- Comprehensive performance metrics:
  - Capital tracking (initial, final, profit/loss)
  - Return metrics (CAGR, annualized return, etc.)
  - Risk metrics (volatility, max drawdown)
  - Risk-adjusted returns (Sharpe, Sortino, Calmar)
  - Win/loss statistics

### Charts
- Portfolio value over time
- Cumulative returns
- Period-by-period returns
- (If comparing) Side-by-side comparison charts

## Troubleshooting

### "No data found for [ticker]"
- Check if the ticker symbol is correct
- Some stocks may not have data for the date range
- Try a different date range

### "No valid test periods found"
- Ensure you have enough historical data
- Increase `data_start_date` to earlier date
- Reduce `train_window_months` if needed

### Charts don't show
- Make sure matplotlib backend is working
- On some systems, you may need to set: `matplotlib.use('TkAgg')`

## Next Steps

1. **Understand Metrics**: Read `KPIs_EXPLAINED.md` to understand all metrics
2. **Compare Strategies**: Use `compare_strategies.py` to test variations
3. **Customize**: Modify strategy parameters to find what works best
4. **Export Results**: Results can be exported to CSV for further analysis

## Example: Quick Test Run

```powershell
# Activate environment
.\my_venv\Scripts\Activate.ps1

# Run single strategy
python main.py

# Or compare multiple strategies
python compare_strategies.py
```

That's it! Your backtest will run and show you all the performance metrics.

