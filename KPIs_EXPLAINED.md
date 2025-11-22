# Key Performance Indicators (KPIs) Explained

This document explains all the KPIs/metrics calculated by the backtesting framework and how to use them to evaluate and compare strategies.

## 📊 Capital Tracking Metrics

### Initial Capital
- **What it is**: Your starting investment amount
- **How to use**: Set this to your desired investment (e.g., $100,000)
- **Why it matters**: All dollar-based metrics scale with this value

### Final Value
- **What it is**: Portfolio value at the end of the backtest period
- **Formula**: `Initial Capital × (1 + Total Return)`
- **How to use**: Compare final values across strategies to see which grows your capital most

### Total Profit/Loss ($)
- **What it is**: Dollar amount gained or lost
- **Formula**: `Final Value - Initial Capital`
- **How to use**: Direct measure of how much money you made/lost

### Total Return (%)
- **What it is**: Percentage return over entire backtest period
- **Formula**: `(Final Value / Initial Capital) - 1`
- **How to use**: Compare percentage returns across strategies

---

## 📈 Return Metrics

### CAGR (Compound Annual Growth Rate)
- **What it is**: Annualized return assuming compounding
- **Formula**: `(Final Value / Initial Capital)^(1/years) - 1`
- **How to use**: Best metric for comparing long-term performance across different time periods
- **Interpretation**: 
  - > 10%: Excellent
  - 5-10%: Good
  - 0-5%: Moderate
  - < 0%: Poor

### Annualized Return
- **What it is**: Average monthly return annualized
- **Formula**: `(1 + Mean Monthly Return)^12 - 1`
- **How to use**: Shows expected annual return based on average monthly performance

### Mean Monthly Return
- **What it is**: Average return per month
- **How to use**: Understand consistency of returns

### Median Monthly Return
- **What it is**: Middle value of monthly returns
- **How to use**: Less affected by outliers than mean; shows typical performance

### Best Period / Worst Period
- **What it is**: Maximum and minimum single-period returns
- **How to use**: Understand potential for extreme gains/losses

---

## ⚠️ Risk Metrics

### Volatility (Monthly & Annualized)
- **What it is**: Standard deviation of returns (measures variability)
- **How to use**: Higher volatility = more risk
- **Interpretation**:
  - Low volatility (< 10% annual): Stable but may limit returns
  - Medium volatility (10-20%): Balanced risk/return
  - High volatility (> 20%): High risk, potentially high returns

### Max Drawdown
- **What it is**: Largest peak-to-trough decline
- **Formula**: Maximum percentage decline from any peak
- **How to use**: Critical for understanding worst-case scenario
- **Interpretation**:
  - < 10%: Low risk
  - 10-20%: Moderate risk
  - > 20%: High risk

### Downside Deviation
- **What it is**: Volatility of negative returns only
- **How to use**: Measures "bad" volatility (more relevant than total volatility)

---

## 🎯 Risk-Adjusted Return Metrics

### Sharpe Ratio
- **What it is**: Return per unit of risk (volatility)
- **Formula**: `(Annualized Return - Risk-Free Rate) / Annualized Volatility`
- **How to use**: Best single metric for comparing strategies
- **Interpretation**:
  - > 2: Excellent
  - 1-2: Good
  - 0-1: Acceptable
  - < 0: Poor (worse than risk-free rate)

### Sortino Ratio
- **What it is**: Like Sharpe, but uses downside deviation instead of total volatility
- **Formula**: `(Annualized Return - Risk-Free Rate) / Downside Deviation`
- **How to use**: Better than Sharpe for strategies with asymmetric returns
- **Interpretation**: Same scale as Sharpe, but focuses on downside risk

### Calmar Ratio
- **What it is**: Return per unit of maximum drawdown
- **Formula**: `Annualized Return / |Max Drawdown|`
- **How to use**: Emphasizes capital preservation
- **Interpretation**: Higher is better; shows if returns justify drawdown risk

---

## 🎲 Win/Loss Statistics

### Win Rate
- **What it is**: Percentage of periods with positive returns
- **Formula**: `Winning Periods / Total Periods`
- **How to use**: Higher win rate = more consistent strategy
- **Note**: High win rate doesn't guarantee profitability if losses are large

### Average Win / Average Loss
- **What it is**: Mean return of winning vs losing periods
- **How to use**: Compare magnitude of wins vs losses
- **Good sign**: Average win > |Average loss|

### Profit Factor
- **What it is**: Ratio of gross profit to gross loss
- **Formula**: `Sum of Wins / |Sum of Losses|`
- **How to use**: 
  - > 1.5: Good
  - 1.0-1.5: Acceptable
  - < 1.0: Losing strategy

### Expectancy
- **What it is**: Expected return per period
- **Formula**: `(Win Rate × Avg Win) - ((1 - Win Rate) × |Avg Loss|)`
- **How to use**: Positive expectancy = profitable strategy over time
- **Interpretation**: 
  - > 0: Profitable
  - = 0: Break-even
  - < 0: Losing

---

## 📊 How to Compare Strategies

### Step 1: Run Multiple Backtests
```python
# Test different strategies
strategy1 = MomentumStrategy(...)
strategy2 = MomentumStrategy(...)
# ... run backtests for each
```

### Step 2: Use StrategyComparison
```python
from strategy_comparison import StrategyComparison

comparison = StrategyComparison(results_dict, metrics_dict)
comparison.print_comparison()  # Side-by-side table
comparison.plot_comparison()   # Visual comparison
```

### Step 3: Key Metrics to Compare

**For Capital Growth:**
1. **Final Value** - Which strategy grows capital most?
2. **Total Return %** - Which has highest returns?
3. **CAGR** - Which compounds best over time?

**For Risk Management:**
1. **Sharpe Ratio** - Best risk-adjusted return?
2. **Max Drawdown** - Which has lowest downside?
3. **Sortino Ratio** - Best downside risk management?

**For Consistency:**
1. **Win Rate** - Which is most consistent?
2. **Profit Factor** - Which has best win/loss ratio?
3. **Volatility** - Which is most stable?

### Step 4: Decision Framework

**Conservative Investor:**
- Prioritize: Low Max Drawdown, High Sharpe Ratio, High Win Rate
- Accept: Lower total returns for stability

**Aggressive Investor:**
- Prioritize: High Total Return, High CAGR, High Profit Factor
- Accept: Higher volatility and drawdowns

**Balanced Approach:**
- Prioritize: Sharpe Ratio, Calmar Ratio, Expectancy
- Balance: Returns vs Risk

---

## 📈 Visualizations

### Portfolio Value Chart
- Shows how your capital grows over time
- Compare multiple strategies on same chart
- See which strategy performs best in different market conditions

### Cumulative Returns Chart
- Shows return multiple (1.0 = break-even, 2.0 = doubled)
- Useful for comparing relative performance

### Comparison Charts
- Bar charts for key metrics (Returns, Sharpe, Drawdown, Win Rate)
- Radar chart for multi-dimensional comparison

---

## 💡 Best Practices

1. **Always compare with same initial capital** - Ensures fair comparison
2. **Look at multiple metrics** - No single metric tells the whole story
3. **Consider your risk tolerance** - High returns with high drawdowns may not suit you
4. **Check consistency** - High total return but low win rate may be risky
5. **Use walk-forward testing** - Ensures realistic performance expectations

---

## Example: Evaluating a Strategy

**Strategy A:**
- Total Return: 25%
- Sharpe Ratio: 1.8
- Max Drawdown: -12%
- Win Rate: 65%

**Strategy B:**
- Total Return: 30%
- Sharpe Ratio: 1.2
- Max Drawdown: -25%
- Win Rate: 55%

**Analysis:**
- Strategy B has higher returns BUT:
  - Lower Sharpe (worse risk-adjusted)
  - Much higher drawdown (more risk)
  - Lower win rate (less consistent)
- **Verdict**: Strategy A is better for most investors due to better risk-adjusted returns and consistency

---

## Quick Reference: What to Look For

| Metric | Good | Excellent |
|--------|------|-----------|
| CAGR | > 5% | > 10% |
| Sharpe Ratio | > 1.0 | > 2.0 |
| Max Drawdown | < 15% | < 10% |
| Win Rate | > 50% | > 60% |
| Profit Factor | > 1.2 | > 1.5 |
| Calmar Ratio | > 1.0 | > 2.0 |

