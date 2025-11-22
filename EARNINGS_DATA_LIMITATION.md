# Earnings Data Limitation

## Issue

The earnings momentum strategy requires historical quarterly earnings data, but **yfinance only provides ~5 quarters of current earnings data**, not historical snapshots.

## What This Means

- **Ideal**: For each test period, we'd use earnings data as it was available at that time
- **Reality**: yfinance provides current earnings (e.g., Q3 2024 to Q3 2025)
- **Problem**: When testing on October 2024, we should only use earnings announced by then, but yfinance gives us current data

## Current Solution

The strategy now:
1. Uses available earnings data from yfinance
2. Filters to ensure no earnings from AFTER the test period are used
3. Requires at least 5 quarters (reduced from 12) to calculate SUE
4. Uses a simplified SUE calculation when limited data is available

## Limitations

- **Not a true historical backtest**: We're using current earnings data, not historical snapshots
- **Limited quarters**: Only ~5 quarters available vs ideal 12+ quarters
- **May have some look-ahead bias**: Since we're using current data structure

## Alternative Solutions

For a proper earnings momentum backtest, you would need:
1. **Historical earnings database** (e.g., Compustat, Bloomberg)
2. **Earnings announcement dates** (not just quarter-end dates)
3. **Historical snapshots** of earnings as they were available at each point in time

## Current Workaround

The code now:
- Uses all available earnings up to test period start
- Calculates SUE with available data (minimum 5 quarters)
- Logs warnings when data is limited
- Still ensures no future earnings are used for current period decisions

## Recommendation

For production use, consider:
- Using a professional data provider (Compustat, Bloomberg, etc.)
- Implementing proper historical earnings data storage
- Using earnings announcement dates rather than quarter-end dates

