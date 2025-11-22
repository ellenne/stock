# Verification Guide

This guide will help you verify that everything is working correctly after the setup.

## Quick Verification

Run the verification script:

```powershell
python verify_setup.py
```

This will check:
- ✓ All required files exist
- ✓ Log folder exists and is writable
- ✓ Python dependencies are installed
- ✓ All modules can be imported
- ✓ Strategy scripts are syntactically correct

## Step-by-Step Manual Verification

### Step 1: Check Files Exist

Verify these files are present:
- `str_price_momentum.py` (renamed from main.py)
- `str_earnings_momentum.py` (renamed from example_earnings_momentum.py)
- `compare_price_vs_earnings.py`
- `log/` folder (should be created automatically)

### Step 2: Test Price Momentum Strategy

```powershell
python str_price_momentum.py
```

**Expected results:**
- ✓ Script runs without errors
- ✓ Creates `log/str_price_momentum_trade_log.csv`
- ✓ Shows 13 periods (Oct 2024 to Oct 2025)
- ✓ Displays performance metrics
- ✓ Shows trade log summary

**Check the trade log:**
- Open `log/str_price_momentum_trade_log.csv`
- Should have columns: Period, Train_Start, Train_End, Test_Start, Test_End, Ticker, Weight, Position_Type, Portfolio_Return, Valid_No_Lookahead
- Should have multiple rows (one per position per period)
- All `Valid_No_Lookahead` should be `True`

### Step 3: Test Earnings Momentum Strategy

```powershell
python str_earnings_momentum.py
```

**Expected results:**
- ✓ Script runs without errors
- ✓ Creates `log/str_earnings_momentum_trade_log.csv`
- ✓ Shows 13 periods (same as price momentum)
- ✓ Some periods may show 0% return (when earnings data is insufficient)
- ✓ Displays performance metrics

**Check the trade log:**
- Open `log/str_earnings_momentum_trade_log.csv`
- Should have same structure as price momentum log
- May have rows with `Ticker='NONE'` for periods without signals
- All `Valid_No_Lookahead` should be `True`

### Step 4: Test Strategy Comparison

```powershell
python compare_price_vs_earnings.py
```

**Expected results:**
- ✓ Script runs without errors
- ✓ Runs both strategies sequentially
- ✓ Creates `log/strategy_comparison.csv`
- ✓ Displays side-by-side comparison table
- ✓ Shows which strategy performed better
- ✓ Generates comparison plots (if matplotlib backend available)

**Check the comparison:**
- Open `log/strategy_comparison.csv`
- Should have both strategies with their metrics
- Compare Total Return, Sharpe Ratio, Max Drawdown, etc.

## Verification Checklist

After running all scripts, verify:

- [ ] `log/` folder exists
- [ ] `log/str_price_momentum_trade_log.csv` exists and has data
- [ ] `log/str_earnings_momentum_trade_log.csv` exists and has data
- [ ] `log/strategy_comparison.csv` exists (if comparison was run)
- [ ] Both strategies show 13 periods
- [ ] Trade logs contain all required columns
- [ ] All `Valid_No_Lookahead` flags are `True`
- [ ] No errors in console output

## Common Issues and Solutions

### Issue: "No module named 'yfinance'"
**Solution:** `pip install yfinance pandas numpy matplotlib seaborn`

### Issue: "Permission denied: 'log/...csv'"
**Solution:** Close Excel or any program that has the CSV file open

### Issue: "No signals generated for this period"
**Solution:** This is normal for earnings momentum when earnings data is insufficient. The period will show 0% return.

### Issue: "FileNotFoundError: log/..."
**Solution:** The log folder should be created automatically. If not, create it manually: `mkdir log`

## Replicating Trades from Logs

To replicate a trade from the CSV:

1. **Identify the period:**
   - Look at `Period`, `Test_Start`, `Test_End` columns

2. **See what positions to take:**
   - Filter rows for that period
   - Look at `Ticker`, `Weight`, `Position_Type` columns

3. **Calculate dollar amounts:**
   - If initial capital is $100,000 and Weight is 0.5 (50%)
   - Investment = $100,000 × 0.5 = $50,000

4. **Verify training data:**
   - Check `Train_Start` and `Train_End` to see what data was used
   - Ensure `Valid_No_Lookahead` is `True`

5. **Check the result:**
   - Look at `Portfolio_Return` to see the period's return

## Example: Replicating Period 1

From `log/str_price_momentum_trade_log.csv`:

```
Period: 1
Train_Start: 2023-10-01
Train_End: 2024-10-01
Test_Start: 2024-10-01
Test_End: 2024-10-31
Ticker: NFLX, Weight: 0.5 (50%)
Ticker: NVDA, Weight: 0.5 (50%)
Portfolio_Return: 0.0796 (7.96%)
```

**To replicate:**
1. Use data from Oct 2023 to Sep 2024 to calculate momentum
2. Select top 10% performers (NFLX and NVDA in this case)
3. Invest 50% in NFLX, 50% in NVDA on Oct 1, 2024
4. Hold until Oct 31, 2024
5. Expected return: 7.96%

## Success Criteria

✅ **Everything works if:**
- All scripts run without errors
- Trade logs are created in `log/` folder
- Both strategies have same number of periods (13)
- Trade logs contain detailed transaction information
- All validation flags show `True`
- Comparison shows meaningful differences between strategies

If all checks pass, you're ready to use the backtesting framework!

