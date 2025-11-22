"""
Example demonstrating walk-forward backtesting with proper train/test separation.

This example shows how to test a strategy on January 2025 using ONLY data
from before January 2025 (e.g., Jan 2024 - Dec 2024) for training.
"""

from data_fetcher import DataFetcher
from strategies import MomentumStrategy, SelectionCriterion, PortfolioType, WeightingScheme
from backtester import WalkForwardBacktester
from reporting import BacktestReporter


def example_walk_forward_test():
    """
    Example: Test momentum strategy on Jan 2025 using data from Jan-Dec 2024.
    
    This demonstrates the critical requirement: NO LOOK-AHEAD BIAS.
    The strategy is trained on data BEFORE the test period.
    """
    
    # Small set of stocks for demonstration
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'TSLA', 'META', 'NFLX']
    
    # IMPORTANT: Download data that includes both training and test periods
    # We need data from before the test period for training
    data_start_date = '2023-01-01'  # Start early to have enough history
    data_end_date = '2025-01-31'     # Include test period
    
    # CRITICAL: Specify test start date
    # The backtester will use ONLY data BEFORE this date for training
    test_start_date = '2025-01-01'   # Test on January 2025
    
    print("="*70)
    print("WALK-FORWARD BACKTESTING EXAMPLE")
    print("="*70)
    print(f"\nThis example demonstrates proper walk-forward validation:")
    print(f"1. Training data: Before {test_start_date} (e.g., Jan 2024 - Dec 2024)")
    print(f"2. Test data: {test_start_date} onwards")
    print(f"3. Strategy is trained WITHOUT seeing test period data")
    print("="*70)
    
    # Create momentum strategy
    strategy = MomentumStrategy(
        formation_period=12,  # Look back 12 months
        skip_period=1,        # Skip most recent 1 month
        selection_criterion=SelectionCriterion.CUMULATIVE_RETURN,
        portfolio_type=PortfolioType.LONG_ONLY,
        top_decile=0.2,  # Top 20% (for small universe)
        weighting_scheme=WeightingScheme.UNIFORM
    )
    
    # Initialize backtester
    data_fetcher = DataFetcher()
    backtester = WalkForwardBacktester(
        strategy=strategy,
        data_fetcher=data_fetcher,
        train_window_months=12,  # Use 12 months for training
        test_window_months=1,    # Test 1 month at a time
    )
    
    # Run backtest
    try:
        result = backtester.backtest(
            tickers=tickers,
            start_date=data_start_date,
            end_date=data_end_date,
            test_start_date=test_start_date  # CRITICAL: This ensures no look-ahead
        )
        
        # Calculate and display metrics
        metrics = backtester.calculate_metrics(result)
        reporter = BacktestReporter(result, metrics)
        reporter.print_summary()
        
        # Show portfolio composition
        if len(result.periods) > 0:
            print("\n" + "="*70)
            reporter.print_portfolio_composition(period_idx=0)
        
        # Generate plots
        print("\nGenerating visualizations...")
        reporter.plot_returns()
        reporter.plot_period_returns()
        
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    example_walk_forward_test()

