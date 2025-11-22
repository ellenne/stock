"""
Walk-forward backtesting engine.
Implements proper train/test split to avoid look-ahead bias.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from strategies import BaseStrategy
from data_fetcher import DataFetcher
from trade_logger import TradeLog


class BacktestResult:
    """Container for backtest results."""
    
    def __init__(self, initial_capital: float = 100000.0):
        """
        Initialize backtest result.
        
        Parameters:
        -----------
        initial_capital : float
            Starting investment amount (default: $100,000)
        """
        self.initial_capital = initial_capital
        self.periods = []
        self.returns = []
        self.portfolio_weights = {}
        self.metrics = {}
    
    def add_period(
        self,
        period_start: pd.Timestamp,
        period_end: pd.Timestamp,
        period_return: float,
        weights: pd.Series
    ):
        """Add a test period result."""
        self.periods.append({
            'start': period_start,
            'end': period_end
        })
        self.returns.append(period_return)
        self.portfolio_weights[period_start] = weights.copy()
    
    def get_cumulative_returns(self) -> pd.Series:
        """Get cumulative returns over all periods."""
        if not self.returns:
            return pd.Series(dtype=float)
        cumulative = (1 + pd.Series(self.returns)).cumprod()
        cumulative.index = [p['start'] for p in self.periods]
        return cumulative
    
    def get_portfolio_values(self) -> pd.Series:
        """Get portfolio values over time (in dollars)."""
        if not self.returns:
            return pd.Series(dtype=float)
        cumulative_returns = self.get_cumulative_returns()
        portfolio_values = self.initial_capital * cumulative_returns
        return portfolio_values
    
    def get_period_values(self) -> pd.Series:
        """Get portfolio value at the end of each period."""
        if not self.returns:
            return pd.Series(dtype=float)
        cumulative_returns = self.get_cumulative_returns()
        period_values = self.initial_capital * cumulative_returns
        return period_values
    
    def get_trade_log(self):
        """Get the trade log for this backtest."""
        return getattr(self, 'trade_log', None)


class WalkForwardBacktester:
    """
    Walk-forward backtesting engine.
    
    Implements proper walk-forward validation:
    1. Use training data (before test period) to generate signals
    2. Test signals on test period (without using test period data for training)
    3. Move forward in time and repeat
    """
    
    def __init__(
        self,
        strategy: BaseStrategy,
        data_fetcher: DataFetcher,
        train_window_months: int = 12,
        test_window_months: int = 1,
        rebalance_frequency: str = 'M'
    ):
        """
        Initialize backtester.
        
        Parameters:
        -----------
        strategy : BaseStrategy
            Strategy to backtest
        data_fetcher : DataFetcher
            Data fetcher instance
        train_window_months : int
            Number of months to use for training (formation period)
        test_window_months : int
            Number of months to test on (holding period)
        rebalance_frequency : str
            Frequency of rebalancing ('M' for monthly, 'Q' for quarterly, etc.)
        """
        self.strategy = strategy
        self.data_fetcher = data_fetcher
        self.train_window_months = train_window_months
        self.test_window_months = test_window_months
        self.rebalance_frequency = rebalance_frequency
    
    def _get_periods(
        self,
        start_date: pd.Timestamp,
        end_date: pd.Timestamp
    ) -> List[Tuple[pd.Timestamp, pd.Timestamp, pd.Timestamp, pd.Timestamp]]:
        """
        Generate train/test period pairs.
        For monthly data, ensures periods align with month boundaries.
        
        Returns:
        --------
        List[Tuple]
            Each tuple: (train_start, train_end, test_start, test_end)
        """
        periods = []
        
        # Start from beginning of a month
        current_test_start = start_date.replace(day=1)
        
        while current_test_start < end_date:
            # Test period - align to month boundaries
            test_start = current_test_start.replace(day=1)
            test_end = test_start + pd.DateOffset(months=self.test_window_months)
            # test_end is start of next month, so subtract 1 day to get month-end
            test_end = test_end - pd.Timedelta(days=1)
            
            # Don't create periods that extend beyond available data
            if test_end > end_date:
                break
            
            # Training period (before test period)
            train_end = test_start  # Training ends when test starts
            train_start = train_end - pd.DateOffset(months=self.train_window_months)
            
            # Ensure we have enough data
            if train_start < start_date:
                # Not enough historical data, skip this period
                current_test_start = test_end
                continue
            
            periods.append((train_start, train_end, test_start, test_end))
            
            # Move to next period (start of next month)
            current_test_start = test_end + pd.Timedelta(days=1)
        
        return periods
    
    def backtest(
        self,
        tickers: List[str],
        start_date: str,
        end_date: str,
        test_start_date: Optional[str] = None,
        initial_capital: float = 100000.0
    ) -> BacktestResult:
        """
        Run walk-forward backtest.
        
        Parameters:
        -----------
        tickers : List[str]
            List of stock tickers
        start_date : str
            Start date for data download (YYYY-MM-DD)
        end_date : str
            End date for data download (YYYY-MM-DD)
        test_start_date : Optional[str]
            Start date for testing (default: uses test_window_months from end_date)
            If provided, tests from this date to end_date
        
        Returns:
        --------
        BacktestResult
            Backtest results
        """
        # Fetch all data
        print(f"Fetching data from {start_date} to {end_date}...")
        all_data = self.data_fetcher.fetch_stock_data(tickers, start_date, end_date)
        
        # Convert to monthly returns
        print("Converting to monthly returns...")
        monthly_returns = self.data_fetcher.get_monthly_returns(all_data)
        
        # Get available monthly return dates
        date_index = monthly_returns.index.get_level_values('Date')
        if isinstance(date_index, pd.DatetimeIndex) and date_index.tz is not None:
            date_index = date_index.tz_convert('UTC').tz_localize(None)
        
        available_dates = sorted(date_index.unique())
        if len(available_dates) == 0:
            raise ValueError("No monthly return data available!")
        
        print(f"Available monthly return dates: {len(available_dates)} months")
        print(f"  First: {available_dates[0].date()}, Last: {available_dates[-1].date()}")
        
        # Use the last available date as the data end
        last_available_date = available_dates[-1]
        end_ts = pd.Timestamp(last_available_date)
        start_ts = pd.Timestamp(start_date)
        
        print(f"Using data through: {end_ts.date()}")
        
        if test_start_date:
            test_start_ts = pd.Timestamp(test_start_date)
            test_start_ts = test_start_ts.replace(day=1)
        else:
            # Default: test on the most recent complete months
            test_start_ts = end_ts.replace(day=1) - pd.DateOffset(months=self.test_window_months)
        
        print(f"Test start date: {test_start_ts.date()}")
        
        # Generate periods based on available monthly return dates
        # Only create test periods for months we have return data for
        periods = []
        current_month_start = test_start_ts.replace(day=1)
        
        # Find the first available return date >= test_start_ts
        first_test_month = None
        for date in available_dates:
            if date >= test_start_ts:
                first_test_month = date
                break
        
        if first_test_month is None:
            raise ValueError(f"No monthly return data available after {test_start_ts.date()}")
        
        # Generate periods month by month
        current_test_month = first_test_month
        max_periods = 50  # Safety limit to prevent infinite loops
        
        while current_test_month <= end_ts and len(periods) < max_periods:
            # Test period: this month
            test_start = current_test_month.replace(day=1)
            test_end = current_test_month  # Month-end date
            
            # Training period: before test period
            train_end = test_start
            train_start = train_end - pd.DateOffset(months=self.train_window_months)
            
            # Check if we have enough training data
            if train_start < start_ts:
                # Skip this period, find next available month
                try:
                    current_idx = available_dates.index(current_test_month)
                    if current_idx + 1 < len(available_dates):
                        current_test_month = available_dates[current_idx + 1]
                    else:
                        break
                except ValueError:
                    # Date not found, find next one
                    found = False
                    for date in available_dates:
                        if date > current_test_month:
                            current_test_month = date
                            found = True
                            break
                    if not found:
                        break
                continue
            
            periods.append((train_start, train_end, test_start, test_end))
            print(f"  Added period: Test {test_start.date()} to {test_end.date()}")
            
            # Move to next available month
            try:
                current_idx = available_dates.index(current_test_month)
                if current_idx + 1 < len(available_dates):
                    current_test_month = available_dates[current_idx + 1]
                else:
                    break
            except ValueError:
                # Date not found, find next one
                found = False
                for date in available_dates:
                    if date > current_test_month:
                        current_test_month = date
                        found = True
                        break
                if not found:
                    break
        
        if not periods:
            raise ValueError("No valid test periods found. Check dates and window sizes.")
        
        print(f"Running backtest on {len(periods)} period(s)...")
        print(f"Initial capital: ${initial_capital:,.2f}")
        
        result = BacktestResult(initial_capital=initial_capital)
        trade_log = TradeLog()  # Initialize trade logger
        
        for i, (train_start, train_end, test_start, test_end) in enumerate(periods):
            print(f"\nPeriod {i+1}/{len(periods)}:")
            print(f"  Training: {train_start.date()} to {train_end.date()}")
            print(f"  Testing:  {test_start.date()} to {test_end.date()}")
            
            # Generate signals using ONLY training data
            # CRITICAL: Do not use test period data for signal generation
            # Check if strategy needs earnings data
            if hasattr(self.strategy, '__class__') and 'Earnings' in self.strategy.__class__.__name__:
                # Earnings momentum strategy - need earnings data
                if not hasattr(self, '_earnings_data'):
                    # Fetch earnings data once
                    print("  Fetching earnings data...")
                    self._earnings_data = self.data_fetcher.fetch_earnings_data(tickers)
                    print(f"  Fetched earnings for {len(self._earnings_data.index.get_level_values('Ticker').unique())} tickers")
                # Pass test_start to ensure we don't use future earnings
                signals = self.strategy.generate_signals(
                    monthly_returns,
                    train_start,
                    train_end,
                    earnings_data=self._earnings_data,
                    test_start=test_start  # Pass test start to avoid look-ahead
                )
            else:
                # Price momentum strategy - use returns data
                signals = self.strategy.generate_signals(
                    monthly_returns,
                    train_start,
                    train_end
                )
            
            if signals.empty or len(signals) == 0:
                print(f"  Warning: No signals generated for this period (using 0% return)")
                # Still record the period with 0% return to ensure all strategies have same number of periods
                period_return = 0.0
                empty_weights = pd.Series(dtype=float)
                result.add_period(test_start, test_end, period_return, empty_weights)
                trade_log.log_period(
                    period_num=i+1,
                    train_start=train_start,
                    train_end=train_end,
                    test_start=test_start,
                    test_end=test_end,
                    signals=empty_weights,
                    portfolio_return=period_return,
                    available_data_dates=available_dates
                )
                continue
            
            # Calculate portfolio return for test period
            # Get returns for test period
            # Handle timezone-aware dates
            date_index = monthly_returns.index.get_level_values('Date')
            
            # Convert timezone-aware dates to timezone-naive if needed
            if isinstance(date_index, pd.DatetimeIndex):
                if date_index.tz is not None:
                    date_index = date_index.tz_convert('UTC').tz_localize(None)
            
            # Ensure test dates are timezone-naive
            test_start_ts = pd.Timestamp(test_start)
            test_end_ts = pd.Timestamp(test_end)
            if test_start_ts.tz is not None:
                test_start_ts = test_start_ts.tz_convert('UTC').tz_localize(None)
            if test_end_ts.tz is not None:
                test_end_ts = test_end_ts.tz_convert('UTC').tz_localize(None)
            
            # Monthly returns are indexed by month-end dates (e.g., 2024-10-31)
            # For a test period like Oct 1-31, we want the Oct 31 return
            # The test_end_ts should already be the month-end (e.g., 2024-10-31)
            # So we can match directly
            test_mask = (date_index == test_end_ts)
            test_returns = monthly_returns[test_mask]
            
            # Debug: Print available dates if no match
            if test_returns.empty:
                available_dates_sorted = sorted(date_index.unique())
                print(f"  Debug: Test period {test_start_ts.date()} to {test_end_ts.date()}")
                print(f"  Debug: Looking for month-end: {test_end_ts.date()}")
                print(f"  Debug: Available monthly return dates: {[d.date() for d in available_dates_sorted[-10:]]}")
            
            if test_returns.empty:
                print(f"  Warning: No test data available")
                continue
            
            # Calculate portfolio return
            # Monthly returns are indexed by month-end dates
            period_returns = []
            test_dates = test_returns.index.get_level_values('Date').unique()
            
            if len(test_dates) == 0:
                print(f"  Warning: No monthly return data available for test period")
                continue
            
            for date in test_dates:
                date_returns = test_returns.xs(date, level='Date')
                
                # Calculate weighted return for this month
                portfolio_return = 0.0
                for ticker in signals.index:
                    if ticker in date_returns.index:
                        ticker_return = date_returns.loc[ticker, 'Return']
                        if not pd.isna(ticker_return):
                            portfolio_return += signals[ticker] * ticker_return
                
                period_returns.append(portfolio_return)
            
            # Compound returns over test period
            if len(period_returns) > 0:
                # For multi-month holding, compound returns
                total_return = (1 + pd.Series(period_returns)).prod() - 1
            else:
                print(f"  Warning: No valid returns calculated")
                continue
            
            print(f"  Portfolio return: {total_return:.4f} ({total_return*100:.2f}%)")
            
            result.add_period(test_start, test_end, total_return, signals)
            
            # Log the trade with full details
            trade_log.log_period(
                period_num=i+1,
                train_start=train_start,
                train_end=train_end,
                test_start=test_start,
                test_end=test_end,
                signals=signals,
                portfolio_return=total_return,
                available_data_dates=available_dates
            )
        
        # Store trade log in result for later access
        result.trade_log = trade_log
        
        return result
    
    def calculate_metrics(self, result: BacktestResult, risk_free_rate: float = 0.0) -> Dict[str, float]:
        """
        Calculate comprehensive performance metrics.
        
        Parameters:
        -----------
        result : BacktestResult
            Backtest results
        risk_free_rate : float
            Risk-free rate (annual, default: 0.0)
        
        Returns:
        --------
        Dict[str, float]
            Performance metrics including dollar amounts
        """
        if not result.returns:
            return {}
        
        returns_series = pd.Series(result.returns)
        portfolio_values = result.get_portfolio_values()
        cumulative_returns = result.get_cumulative_returns()
        
        # Basic return metrics
        total_return_pct = (1 + returns_series).prod() - 1
        total_return_dollar = result.initial_capital * total_return_pct
        final_value = result.initial_capital * (1 + total_return_pct)
        
        metrics = {
            # Capital tracking
            'initial_capital': result.initial_capital,
            'final_value': final_value,
            'total_profit_loss': total_return_dollar,
            'total_return_pct': total_return_pct,
            
            # Return statistics
            'mean_return': returns_series.mean(),
            'std_return': returns_series.std(),
            'median_return': returns_series.median(),
            'max_return': returns_series.max(),
            'min_return': returns_series.min(),
            
            # Count metrics
            'num_periods': len(returns_series),
            'winning_periods': (returns_series > 0).sum(),
            'losing_periods': (returns_series < 0).sum(),
            'win_rate': (returns_series > 0).mean(),
            
            # Risk metrics
            'volatility': returns_series.std(),
            'downside_deviation': returns_series[returns_series < 0].std() if (returns_series < 0).any() else 0.0,
        }
        
        # Drawdown analysis
        if len(cumulative_returns) > 0:
            running_max = cumulative_returns.expanding().max()
            drawdown = (cumulative_returns - running_max) / running_max
            metrics['max_drawdown'] = drawdown.min()
            metrics['max_drawdown_dollar'] = result.initial_capital * abs(metrics['max_drawdown'])
            
            # Calculate drawdown duration (simplified)
            drawdown_periods = (drawdown < -0.05).sum()  # Periods with >5% drawdown
            metrics['drawdown_periods'] = drawdown_periods
        
        # Annualized metrics (assuming monthly returns)
        if len(returns_series) > 0:
            periods_per_year = 12  # Monthly data
            n_periods = len(returns_series)
            years = n_periods / periods_per_year
            
            metrics['annualized_return'] = (1 + metrics['mean_return']) ** periods_per_year - 1
            metrics['annualized_volatility'] = metrics['std_return'] * np.sqrt(periods_per_year)
            
            # Sharpe ratio (annualized)
            if metrics['annualized_volatility'] > 0:
                excess_return = metrics['annualized_return'] - risk_free_rate
                metrics['sharpe_ratio'] = excess_return / metrics['annualized_volatility']
            else:
                metrics['sharpe_ratio'] = 0.0
            
            # Sortino ratio (uses downside deviation)
            if metrics['downside_deviation'] > 0:
                downside_annualized = metrics['downside_deviation'] * np.sqrt(periods_per_year)
                excess_return = metrics['annualized_return'] - risk_free_rate
                metrics['sortino_ratio'] = excess_return / downside_annualized if downside_annualized > 0 else 0.0
            else:
                metrics['sortino_ratio'] = 0.0
            
            # Calmar ratio (return / max drawdown)
            if abs(metrics['max_drawdown']) > 0:
                metrics['calmar_ratio'] = metrics['annualized_return'] / abs(metrics['max_drawdown'])
            else:
                metrics['calmar_ratio'] = 0.0
            
            # Compound Annual Growth Rate (CAGR)
            if years > 0:
                metrics['cagr'] = (final_value / result.initial_capital) ** (1 / years) - 1
            else:
                metrics['cagr'] = 0.0
        
        # Profit factor (gross profit / gross loss)
        gross_profit = returns_series[returns_series > 0].sum()
        gross_loss = abs(returns_series[returns_series < 0].sum())
        if gross_loss > 0:
            metrics['profit_factor'] = gross_profit / gross_loss
        else:
            metrics['profit_factor'] = np.inf if gross_profit > 0 else 0.0
        
        # Average win/loss
        winning_returns = returns_series[returns_series > 0]
        losing_returns = returns_series[returns_series < 0]
        metrics['avg_win'] = winning_returns.mean() if len(winning_returns) > 0 else 0.0
        metrics['avg_loss'] = losing_returns.mean() if len(losing_returns) > 0 else 0.0
        
        # Expectancy
        metrics['expectancy'] = (metrics['win_rate'] * metrics['avg_win']) - ((1 - metrics['win_rate']) * abs(metrics['avg_loss']))
        
        return metrics

