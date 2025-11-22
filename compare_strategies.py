"""
Example script for comparing multiple strategies.
Demonstrates how to run backtests on different strategies and compare their performance.
"""

from data_fetcher import DataFetcher
from strategies import MomentumStrategy, SelectionCriterion, PortfolioType, WeightingScheme
from backtester import WalkForwardBacktester
from reporting import BacktestReporter
from strategy_comparison import StrategyComparison


def compare_strategies():
    """
    Compare multiple momentum strategy variations.
    """
    
    # Stock universe
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'TSLA', 'META', 'NFLX', 
               'JPM', 'BAC', 'WFC', 'JNJ', 'PFE', 'UNH', 'XOM', 'CVX']
    
    # Date configuration
    from datetime import datetime
    data_start_date = '2023-01-01'
    data_end_date = datetime.now().strftime('%Y-%m-%d')
    test_start_date = None  # Test on most recent periods
    
    # Initial capital
    initial_capital = 100000.0  # $100,000 starting capital
    
    # Initialize data fetcher
    data_fetcher = DataFetcher()
    
    # Define strategies to compare
    strategies_config = {
        'Momentum_CumRet_Long': MomentumStrategy(
            formation_period=12,
            skip_period=1,
            selection_criterion=SelectionCriterion.CUMULATIVE_RETURN,
            portfolio_type=PortfolioType.LONG_ONLY,
            top_decile=0.2,
            weighting_scheme=WeightingScheme.UNIFORM
        ),
        'Momentum_RiskAdj_Long': MomentumStrategy(
            formation_period=12,
            skip_period=1,
            selection_criterion=SelectionCriterion.RISK_ADJUSTED_RETURN,
            portfolio_type=PortfolioType.LONG_ONLY,
            top_decile=0.2,
            weighting_scheme=WeightingScheme.UNIFORM
        ),
        'Momentum_CumRet_DollarNeutral': MomentumStrategy(
            formation_period=12,
            skip_period=1,
            selection_criterion=SelectionCriterion.CUMULATIVE_RETURN,
            portfolio_type=PortfolioType.DOLLAR_NEUTRAL,
            top_decile=0.2,
            bottom_decile=0.2,
            weighting_scheme=WeightingScheme.UNIFORM
        ),
        'Momentum_CumRet_InvVol': MomentumStrategy(
            formation_period=12,
            skip_period=1,
            selection_criterion=SelectionCriterion.CUMULATIVE_RETURN,
            portfolio_type=PortfolioType.LONG_ONLY,
            top_decile=0.2,
            weighting_scheme=WeightingScheme.INVERSE_VOLATILITY
        ),
    }
    
    print("="*80)
    print("STRATEGY COMPARISON - MULTIPLE MOMENTUM VARIATIONS")
    print("="*80)
    print(f"\nComparing {len(strategies_config)} strategies:")
    for name in strategies_config.keys():
        print(f"  - {name}")
    print(f"\nInitial Capital: ${initial_capital:,.2f}")
    print(f"Data Period: {data_start_date} to {data_end_date}")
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
        print("STRATEGY COMPARISON")
        print("="*80)
        
        comparison = StrategyComparison(results, metrics_dict)
        comparison.print_comparison()
        
        # Generate comparison plots
        print("\nGenerating comparison visualizations...")
        comparison.plot_comparison()
        comparison.plot_metrics_radar()
        
        # Export to CSV
        comparison.export_to_csv('strategy_comparison.csv')
        
    else:
        print("\nNeed at least 2 strategies to compare.")


if __name__ == "__main__":
    compare_strategies()

