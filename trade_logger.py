"""
Trade logging and verification module.
Tracks all trading decisions and verifies no look-ahead bias.
"""

import pandas as pd
from typing import Dict, List, Optional
from datetime import datetime


class TradeLog:
    """Logs all trading decisions and verifies data integrity."""
    
    def __init__(self):
        self.trades = []
        self.verification_checks = []
    
    def log_period(
        self,
        period_num: int,
        train_start: pd.Timestamp,
        train_end: pd.Timestamp,
        test_start: pd.Timestamp,
        test_end: pd.Timestamp,
        signals: pd.Series,
        portfolio_return: float,
        available_data_dates: List[pd.Timestamp]
    ):
        """
        Log a trading period with full details.
        
        Parameters:
        -----------
        period_num : int
            Period number
        train_start : pd.Timestamp
            Training period start
        train_end : pd.Timestamp
            Training period end (exclusive)
        test_start : pd.Timestamp
            Test period start
        test_end : pd.Timestamp
            Test period end
        signals : pd.Series
            Portfolio weights/signals
        portfolio_return : float
            Return for this period
        available_data_dates : List[pd.Timestamp]
            All available monthly return dates
        """
        # Verify no look-ahead bias
        verification = self._verify_no_lookahead(
            train_start, train_end, test_start, test_end, available_data_dates
        )
        
        trade = {
            'period': period_num,
            'train_start': train_start,
            'train_end': train_end,
            'test_start': test_start,
            'test_end': test_end,
            'signals': signals.copy(),
            'portfolio_return': portfolio_return,
            'num_positions': len(signals),
            'verification': verification
        }
        
        self.trades.append(trade)
        self.verification_checks.append(verification)
    
    def _verify_no_lookahead(
        self,
        train_start: pd.Timestamp,
        train_end: pd.Timestamp,
        test_start: pd.Timestamp,
        test_end: pd.Timestamp,
        available_dates: List[pd.Timestamp]
    ) -> Dict:
        """Verify that training data doesn't include test period data."""
        # Get training dates
        train_dates = [d for d in available_dates if train_start <= d < train_end]
        test_dates = [d for d in available_dates if test_start <= d <= test_end]
        
        # Check for overlap
        overlap = set(train_dates) & set(test_dates)
        
        verification = {
            'train_dates': train_dates,
            'test_dates': test_dates,
            'has_overlap': len(overlap) > 0,
            'overlap_dates': list(overlap),
            'train_end_before_test_start': train_end <= test_start,
            'is_valid': len(overlap) == 0 and train_end <= test_start
        }
        
        return verification
    
    def print_period_details(self, period_num: int):
        """Print detailed information for a specific period."""
        if period_num < 1 or period_num > len(self.trades):
            print(f"Invalid period number. Available: 1-{len(self.trades)}")
            return
        
        trade = self.trades[period_num - 1]
        v = trade['verification']
        
        print("\n" + "="*80)
        print(f"PERIOD {period_num} - DETAILED BREAKDOWN")
        print("="*80)
        
        print(f"\nTIMELINE:")
        print(f"  Training Period:  {trade['train_start'].date()} to {trade['train_end'].date()} (exclusive)")
        print(f"  Test Period:      {trade['test_start'].date()} to {trade['test_end'].date()}")
        print(f"  Gap:              {(trade['test_start'] - trade['train_end']).days} days")
        
        print(f"\nDATA VERIFICATION (No Look-Ahead Bias):")
        print(f"  Training data dates: {len(v['train_dates'])} months")
        if len(v['train_dates']) > 0:
            print(f"    First: {v['train_dates'][0].date()}, Last: {v['train_dates'][-1].date()}")
        print(f"  Test data dates:     {len(v['test_dates'])} months")
        if len(v['test_dates']) > 0:
            print(f"    First: {v['test_dates'][0].date()}, Last: {v['test_dates'][-1].date()}")
        print(f"  Overlap check:       {'❌ FAILED' if v['has_overlap'] else '✅ PASSED'}")
        if v['has_overlap']:
            print(f"    ⚠️  WARNING: Overlapping dates: {[d.date() for d in v['overlap_dates']]}")
        print(f"  Train end <= Test start: {'✅ PASSED' if v['train_end_before_test_start'] else '❌ FAILED'}")
        print(f"  Overall validation:     {'✅ VALID' if v['is_valid'] else '❌ INVALID'}")
        
        print(f"\nPORTFOLIO DECISIONS (Based on Training Data Only):")
        signals = trade['signals']
        if len(signals) == 0:
            print("  No positions taken")
        else:
            long_positions = signals[signals > 0].sort_values(ascending=False)
            short_positions = signals[signals < 0].sort_values(ascending=True)
            
            print(f"  Total positions: {len(signals)}")
            print(f"  Long positions:  {len(long_positions)}")
            if len(long_positions) > 0:
                print(f"    Top holdings:")
                for ticker, weight in long_positions.head(10).items():
                    print(f"      {ticker:8s} {weight:8.4f} ({weight*100:6.2f}%)")
            
            if len(short_positions) > 0:
                print(f"  Short positions: {len(short_positions)}")
                print(f"    Top shorts:")
                for ticker, weight in short_positions.head(10).items():
                    print(f"      {ticker:8s} {weight:8.4f} ({weight*100:6.2f}%)")
        
        print(f"\nPERFORMANCE:")
        print(f"  Portfolio Return: {trade['portfolio_return']:.4f} ({trade['portfolio_return']*100:.2f}%)")
        
        print("="*80)
    
    def print_summary(self):
        """Print summary of all trades and verification."""
        print("\n" + "="*80)
        print("TRADE LOG SUMMARY")
        print("="*80)
        
        print(f"\nTotal Periods: {len(self.trades)}")
        
        # Verification summary
        valid_periods = sum(1 for v in self.verification_checks if v['is_valid'])
        print(f"Valid Periods (No Look-Ahead): {valid_periods}/{len(self.trades)}")
        
        if valid_periods < len(self.trades):
            print("\n⚠️  WARNING: Some periods have look-ahead bias!")
            for i, (trade, v) in enumerate(zip(self.trades, self.verification_checks)):
                if not v['is_valid']:
                    print(f"  Period {i+1}: Invalid")
        
        # Performance summary
        returns = [t['portfolio_return'] for t in self.trades]
        if returns:
            print(f"\nPerformance Summary:")
            print(f"  Total Return: {sum(returns):.4f} ({sum(returns)*100:.2f}%)")
            print(f"  Average Return: {sum(returns)/len(returns):.4f} ({sum(returns)/len(returns)*100:.2f}%)")
            print(f"  Winning Periods: {sum(1 for r in returns if r > 0)}/{len(returns)}")
        
        print("="*80)
    
    def export_to_csv(self, filepath: str):
        """
        Export trade log to CSV with detailed transaction information.
        
        The CSV includes all information needed to replicate trades:
        - Period information (training and test dates)
        - Ticker symbols
        - Position weights (for portfolio construction)
        - Position type (Long/Short)
        - Portfolio return for the period
        - Validation flags (no look-ahead bias)
        """
        rows = []
        for trade in self.trades:
            # If no signals, still record the period with 0% return
            if len(trade['signals']) == 0:
                rows.append({
                    'Period': trade['period'],
                    'Train_Start': trade['train_start'].date(),
                    'Train_End': trade['train_end'].date(),
                    'Test_Start': trade['test_start'].date(),
                    'Test_End': trade['test_end'].date(),
                    'Ticker': 'NONE',
                    'Weight': 0.0,
                    'Position_Type': 'None',
                    'Portfolio_Return': trade['portfolio_return'],
                    'Valid_No_Lookahead': trade['verification']['is_valid']
                })
            else:
                # Record each position in the portfolio
                for ticker, weight in trade['signals'].items():
                    rows.append({
                        'Period': trade['period'],
                        'Train_Start': trade['train_start'].date(),
                        'Train_End': trade['train_end'].date(),
                        'Test_Start': trade['test_start'].date(),
                        'Test_End': trade['test_end'].date(),
                        'Ticker': ticker,
                        'Weight': weight,
                        'Position_Type': 'Long' if weight > 0 else 'Short',
                        'Portfolio_Return': trade['portfolio_return'],
                        'Valid_No_Lookahead': trade['verification']['is_valid']
                    })
        
        try:
            df = pd.DataFrame(rows)
            # Ensure directory exists
            import os
            os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
            df.to_csv(filepath, index=False)
            print(f"\nTrade log exported to {filepath}")
            print(f"  Total periods: {df['Period'].nunique()}")
            print(f"  Total positions: {len(df[df['Ticker'] != 'NONE'])}")
        except PermissionError:
            # File is likely open in another program (Excel, etc.)
            raise PermissionError(f"Cannot write to {filepath}. File may be open in another program. Please close it and try again.")
        except Exception as e:
            raise Exception(f"Error writing to {filepath}: {e}")
    
    def get_all_trades(self) -> pd.DataFrame:
        """Get all trades as a DataFrame."""
        rows = []
        for trade in self.trades:
            for ticker, weight in trade['signals'].items():
                rows.append({
                    'Period': trade['period'],
                    'Train_Start': trade['train_start'],
                    'Train_End': trade['train_end'],
                    'Test_Start': trade['test_start'],
                    'Test_End': trade['test_end'],
                    'Ticker': ticker,
                    'Weight': weight,
                    'Position_Type': 'Long' if weight > 0 else 'Short',
                    'Portfolio_Return': trade['portfolio_return'],
                    'Valid_No_Lookahead': trade['verification']['is_valid']
                })
        
        return pd.DataFrame(rows)

