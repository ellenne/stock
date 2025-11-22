"""
Reporting and visualization module for backtest results.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Optional
from backtester import BacktestResult


class BacktestReporter:
    """Generate reports and visualizations for backtest results."""
    
    def __init__(self, result: BacktestResult, metrics: Dict[str, float]):
        """
        Initialize reporter.
        
        Parameters:
        -----------
        result : BacktestResult
            Backtest results
        metrics : Dict[str, float]
            Performance metrics
        """
        self.result = result
        self.metrics = metrics
    
    def print_summary(self):
        """Print comprehensive summary statistics."""
        print("\n" + "="*70)
        print("BACKTEST SUMMARY - COMPREHENSIVE PERFORMANCE METRICS")
        print("="*70)
        
        # Capital tracking
        initial = self.metrics.get('initial_capital', 0)
        final = self.metrics.get('final_value', 0)
        profit_loss = self.metrics.get('total_profit_loss', 0)
        
        print(f"\n{'CAPITAL TRACKING':^70}")
        print("-" * 70)
        print(f"  Initial Capital:        ${initial:>15,.2f}")
        print(f"  Final Value:            ${final:>15,.2f}")
        print(f"  Total Profit/Loss:      ${profit_loss:>15,.2f} ({self.metrics.get('total_return_pct', 0)*100:>6.2f}%)")
        
        # Return metrics
        print(f"\n{'RETURN METRICS':^70}")
        print("-" * 70)
        print(f"  Total Return:           {self.metrics.get('total_return_pct', 0)*100:>15.2f}%")
        print(f"  CAGR:                   {self.metrics.get('cagr', 0)*100:>15.2f}%")
        print(f"  Annualized Return:     {self.metrics.get('annualized_return', 0)*100:>15.2f}%")
        print(f"  Mean Monthly Return:    {self.metrics.get('mean_return', 0)*100:>15.2f}%")
        print(f"  Median Monthly Return:  {self.metrics.get('median_return', 0)*100:>15.2f}%")
        print(f"  Best Period:            {self.metrics.get('max_return', 0)*100:>15.2f}%")
        print(f"  Worst Period:           {self.metrics.get('min_return', 0)*100:>15.2f}%")
        
        # Risk metrics
        print(f"\n{'RISK METRICS':^70}")
        print("-" * 70)
        print(f"  Volatility (Monthly):  {self.metrics.get('volatility', 0)*100:>15.2f}%")
        print(f"  Annualized Volatility: {self.metrics.get('annualized_volatility', 0)*100:>15.2f}%")
        print(f"  Max Drawdown:           {self.metrics.get('max_drawdown', 0)*100:>15.2f}% (${abs(self.metrics.get('max_drawdown_dollar', 0)):>12,.2f})")
        print(f"  Downside Deviation:    {self.metrics.get('downside_deviation', 0)*100:>15.2f}%")
        
        # Risk-adjusted returns
        print(f"\n{'RISK-ADJUSTED RETURNS':^70}")
        print("-" * 70)
        print(f"  Sharpe Ratio:           {self.metrics.get('sharpe_ratio', 0):>15.4f}")
        print(f"  Sortino Ratio:         {self.metrics.get('sortino_ratio', 0):>15.4f}")
        print(f"  Calmar Ratio:          {self.metrics.get('calmar_ratio', 0):>15.4f}")
        
        # Win/Loss statistics
        print(f"\n{'WIN/LOSS STATISTICS':^70}")
        print("-" * 70)
        print(f"  Total Periods:         {self.metrics.get('num_periods', 0):>15}")
        print(f"  Winning Periods:       {self.metrics.get('winning_periods', 0):>15}")
        print(f"  Losing Periods:        {self.metrics.get('losing_periods', 0):>15}")
        print(f"  Win Rate:              {self.metrics.get('win_rate', 0)*100:>15.2f}%")
        print(f"  Average Win:           {self.metrics.get('avg_win', 0)*100:>15.2f}%")
        print(f"  Average Loss:          {self.metrics.get('avg_loss', 0)*100:>15.2f}%")
        print(f"  Profit Factor:         {self.metrics.get('profit_factor', 0):>15.4f}")
        print(f"  Expectancy:            {self.metrics.get('expectancy', 0)*100:>15.4f}%")
        
        print("\n" + "="*70)
    
    def plot_returns(self, save_path: Optional[str] = None):
        """
        Plot cumulative returns and portfolio value over time.
        
        Parameters:
        -----------
        save_path : Optional[str]
            Path to save the plot (if None, displays plot)
        """
        cumulative = self.result.get_cumulative_returns()
        portfolio_values = self.result.get_portfolio_values()
        
        if cumulative.empty:
            print("No data to plot")
            return
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
        
        # Plot 1: Cumulative Returns
        ax1.plot(cumulative.index, cumulative.values, marker='o', linewidth=2, markersize=6, color='blue', label='Cumulative Return')
        ax1.axhline(y=1.0, color='r', linestyle='--', alpha=0.5, label='Break-even')
        ax1.set_ylabel('Cumulative Return (Multiple)', fontsize=12)
        ax1.set_title('Cumulative Returns Over Time', fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        
        # Plot 2: Portfolio Value
        ax2.plot(portfolio_values.index, portfolio_values.values, marker='o', linewidth=2, markersize=6, color='green', label='Portfolio Value')
        ax2.axhline(y=self.result.initial_capital, color='r', linestyle='--', alpha=0.5, label=f'Initial Capital (${self.result.initial_capital:,.0f})')
        ax2.set_xlabel('Date', fontsize=12)
        ax2.set_ylabel('Portfolio Value ($)', fontsize=12)
        ax2.set_title('Portfolio Value Over Time', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Plot saved to {save_path}")
        else:
            plt.show()
    
    def plot_period_returns(self, save_path: Optional[str] = None):
        """
        Plot returns for each test period.
        
        Parameters:
        -----------
        save_path : Optional[str]
            Path to save the plot (if None, displays plot)
        """
        if not self.result.returns:
            print("No data to plot")
            return
        
        returns_series = pd.Series(self.result.returns)
        periods = [p['start'] for p in self.result.periods]
        returns_series.index = periods
        
        plt.figure(figsize=(12, 6))
        colors = ['green' if r > 0 else 'red' for r in returns_series]
        plt.bar(range(len(returns_series)), returns_series.values * 100, color=colors, alpha=0.7)
        plt.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        plt.xlabel('Test Period', fontsize=12)
        plt.ylabel('Return (%)', fontsize=12)
        plt.title('Returns by Test Period', fontsize=14, fontweight='bold')
        plt.xticks(range(len(periods)), [p.strftime('%Y-%m') for p in periods], rotation=45)
        plt.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Plot saved to {save_path}")
        else:
            plt.show()
    
    def print_portfolio_composition(self, period_idx: int = 0):
        """
        Print portfolio composition for a specific period.
        
        Parameters:
        -----------
        period_idx : int
            Index of the period (default: 0, first period)
        """
        if period_idx >= len(self.result.periods):
            print(f"Invalid period index. Available: 0-{len(self.result.periods)-1}")
            return
        
        period_start = self.result.periods[period_idx]['start']
        weights = self.result.portfolio_weights.get(period_start)
        
        if weights is None or weights.empty:
            print(f"No portfolio data for period {period_idx}")
            return
        
        print(f"\nPortfolio Composition (Period {period_idx+1}, {period_start.date()}):")
        print("-" * 60)
        
        # Sort by absolute weight
        sorted_weights = weights.abs().sort_values(ascending=False)
        
        long_positions = weights[weights > 0]
        short_positions = weights[weights < 0]
        
        print(f"\nLong Positions ({len(long_positions)}):")
        for ticker in sorted_weights.index:
            if weights[ticker] > 0:
                print(f"  {ticker:10s} {weights[ticker]:8.4f} ({weights[ticker]*100:6.2f}%)")
        
        if len(short_positions) > 0:
            print(f"\nShort Positions ({len(short_positions)}):")
            for ticker in sorted_weights.index:
                if weights[ticker] < 0:
                    print(f"  {ticker:10s} {weights[ticker]:8.4f} ({weights[ticker]*100:6.2f}%)")
        
        print(f"\nTotal long weight:  {long_positions.sum():.4f}")
        print(f"Total short weight: {abs(short_positions.sum()):.4f}")
        print(f"Net exposure:      {weights.sum():.4f}")
    
    def print_trade_log(self, period_num: Optional[int] = None):
        """
        Print trade log details.
        
        Parameters:
        -----------
        period_num : Optional[int]
            Specific period to show (if None, shows summary)
        """
        trade_log = self.result.get_trade_log()
        if trade_log is None:
            print("No trade log available")
            return
        
        if period_num is not None:
            trade_log.print_period_details(period_num)
        else:
            trade_log.print_summary()
    
    def export_trade_log(self, filepath: str = 'trade_log.csv'):
        """Export trade log to CSV."""
        trade_log = self.result.get_trade_log()
        if trade_log is None:
            print("No trade log available")
            return
        
        try:
            trade_log.export_to_csv(filepath)
        except PermissionError:
            print(f"Warning: Could not write to {filepath} (file may be open in another program)")
            print("  Try closing the file and running again, or use a different filename")
        except Exception as e:
            print(f"Error exporting trade log: {e}")

