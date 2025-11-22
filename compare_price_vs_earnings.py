"""
Compare Price Momentum vs Earnings Momentum strategies.
This script runs both strategies on the same data and periods for fair comparison.
"""

from data_fetcher import DataFetcher
from strategies import MomentumStrategy, EarningsMomentumStrategy, SelectionCriterion, PortfolioType, WeightingScheme
from backtester import WalkForwardBacktester
from reporting import BacktestReporter
from strategy_comparison import StrategyComparison
from datetime import datetime
import pandas as pd


def main():
    """
    Compare Price Momentum vs Earnings Momentum strategies.
    """
    
    # Stock universe (same for both strategies)
    tickers = [
        'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'TSLA', 'META', 'NFLX',
        'JPM', 'BAC', 'WFC',
        'JNJ', 'PFE', 'UNH',
        'XOM', 'CVX',
        'WMT', 'HD', 'MCD',
        'DIS', 'V', 'MA',
    ]
    
    # Date configuration (same for both strategies)
    data_start_date = '2023-01-01'
    today = datetime.now()
    # Use end of last complete month
    if today.day == 1:
        last_month = today.replace(day=1) - pd.Timedelta(days=1)
        data_end_date = last_month.strftime('%Y-%m-%d')
    else:
        last_day_prev_month = (today.replace(day=1) - pd.Timedelta(days=1))
        data_end_date = last_day_prev_month.strftime('%Y-%m-%d')
    
    # Test period: Start from October 2024 (same for both)
    # Note: Earnings strategy will use 0% return for periods without enough earnings data
    test_start_date = '2024-10-01'
    
    # Ensure log directory exists
    import os
    log_dir = 'log'
    os.makedirs(log_dir, exist_ok=True)
    
    # Initial capital
    initial_capital = 100000.0  # $100,000
    
    # Initialize data fetcher
    data_fetcher = DataFetcher()
    
    # Define strategies to compare
    strategies_config = {
        'Price_Momentum': MomentumStrategy(
            formation_period=12,
            skip_period=1,
            selection_criterion=SelectionCriterion.CUMULATIVE_RETURN,
            portfolio_type=PortfolioType.LONG_ONLY,
            top_decile=0.1,
            weighting_scheme=WeightingScheme.UNIFORM
        ),
        'Earnings_Momentum': EarningsMomentumStrategy(
            portfolio_type=PortfolioType.DOLLAR_NEUTRAL,
            top_decile=0.1,
            bottom_decile=0.1,
            weighting_scheme=WeightingScheme.UNIFORM,
            min_quarters=3  # Accept 3+ quarters due to yfinance limitation
        ),
    }
    
    print("="*80)
    print("STRATEGY COMPARISON: PRICE MOMENTUM vs EARNINGS MOMENTUM")
    print("="*80)
    print(f"\nComparing {len(strategies_config)} strategies:")
    for name in strategies_config.keys():
        print(f"  - {name}")
    print(f"\nTickers: {len(tickers)} stocks")
    print(f"Initial Capital: ${initial_capital:,.2f}")
    print(f"Data Period: {data_start_date} to {data_end_date}")
    print(f"Test Period: Starting from {test_start_date}")
    print("="*80)
    
    # Run backtests for each strategy
    results = {}
    metrics_dict = {}
    
    for strategy_name, strategy in strategies_config.items():
        print(f"\n{'='*80}")
        print(f"Running backtest for: {strategy_name}")
        print(f"{'='*80}")
        
        backtester = WalkForwardBacktester(
            strategy=strategy,
            data_fetcher=data_fetcher,
            train_window_months=12,
            test_window_months=1,
        )
        
        try:
            result = backtester.backtest(
                tickers=tickers,
                start_date=data_start_date,
                end_date=data_end_date,
                test_start_date=test_start_date,
                initial_capital=initial_capital
            )
            
            metrics = backtester.calculate_metrics(result)
            results[strategy_name] = result
            metrics_dict[strategy_name] = metrics
            
            # Print individual summary
            print(f"\n{strategy_name} Summary:")
            print("-" * 80)
            reporter = BacktestReporter(result, metrics)
            reporter.print_summary()
            
        except Exception as e:
            print(f"Error running {strategy_name}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # Compare all strategies
    if len(results) > 1:
        print("\n" + "="*80)
        print("STRATEGY COMPARISON - SIDE BY SIDE")
        print("="*80)
        
        comparison = StrategyComparison(results, metrics_dict)
        comparison.print_comparison()
        
        # Generate comparison plots
        print("\nGenerating comparison visualizations...")
        try:
            comparison.plot_comparison(save_path='strategy_comparison.png')
            comparison.plot_metrics_radar(save_path='strategy_radar.png')
            print("Plots saved: strategy_comparison.png, strategy_radar.png")
        except Exception as e:
            print(f"Note: Could not generate plots (may need display): {e}")
        
        # Export to CSV (in log folder)
        try:
            comparison_file = os.path.join(log_dir, 'strategy_comparison.csv')
            comparison.export_to_csv(comparison_file)
        except Exception as e:
            print(f"Note: Could not export CSV: {e}")
        
    else:
        print("\nNeed at least 2 strategies to compare.")


if __name__ == "__main__":
    main()

