"""
Verification script to check that all components are working correctly.
Run this to verify your setup before running strategies.
"""

import os
import sys
from pathlib import Path


def check_files_exist():
    """Check that all required files exist."""
    print("="*80)
    print("CHECKING REQUIRED FILES")
    print("="*80)
    
    required_files = [
        'str_price_momentum.py',
        'str_earnings_momentum.py',
        'compare_price_vs_earnings.py',
        'data_fetcher.py',
        'strategies.py',
        'backtester.py',
        'reporting.py',
        'trade_logger.py',
        'strategy_comparison.py',
    ]
    
    missing_files = []
    for file in required_files:
        if os.path.exists(file):
            print(f"  ✓ {file}")
        else:
            print(f"  ✗ {file} - MISSING")
            missing_files.append(file)
    
    if missing_files:
        print(f"\nERROR: Missing {len(missing_files)} required file(s)")
        return False
    else:
        print(f"\n✓ All required files present")
        return True


def check_log_folder():
    """Check that log folder exists and is writable."""
    print("\n" + "="*80)
    print("CHECKING LOG FOLDER")
    print("="*80)
    
    log_dir = 'log'
    
    # Check if folder exists
    if os.path.exists(log_dir):
        print(f"  ✓ Log folder exists: {log_dir}/")
    else:
        print(f"  ✗ Log folder missing: {log_dir}/")
        print(f"  Creating log folder...")
        try:
            os.makedirs(log_dir, exist_ok=True)
            print(f"  ✓ Log folder created")
        except Exception as e:
            print(f"  ✗ Failed to create log folder: {e}")
            return False
    
    # Check if writable
    test_file = os.path.join(log_dir, 'test_write.txt')
    try:
        with open(test_file, 'w') as f:
            f.write('test')
        os.remove(test_file)
        print(f"  ✓ Log folder is writable")
        return True
    except Exception as e:
        print(f"  ✗ Log folder is not writable: {e}")
        return False


def check_imports():
    """Check that all modules can be imported."""
    print("\n" + "="*80)
    print("CHECKING MODULE IMPORTS")
    print("="*80)
    
    modules = [
        ('data_fetcher', 'DataFetcher'),
        ('strategies', 'MomentumStrategy', 'EarningsMomentumStrategy'),
        ('backtester', 'WalkForwardBacktester'),
        ('reporting', 'BacktestReporter'),
        ('trade_logger', 'TradeLog'),
        ('strategy_comparison', 'StrategyComparison'),
    ]
    
    failed_imports = []
    for module_info in modules:
        module_name = module_info[0]
        class_names = module_info[1:]
        
        try:
            module = __import__(module_name)
            for class_name in class_names:
                if hasattr(module, class_name):
                    print(f"  ✓ {module_name}.{class_name}")
                else:
                    print(f"  ✗ {module_name}.{class_name} - NOT FOUND")
                    failed_imports.append(f"{module_name}.{class_name}")
        except ImportError as e:
            print(f"  ✗ {module_name} - IMPORT ERROR: {e}")
            failed_imports.append(module_name)
        except Exception as e:
            print(f"  ✗ {module_name} - ERROR: {e}")
            failed_imports.append(module_name)
    
    if failed_imports:
        print(f"\nERROR: Failed to import {len(failed_imports)} module(s)")
        return False
    else:
        print(f"\n✓ All modules imported successfully")
        return True


def check_dependencies():
    """Check that required Python packages are installed."""
    print("\n" + "="*80)
    print("CHECKING PYTHON DEPENDENCIES")
    print("="*80)
    
    required_packages = [
        'pandas',
        'numpy',
        'yfinance',
        'matplotlib',
        'seaborn',
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} - NOT INSTALLED")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\nWARNING: Missing {len(missing_packages)} package(s)")
        print(f"  Install with: pip install {' '.join(missing_packages)}")
        return False
    else:
        print(f"\n✓ All required packages installed")
        return True


def check_strategy_scripts():
    """Check that strategy scripts are syntactically correct."""
    print("\n" + "="*80)
    print("CHECKING STRATEGY SCRIPTS")
    print("="*80)
    
    scripts = [
        'str_price_momentum.py',
        'str_earnings_momentum.py',
        'compare_price_vs_earnings.py',
    ]
    
    failed_scripts = []
    for script in scripts:
        try:
            with open(script, 'r') as f:
                code = f.read()
            compile(code, script, 'exec')
            print(f"  ✓ {script} - Syntax OK")
        except SyntaxError as e:
            print(f"  ✗ {script} - SYNTAX ERROR: {e}")
            failed_scripts.append(script)
        except Exception as e:
            print(f"  ✗ {script} - ERROR: {e}")
            failed_scripts.append(script)
    
    if failed_scripts:
        print(f"\nERROR: {len(failed_scripts)} script(s) have errors")
        return False
    else:
        print(f"\n✓ All strategy scripts are valid")
        return True


def main():
    """Run all verification checks."""
    print("\n" + "="*80)
    print("SETUP VERIFICATION")
    print("="*80)
    print("\nThis script will verify that your backtesting framework is set up correctly.")
    print("="*80)
    
    results = []
    
    # Run all checks
    results.append(("Files", check_files_exist()))
    results.append(("Log Folder", check_log_folder()))
    results.append(("Dependencies", check_dependencies()))
    results.append(("Imports", check_imports()))
    results.append(("Scripts", check_strategy_scripts()))
    
    # Summary
    print("\n" + "="*80)
    print("VERIFICATION SUMMARY")
    print("="*80)
    
    all_passed = True
    for check_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status} - {check_name}")
        if not passed:
            all_passed = False
    
    print("="*80)
    
    if all_passed:
        print("\n✓ ALL CHECKS PASSED!")
        print("\nNext steps:")
        print("  1. Run: python str_price_momentum.py")
        print("  2. Run: python str_earnings_momentum.py")
        print("  3. Run: python compare_price_vs_earnings.py")
        print("\nTrade logs will be saved to the 'log/' folder")
        return 0
    else:
        print("\n✗ SOME CHECKS FAILED")
        print("Please fix the errors above before running strategies.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

