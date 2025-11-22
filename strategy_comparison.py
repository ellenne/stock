"""
Strategy comparison module for comparing multiple strategies side-by-side.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Optional
from backtester import BacktestResult


class StrategyComparison:
    """Compare multiple strategy backtest results."""
    
    def __init__(self, results: Dict[str, BacktestResult], metrics: Dict[str, Dict[str, float]]):
        """
        Initialize strategy comparison.
        
        Parameters:
        -----------
        results : Dict[str, BacktestResult]
            Dictionary mapping strategy names to their results
        metrics : Dict[str, Dict[str, float]]
            Dictionary mapping strategy names to their metrics
        """
        self.results = results
        self.metrics = metrics
        self.strategy_names = list(results.keys())
    
    def create_comparison_table(self) -> pd.DataFrame:
        """
        Create a comprehensive comparison table of all strategies.
        
        Returns:
        --------
        pd.DataFrame
            Comparison table with all key metrics
        """
        comparison_data = []
        
        for name in self.strategy_names:
            m = self.metrics[name]
            comparison_data.append({
                'Strategy': name,
                'Initial Capital': m.get('initial_capital', 0),
                'Final Value': m.get('final_value', 0),
                'Total Return (%)': m.get('total_return_pct', 0) * 100,
                'Total P/L ($)': m.get('total_profit_loss', 0),
                'CAGR (%)': m.get('cagr', 0) * 100,
                'Annualized Return (%)': m.get('annualized_return', 0) * 100,
                'Annualized Volatility (%)': m.get('annualized_volatility', 0) * 100,
                'Sharpe Ratio': m.get('sharpe_ratio', 0),
                'Sortino Ratio': m.get('sortino_ratio', 0),
                'Calmar Ratio': m.get('calmar_ratio', 0),
                'Max Drawdown (%)': m.get('max_drawdown', 0) * 100,
                'Win Rate (%)': m.get('win_rate', 0) * 100,
                'Profit Factor': m.get('profit_factor', 0),
                'Expectancy (%)': m.get('expectancy', 0) * 100,
                'Num Periods': m.get('num_periods', 0),
            })
        
        df = pd.DataFrame(comparison_data)
        return df.set_index('Strategy')
    
    def print_comparison(self):
        """Print formatted comparison table."""
        df = self.create_comparison_table()
        
        print("\n" + "="*120)
        print("STRATEGY COMPARISON - SIDE BY SIDE")
        print("="*120)
        
        # Format the dataframe for display
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', None)
        pd.set_option('display.float_format', lambda x: f'{x:,.2f}' if abs(x) < 1000 else f'{x:,.0f}')
        
        print("\n" + df.to_string())
        print("\n" + "="*120)
        
        # Highlight best performers
        print("\nBEST PERFORMERS:")
        print("-" * 120)
        print(f"  Highest Total Return:     {df['Total Return (%)'].idxmax():30s} ({df['Total Return (%)'].max():.2f}%)")
        print(f"  Highest Final Value:      {df['Final Value'].idxmax():30s} (${df['Final Value'].max():,.2f})")
        print(f"  Best Sharpe Ratio:       {df['Sharpe Ratio'].idxmax():30s} ({df['Sharpe Ratio'].max():.4f})")
        print(f"  Best Sortino Ratio:       {df['Sortino Ratio'].idxmax():30s} ({df['Sortino Ratio'].max():.4f})")
        print(f"  Best Calmar Ratio:        {df['Calmar Ratio'].idxmax():30s} ({df['Calmar Ratio'].max():.4f})")
        print(f"  Highest Win Rate:        {df['Win Rate (%)'].idxmax():30s} ({df['Win Rate (%)'].max():.2f}%)")
        print(f"  Best Profit Factor:       {df['Profit Factor'].idxmax():30s} ({df['Profit Factor'].max():.4f})")
        print(f"  Lowest Max Drawdown:     {df['Max Drawdown (%)'].idxmax():30s} ({df['Max Drawdown (%)'].max():.2f}%)")
        print("="*120)
    
    def plot_comparison(self, save_path: Optional[str] = None):
        """
        Create comparison visualizations.
        
        Parameters:
        -----------
        save_path : Optional[str]
            Path to save the plot (if None, displays plot)
        """
        n_strategies = len(self.strategy_names)
        if n_strategies == 0:
            print("No strategies to compare")
            return
        
        fig = plt.figure(figsize=(16, 12))
        gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)
        
        # 1. Portfolio Values Over Time
        ax1 = fig.add_subplot(gs[0, :])
        for name in self.strategy_names:
            portfolio_values = self.results[name].get_portfolio_values()
            ax1.plot(portfolio_values.index, portfolio_values.values, marker='o', 
                    linewidth=2, markersize=4, label=name, alpha=0.8)
        ax1.axhline(y=self.results[self.strategy_names[0]].initial_capital, 
                   color='r', linestyle='--', alpha=0.5, label='Initial Capital')
        ax1.set_title('Portfolio Value Comparison Over Time', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Portfolio Value ($)', fontsize=12)
        ax1.legend(loc='best')
        ax1.grid(True, alpha=0.3)
        ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1000:.0f}K'))
        
        # 2. Total Returns (Bar Chart)
        ax2 = fig.add_subplot(gs[1, 0])
        returns = [self.metrics[name]['total_return_pct'] * 100 for name in self.strategy_names]
        colors = ['green' if r > 0 else 'red' for r in returns]
        ax2.barh(self.strategy_names, returns, color=colors, alpha=0.7)
        ax2.axvline(x=0, color='black', linestyle='-', linewidth=0.5)
        ax2.set_xlabel('Total Return (%)', fontsize=12)
        ax2.set_title('Total Return Comparison', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3, axis='x')
        
        # 3. Sharpe Ratio Comparison
        ax3 = fig.add_subplot(gs[1, 1])
        sharpe_ratios = [self.metrics[name]['sharpe_ratio'] for name in self.strategy_names]
        ax3.barh(self.strategy_names, sharpe_ratios, color='steelblue', alpha=0.7)
        ax3.set_xlabel('Sharpe Ratio', fontsize=12)
        ax3.set_title('Risk-Adjusted Return (Sharpe)', fontsize=12, fontweight='bold')
        ax3.grid(True, alpha=0.3, axis='x')
        
        # 4. Max Drawdown Comparison
        ax4 = fig.add_subplot(gs[2, 0])
        drawdowns = [abs(self.metrics[name]['max_drawdown']) * 100 for name in self.strategy_names]
        ax4.barh(self.strategy_names, drawdowns, color='coral', alpha=0.7)
        ax4.set_xlabel('Max Drawdown (%)', fontsize=12)
        ax4.set_title('Maximum Drawdown Comparison', fontsize=12, fontweight='bold')
        ax4.grid(True, alpha=0.3, axis='x')
        
        # 5. Win Rate Comparison
        ax5 = fig.add_subplot(gs[2, 1])
        win_rates = [self.metrics[name]['win_rate'] * 100 for name in self.strategy_names]
        ax5.barh(self.strategy_names, win_rates, color='lightgreen', alpha=0.7)
        ax5.set_xlabel('Win Rate (%)', fontsize=12)
        ax5.set_title('Win Rate Comparison', fontsize=12, fontweight='bold')
        ax5.set_xlim(0, 100)
        ax5.grid(True, alpha=0.3, axis='x')
        
        plt.suptitle('Strategy Performance Comparison', fontsize=16, fontweight='bold', y=0.995)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Comparison plot saved to {save_path}")
        else:
            plt.show()
    
    def plot_metrics_radar(self, save_path: Optional[str] = None):
        """
        Create a radar chart comparing key metrics.
        
        Parameters:
        -----------
        save_path : Optional[str]
            Path to save the plot (if None, displays plot)
        """
        # Normalize metrics to 0-1 scale for radar chart
        metrics_to_plot = ['Total Return (%)', 'Sharpe Ratio', 'Win Rate (%)', 
                          'Profit Factor', 'Calmar Ratio']
        
        # Get max values for normalization
        df = self.create_comparison_table()
        max_values = {}
        for metric in metrics_to_plot:
            if metric in df.columns:
                max_val = df[metric].max()
                min_val = df[metric].min()
                # Normalize to 0-1, handling negative values
                if min_val < 0:
                    max_values[metric] = (max_val - min_val) if (max_val - min_val) > 0 else 1.0
                else:
                    max_values[metric] = max_val if max_val > 0 else 1.0
        
        # Create radar chart
        angles = np.linspace(0, 2 * np.pi, len(metrics_to_plot), endpoint=False).tolist()
        angles += angles[:1]  # Complete the circle
        
        fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
        
        for name in self.strategy_names:
            values = []
            for metric in metrics_to_plot:
                if metric in df.columns:
                    val = df.loc[name, metric]
                    # Normalize
                    if max_values[metric] > 0:
                        if metric in ['Max Drawdown (%)']:
                            # For drawdown, invert (lower is better)
                            normalized = 1 - (val / max_values[metric]) if val >= 0 else 1
                        else:
                            normalized = val / max_values[metric] if val >= 0 else 0
                    else:
                        normalized = 0
                    values.append(normalized)
            
            values += values[:1]  # Complete the circle
            ax.plot(angles, values, 'o-', linewidth=2, label=name, alpha=0.7)
            ax.fill(angles, values, alpha=0.15)
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(metrics_to_plot)
        ax.set_ylim(0, 1)
        ax.set_title('Strategy Comparison - Radar Chart', size=14, fontweight='bold', pad=20)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
        ax.grid(True)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Radar chart saved to {save_path}")
        else:
            plt.show()
    
    def export_to_csv(self, filepath: str):
        """
        Export comparison table to CSV.
        
        Parameters:
        -----------
        filepath : str
            Path to save CSV file
        """
        df = self.create_comparison_table()
        df.to_csv(filepath)
        print(f"Comparison table exported to {filepath}")

