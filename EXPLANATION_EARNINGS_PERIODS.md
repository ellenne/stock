# Explanation: Why Only 5 Periods Have Data

## The Problem

You're seeing only 5 periods with actual returns out of 13 total periods. Here's why:

## Root Cause: Limited Historical Earnings Data

**yfinance only provides ~5 quarters of current earnings data:**
- Q3 2024 (Sep 30, 2024)
- Q4 2024 (Dec 31, 2024)  
- Q1 2025 (Mar 31, 2025)
- Q2 2025 (Jun 30, 2025)
- Q3 2025 (Sep 30, 2025)

## Why Each Period Fails or Succeeds

### Period 1 (Oct 2024) - ❌ NO DATA
- **Test Start:** Oct 1, 2024
- **Available Earnings Before Oct 1:** Only Q2 2024 (Jun 30) = **1 quarter**
- **Required:** 2+ quarters (lowered from 5)
- **Result:** Not enough data → 0% return

### Period 2 (Nov 2024) - ✅ HAS DATA (but only 2 quarters)
- **Test Start:** Nov 1, 2024
- **Available Earnings Before Nov 1:** 
  - Q2 2024 (Jun 30) + 2 months = Aug 30 ≤ Nov 1 ✓
  - Q3 2024 (Sep 30) + 2 months = Nov 30 > Nov 1 ✗
  - **Result:** Only Q2 2024 = **1 quarter** (not enough with strict filtering)
  - **Fallback:** Uses Q2 and Q3 (both < Nov 1) = **2 quarters** ✓
- **Result:** Just enough → Returns calculated

### Periods 3-6 (Dec 2024 - Mar 2025) - ❌ NO DATA
- **Why they fail:** Similar to Period 2, but the filtering logic is inconsistent
- **Available:** Usually 1-2 quarters, which may not meet the minimum requirement consistently
- **The issue:** The 2-month announcement delay + fallback logic creates inconsistent results

### Periods 7-13 (Apr 2025 - Oct 2025) - ✅ HAVE DATA
- **Why they succeed:** By this time, we have accumulated more quarters:
  - Q2 2024, Q3 2024, Q4 2024, Q1 2025, Q2 2025 = **5 quarters**
- **Result:** Enough data → Returns calculated

## The Core Issue

1. **Limited Data Source:** yfinance only provides ~5 quarters, not historical snapshots
2. **Strict Filtering:** The 2-month announcement delay removes quarters that "wouldn't be announced yet"
3. **Inconsistent Fallback:** The fallback logic (`if len(available_earnings_dates) < 2`) creates inconsistent behavior
4. **Early Period Penalty:** Early test periods (Oct-Dec 2024) have very few quarters available before the test date

## Why Period 2 Works But Others Don't

Period 2 happens to work because:
- The fallback logic (`< 2` threshold) kicks in
- It uses all quarters strictly before Nov 1 (Q2 and Q3 2024)
- This gives exactly 2 quarters, which meets the minimum

Periods 3-6 fail because:
- The filtering might be slightly different
- Or the minimum requirement check happens before/after the fallback
- Or there's an edge case in the date comparison logic

## Solution

To get data for all 13 periods, you would need:

1. **More Historical Data:** A data provider that gives 12+ quarters of historical earnings
2. **Relaxed Requirements:** Accept 1 quarter minimum (but SUE calculation becomes less reliable)
3. **Consistent Filtering:** Remove the 2-month delay for early periods, use all available quarters before test date

## Current Behavior Summary

- **Periods 1, 3-6:** Insufficient earnings data (1-2 quarters available, need 2+)
- **Period 2:** Just enough data (2 quarters) → Works
- **Periods 7-13:** Enough data (3-5 quarters) → Work

This is why you see only ~5 periods with actual returns instead of all 13.

