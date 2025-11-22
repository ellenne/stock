"""
Price Momentum Strategy Backtest.
Example usage of the momentum strategy backtesting framework.
"""

from data_fetcher import DataFetcher
from strategies import MomentumStrategy, SelectionCriterion, PortfolioType, WeightingScheme
from backtester import WalkForwardBacktester
from reporting import BacktestReporter
import pandas as pd
import os


def main():
    """
    Example: Backtest momentum strategy on S&P 500 stocks.
    
    This demonstrates the walk-forward backtesting approach:
    1. Download data from Jan 2024 to present
    2. Use data from Jan 2024 - Dec 2024 to train/calibrate strategy
    3. Test strategy on Jan 2025 (without using Jan 2025 data for training)
    """
    
    # Configuration
    # Example: S&P 500 stocks (using a subset for demonstration)
    # In practice, you would use a larger universe
    tickers = [
        'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA',  # Tech
        'JPM', 'BAC', 'WFC',  # Financials
        'JNJ', 'PFE', 'UNH',  # Healthcare
        'XOM', 'CVX',  # Energy
        'WMT', 'HD', 'MCD',  # Consumer
        'DIS', 'NFLX',  # Media
        'TSLA', 'F',  # Auto
        'V', 'MA',  # Payments
    ]
    
    # Date configuration
    # Download data starting from Jan 2023 (need enough history for formation period)
    # End date: end of last complete month (for monthly returns)
    from datetime import datetime
    import calendar
    
    data_start_date = '2023-01-01'
    today = datetime.now()
    # Use end of last complete month
    if today.day == 1:
        # If today is first of month, use end of previous month
        last_month = today.replace(day=1) - pd.Timedelta(days=1)
        data_end_date = last_month.strftime('%Y-%m-%d')
    else:
        # Use end of previous month
        last_day_prev_month = (today.replace(day=1) - pd.Timedelta(days=1))
        data_end_date = last_day_prev_month.strftime('%Y-%m-%d')
    
    # Test period: Test on recent complete months
    # Set to a date that ensures we have complete monthly data
    # For example, test from October 2024 onwards (adjust based on current date)
    test_start_date = '2024-10-01'  # Start testing from October 2024 (complete months)
    
    # Strategy configuration
    strategy = MomentumStrategy(
        formation_period=12,  # T = 12 months
        skip_period=1,  # S = 1 month skip
        selection_criterion=SelectionCriterion.CUMULATIVE_RETURN,
        portfolio_type=PortfolioType.LONG_ONLY,  # Can change to DOLLAR_NEUTRAL
        top_decile=0.1,  # Top 10% of stocks
        bottom_decile=0.1,  # Bottom 10% (only used for dollar-neutral)
        weighting_scheme=WeightingScheme.UNIFORM
    )
    
    # Initialize components
    data_fetcher = DataFetcher()
    
    backtester = WalkForwardBacktester(
        strategy=strategy,
        data_fetcher=data_fetcher,
        train_window_months=12,  # Use 12 months for training
        test_window_months=1,  # Test on 1 month at a time
        rebalance_frequency='M'
    )
    
    # Initial capital
    initial_capital = 100000.0  # $100,000
    
    # Ensure log directory exists
    log_dir = 'log'
    os.makedirs(log_dir, exist_ok=True)
    
    # Trade log filename
    trade_log_filename = os.path.join(log_dir, 'str_price_momentum_trade_log.csv')
    
    # Run backtest
    print("="*60)
    print("PRICE MOMENTUM STRATEGY BACKTEST")
    print("="*60)
    print(f"\nTickers: {len(tickers)} stocks")
    print(f"Data period: {data_start_date} to {data_end_date}")
    print(f"Test period: Starting from {test_start_date}")
    print(f"Initial capital: ${initial_capital:,.2f}")
    print(f"\nStrategy parameters:")
    print(f"  Formation period: {strategy.formation_period} months")
    print(f"  Skip period: {strategy.skip_period} months")
    print(f"  Selection criterion: {strategy.selection_criterion.value}")
    print(f"  Portfolio type: {strategy.portfolio_type.value}")
    print(f"  Top decile: {strategy.top_decile*100}%")
    print(f"  Weighting: {strategy.weighting_scheme.value}")
    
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
        reporter.print_trade_log()  # Print summary
        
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

