"""
Earnings Momentum Strategy Backtest.
Demonstrates how to backtest the earnings momentum strategy using SUE.
"""

from data_fetcher import DataFetcher
from strategies import EarningsMomentumStrategy, PortfolioType, WeightingScheme
from backtester import WalkForwardBacktester
from reporting import BacktestReporter
import pandas as pd
import os


def main():
    """
    Example: Backtest earnings momentum strategy.
    
    Uses Standardized Unexpected Earnings (SUE) to select stocks:
    SUE_i = (E_i - E^0_i) / σ_i
    """
    
    # Stock universe
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'TSLA', 'META', 'NFLX', 
               'JPM', 'BAC', 'WFC', 'JNJ', 'PFE', 'UNH', 'XOM', 'CVX', 'WMT', 
               'HD', 'MCD', 'DIS', 'V', 'MA']
    
    # Date configuration
    from datetime import datetime
    
    data_start_date = '2023-01-01'
    today = datetime.now()
    # Use end of last complete month
    if today.day == 1:
        last_month = today.replace(day=1) - pd.Timedelta(days=1)
        data_end_date = last_month.strftime('%Y-%m-%d')
    else:
        last_day_prev_month = (today.replace(day=1) - pd.Timedelta(days=1))
        data_end_date = last_day_prev_month.strftime('%Y-%m-%d')
    
    # Test period: Test on periods where we have enough earnings data
    # yfinance provides ~5 quarters of earnings (e.g., Q3 2024 to Q3 2025)
    # To calculate SUE, we need at least 5 quarters before the test period
    # For October 2024 test, we'd only have 1 quarter (Q3 2024), which isn't enough
    # For 2025 tests, we'll have 2-5 quarters available
    # Start testing from March 2025 when we have enough historical earnings
    test_start_date = '2024-10-01'  # Changed to match price momentum for fair comparison
    
    # Initial capital
    initial_capital = 100000.0
    
    # Create earnings momentum strategy
    strategy = EarningsMomentumStrategy(
        portfolio_type=PortfolioType.DOLLAR_NEUTRAL,  # Buy winners, short losers
        top_decile=0.1,  # Top 10% by SUE
        bottom_decile=0.1,  # Bottom 10% by SUE
        weighting_scheme=WeightingScheme.UNIFORM,
        min_quarters=3  # Minimum quarters needed (yfinance provides ~5 quarters)
    )
    
    # Initialize backtester
    data_fetcher = DataFetcher()
    backtester = WalkForwardBacktester(
        strategy=strategy,
        data_fetcher=data_fetcher,
        train_window_months=12,  # Use 12 months for training
        test_window_months=1,    # Test 1 month at a time
    )
    
    # Ensure log directory exists
    log_dir = 'log'
    os.makedirs(log_dir, exist_ok=True)
    
    # Trade log filename
    trade_log_filename = os.path.join(log_dir, 'str_earnings_momentum_trade_log.csv')
    
    # Run backtest
    print("="*80)
    print("EARNINGS MOMENTUM STRATEGY BACKTEST")
    print("="*80)
    print(f"\nTickers: {len(tickers)} stocks")
    print(f"Data period: {data_start_date} to {data_end_date}")
    print(f"Test period: Starting from {test_start_date}")
    print(f"Initial capital: ${initial_capital:,.2f}")
    print(f"\nStrategy parameters:")
    print(f"  Portfolio type: {strategy.portfolio_type.value}")
    print(f"  Top decile: {strategy.top_decile*100}%")
    print(f"  Bottom decile: {strategy.bottom_decile*100}%")
    print(f"  Weighting: {strategy.weighting_scheme.value}")
    print(f"  Min quarters: {strategy.min_quarters}")
    print("\nStrategy: Standardized Unexpected Earnings (SUE)")
    print("  SUE_i = (E_i - E^0_i) / σ_i")
    print("  Where:")
    print("    E_i = Most recent quarterly EPS")
    print("    E^0_i = EPS from 4 quarters ago")
    print("    σ_i = Std dev of unexpected earnings over last 8 quarters")
    print("="*80)
    
    try:
        result = backtester.backtest(
            tickers=tickers,
            start_date=data_start_date,
            end_date=data_end_date,
            test_start_date=test_start_date,
            initial_capital=initial_capital
        )
        
        # Calculate metrics
        metrics = backtester.calculate_metrics(result)
        
        # Generate report
        reporter = BacktestReporter(result, metrics)
        reporter.print_summary()
        
        # Show trade log and verification
        print("\n" + "="*80)
        print("TRADE LOG AND VERIFICATION")
        print("="*80)
        reporter.print_trade_log()
        
        # Show detailed breakdown for first period
        if len(result.periods) > 0:
            print("\n" + "="*80)
            print("DETAILED BREAKDOWN - PERIOD 1")
            print("="*80)
            reporter.print_trade_log(period_num=1)
            reporter.print_portfolio_composition(period_idx=0)
        
        # Export trade log to log folder
        reporter.export_trade_log(trade_log_filename)
        
        # Plot results
        print("\nGenerating plots...")
        reporter.plot_returns()
        reporter.plot_period_returns()
        
    except Exception as e:
        print(f"\nError during backtest: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

