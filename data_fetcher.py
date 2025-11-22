"""
Data fetching module for historical stock data.
Downloads and manages stock price data for backtesting.
"""

import yfinance as yf
import pandas as pd
from typing import List, Optional
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')


class DataFetcher:
    """Fetches and manages historical stock data."""
    
    def __init__(self):
        self.data_cache = {}
    
    def fetch_stock_data(
        self,
        tickers: List[str],
        start_date: str,
        end_date: str,
        use_cache: bool = True
    ) -> pd.DataFrame:
        """
        Fetch historical stock data for multiple tickers.
        
        Parameters:
        -----------
        tickers : List[str]
            List of stock ticker symbols
        start_date : str
            Start date in 'YYYY-MM-DD' format
        end_date : str
            End date in 'YYYY-MM-DD' format
        use_cache : bool
            Whether to use cached data if available
        
        Returns:
        --------
        pd.DataFrame
            Multi-index DataFrame with columns: Open, High, Low, Close, Volume, Adj Close
            Index: (Date, Ticker)
        """
        # Check cache
        cache_key = (tuple(sorted(tickers)), start_date, end_date)
        if use_cache and cache_key in self.data_cache:
            return self.data_cache[cache_key].copy()
        
        all_data = []
        
        for ticker in tickers:
            try:
                stock = yf.Ticker(ticker)
                df = stock.history(start=start_date, end=end_date, auto_adjust=True)
                
                if df.empty:
                    print(f"Warning: No data found for {ticker}")
                    continue
                
                # Ensure we have Adj Close (for splits and dividends)
                if 'Close' in df.columns and 'Adj Close' not in df.columns:
                    df['Adj Close'] = df['Close']
                
                df['Ticker'] = ticker
                df.reset_index(inplace=True)
                df.set_index(['Date', 'Ticker'], inplace=True)
                all_data.append(df)
                
            except Exception as e:
                print(f"Error fetching data for {ticker}: {e}")
                continue
        
        if not all_data:
            raise ValueError("No data fetched for any ticker")
        
        # Combine all data
        combined_data = pd.concat(all_data, axis=0)
        combined_data.sort_index(inplace=True)
        
        # Cache the data
        if use_cache:
            self.data_cache[cache_key] = combined_data.copy()
        
        return combined_data
    
    def get_monthly_returns(
        self,
        data: pd.DataFrame,
        price_column: str = 'Adj Close'
    ) -> pd.DataFrame:
        """
        Convert daily price data to monthly returns.
        
        Parameters:
        -----------
        data : pd.DataFrame
            Daily price data with MultiIndex (Date, Ticker)
        price_column : str
            Column name for prices (default: 'Adj Close')
        
        Returns:
        --------
        pd.DataFrame
            Monthly returns with MultiIndex (Date, Ticker)
        """
        # Resample to monthly, taking last price of each month
        monthly_prices = data[price_column].unstack(level='Ticker').resample('M').last()
        
        # Remove timezone information from index to avoid comparison issues
        if monthly_prices.index.tz is not None:
            monthly_prices.index = monthly_prices.index.tz_localize(None)
        
        # Calculate monthly returns: R(t) = P(t) / P(t-1) - 1
        # pct_change() calculates (current - previous) / previous = current/previous - 1
        # This gives forward-looking returns where return at time t is from t-1 to t
        monthly_returns = monthly_prices.pct_change()
        
        # Stack back to MultiIndex
        monthly_returns = monthly_returns.stack().to_frame('Return')
        monthly_returns.index.names = ['Date', 'Ticker']
        
        # Remove NaN values (first month has no previous month)
        monthly_returns = monthly_returns.dropna()
        
        return monthly_returns
    
    def fetch_earnings_data(
        self,
        tickers: List[str],
        use_cache: bool = True
    ) -> pd.DataFrame:
        """
        Fetch quarterly earnings per share (EPS) data for multiple tickers.
        
        Parameters:
        -----------
        tickers : List[str]
            List of stock ticker symbols
        use_cache : bool
            Whether to use cached data if available
        
        Returns:
        --------
        pd.DataFrame
            Multi-index DataFrame with columns: EPS
            Index: (Date, Ticker)
        """
        # Check cache
        cache_key = ('earnings', tuple(sorted(tickers)))
        if use_cache and cache_key in self.data_cache:
            return self.data_cache[cache_key].copy()
        
        all_earnings = []
        
        for ticker in tickers:
            try:
                stock = yf.Ticker(ticker)
                
                # Try to get quarterly income statement (primary source)
                income_stmt = stock.quarterly_income_stmt
                eps_series = None
                
                if income_stmt is not None and not income_stmt.empty:
                    # Extract Diluted EPS from income statement
                    # Income statement has dates as columns and metrics as rows
                    if 'Diluted EPS' in income_stmt.index:
                        eps_row = 'Diluted EPS'
                    elif 'Basic EPS' in income_stmt.index:
                        eps_row = 'Basic EPS'
                    else:
                        eps_row = None
                    
                    if eps_row:
                        # Get EPS data (dates are columns)
                        eps_data = income_stmt.loc[eps_row].copy()
                        # Convert to Series with Date index
                        eps_series = pd.Series(eps_data.values, index=eps_data.index, name='EPS')
                        eps_series = eps_series.dropna()  # Remove NaN values
                
                # Try to combine with earnings_history to get more quarters
                # earnings_history might have different dates than quarterly_income_stmt
                # But we need to ensure dates are quarter-end dates (Mar 31, Jun 30, Sep 30, Dec 31)
                try:
                    earnings_hist = stock.earnings_history
                    if earnings_hist is not None and not earnings_hist.empty and 'epsActual' in earnings_hist.columns:
                        hist_eps = earnings_hist['epsActual'].dropna()
                        if eps_series is not None and len(hist_eps) > 0:
                            # Filter to only quarter-end dates (last day of quarter)
                            hist_series = pd.Series(hist_eps.values, index=hist_eps.index, name='EPS')
                            # Only keep dates that are quarter-ends (Mar 31, Jun 30, Sep 30, Dec 31)
                            quarter_end_mask = (
                                (hist_series.index.month == 3) & (hist_series.index.day >= 28) |  # Q1: Mar 31
                                (hist_series.index.month == 6) & (hist_series.index.day >= 28) |  # Q2: Jun 30
                                (hist_series.index.month == 9) & (hist_series.index.day >= 28) |  # Q3: Sep 30
                                (hist_series.index.month == 12) & (hist_series.index.day >= 28)   # Q4: Dec 31
                            )
                            hist_series_filtered = hist_series[quarter_end_mask]
                            
                            if len(hist_series_filtered) > 0:
                                # Merge both series, keeping all unique dates
                                combined = pd.concat([eps_series, hist_series_filtered]).drop_duplicates()
                                # Sort by date and keep most recent values if duplicates
                                combined = combined.sort_index()
                                combined = combined[~combined.index.duplicated(keep='last')]
                                if len(combined) > len(eps_series):
                                    eps_series = combined
                                    print(f"  Combined sources for {ticker}: {len(eps_series)} quarters")
                        elif eps_series is None and len(hist_eps) > 0:
                            # Use earnings_history if income_stmt failed, but filter to quarter-ends
                            hist_series = pd.Series(hist_eps.values, index=hist_eps.index, name='EPS')
                            quarter_end_mask = (
                                (hist_series.index.month == 3) & (hist_series.index.day >= 28) |
                                (hist_series.index.month == 6) & (hist_series.index.day >= 28) |
                                (hist_series.index.month == 9) & (hist_series.index.day >= 28) |
                                (hist_series.index.month == 12) & (hist_series.index.day >= 28)
                            )
                            eps_series = hist_series[quarter_end_mask]
                            if len(eps_series) > 0:
                                print(f"  Using earnings_history for {ticker} ({len(eps_series)} quarters)")
                except Exception as e:
                    # earnings_history might not be available, continue with income_stmt
                    pass
                
                if eps_series is None or len(eps_series) == 0:
                    print(f"Warning: No valid EPS data for {ticker}")
                    continue
                
                # Create DataFrame with Date and Ticker index
                eps_df = eps_series.reset_index()
                eps_df.columns = ['Date', 'EPS']
                eps_df['Ticker'] = ticker
                eps_df.set_index(['Date', 'Ticker'], inplace=True)
                all_earnings.append(eps_df)
                
                if len(eps_series) < 8:
                    print(f"  Note: {ticker} has only {len(eps_series)} quarters (ideally need 8+)")
                
            except Exception as e:
                print(f"Error fetching earnings for {ticker}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        if not all_earnings:
            raise ValueError("No earnings data fetched for any ticker")
        
        # Combine all data
        combined_earnings = pd.concat(all_earnings, axis=0)
        combined_earnings.sort_index(inplace=True)
        
        # Cache the data
        if use_cache:
            self.data_cache[cache_key] = combined_earnings.copy()
        
        return combined_earnings
    
    def clear_cache(self):
        """Clear the data cache."""
        self.data_cache.clear()

