"""
Test Script for Trading Signal Bot
Simple validation and testing of bot components
"""

import asyncio
import sys
import os
from pathlib import Path

# Add current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from indicators import TechnicalIndicators, SignalGenerator
from data_fetcher import DataFetcher, DataManager
import pandas as pd
import numpy as np


def test_technical_indicators():
    """Test technical indicators with sample data"""
    print("Testing Technical Indicators...")
    
    # Create sample OHLCV data
    np.random.seed(42)  # For reproducible results
    dates = pd.date_range('2024-01-01', periods=100, freq='5min')
    
    # Generate realistic price data
    base_price = 100
    price_changes = np.random.normal(0, 0.02, 100).cumsum()
    close_prices = base_price * (1 + price_changes)
    
    # Generate OHLC data
    highs = close_prices * (1 + np.abs(np.random.normal(0, 0.01, 100)))
    lows = close_prices * (1 - np.abs(np.random.normal(0, 0.01, 100)))
    opens = close_prices + np.random.normal(0, 0.005, 100)
    volumes = np.random.randint(1000, 10000, 100)
    
    sample_data = pd.DataFrame({
        'open': opens,
        'high': highs,
        'low': lows,
        'close': close_prices,
        'volume': volumes
    }, index=dates)
    
    indicators = TechnicalIndicators()
    
    try:
        # Test RSI
        rsi = indicators.rsi(sample_data['close'])
        print(f"✓ RSI calculated: Latest value = {rsi.iloc[-1]:.2f}")
        
        # Test EMA
        ema_9 = indicators.ema(sample_data['close'], 9)
        ema_21 = indicators.ema(sample_data['close'], 21)
        print(f"✓ EMA calculated: EMA9 = {ema_9.iloc[-1]:.2f}, EMA21 = {ema_21.iloc[-1]:.2f}")
        
        # Test SuperTrend
        supertrend, trend = indicators.supertrend(
            sample_data['high'], sample_data['low'], sample_data['close']
        )
        print(f"✓ SuperTrend calculated: Value = {supertrend.iloc[-1]:.2f}, Trend = {trend.iloc[-1]}")
        
        return True
        
    except Exception as e:
        print(f"✗ Technical indicators test failed: {e}")
        return False


def test_signal_generation():
    """Test signal generation logic"""
    print("\nTesting Signal Generation...")
    
    try:
        # Create sample data for signal testing
        np.random.seed(42)
        dates = pd.date_range('2024-01-01', periods=50, freq='5min')
        
        # Create data that should generate signals
        close_prices = np.array([100 + i * 0.1 + np.random.normal(0, 0.1) for i in range(50)])
        highs = close_prices * 1.01
        lows = close_prices * 0.99
        opens = close_prices + np.random.normal(0, 0.05, 50)
        volumes = np.random.randint(1000, 10000, 50)
        
        test_data = pd.DataFrame({
            'open': opens,
            'high': highs,
            'low': lows,
            'close': close_prices,
            'volume': volumes
        }, index=dates)
        
        signal_generator = SignalGenerator()
        signals_df = signal_generator.generate_signals(test_data)
        
        # Check if indicators were calculated
        required_columns = ['rsi', 'ema_9', 'ema_21', 'supertrend', 'st_trend', 'signal']
        missing_columns = [col for col in required_columns if col not in signals_df.columns]
        
        if missing_columns:
            print(f"✗ Missing columns in signals: {missing_columns}")
            return False
        
        print(f"✓ Signal generation successful")
        print(f"  - RSI range: {signals_df['rsi'].min():.1f} - {signals_df['rsi'].max():.1f}")
        print(f"  - Signals generated: {(signals_df['signal'] != 0).sum()}")
        
        # Test latest signal detection
        latest_signal = signal_generator.get_latest_signal(signals_df)
        if latest_signal:
            print(f"✓ Latest signal detected: {latest_signal['type']}")
        else:
            print("✓ No current signals (normal)")
        
        return True
        
    except Exception as e:
        print(f"✗ Signal generation test failed: {e}")
        return False


async def test_data_fetcher():
    """Test data fetching capabilities"""
    print("\nTesting Data Fetcher...")
    
    try:
        data_fetcher = DataFetcher()
        
        # Test crypto data (public API)
        print("Testing crypto data fetching...")
        crypto_data = data_fetcher.get_crypto_data('BTCUSDT', '5m', 10)
        
        if crypto_data is not None and not crypto_data.empty:
            print(f"✓ Crypto data fetched: {len(crypto_data)} candles")
            print(f"  Latest BTC price: ${crypto_data['close'].iloc[-1]:.2f}")
        else:
            print("⚠ Crypto data fetch returned empty (may be network issue)")
        
        # Test stock data
        print("Testing stock data fetching...")
        stock_data = data_fetcher.get_stock_data('AAPL', '5d', '5m')
        
        if stock_data is not None and not stock_data.empty:
            print(f"✓ Stock data fetched: {len(stock_data)} candles")
            print(f"  Latest AAPL price: ${stock_data['close'].iloc[-1]:.2f}")
        else:
            print("⚠ Stock data fetch returned empty (market may be closed)")
        
        # Test market status
        market_status = data_fetcher.get_market_status()
        print(f"✓ Market status: Crypto={market_status['crypto']}, Stock={market_status['stock']}")
        
        return True
        
    except Exception as e:
        print(f"✗ Data fetcher test failed: {e}")
        return False


def test_configuration():
    """Test configuration loading"""
    print("\nTesting Configuration...")
    
    try:
        config_file = Path('.env')
        if not config_file.exists():
            print("⚠ .env file not found (expected for first run)")
            return True
        
        # Try to import and test config
        from trading_bot import TradingBotConfig
        config = TradingBotConfig()
        
        # Test basic config loading
        if hasattr(config, 'crypto_symbols') and config.crypto_symbols:
            print(f"✓ Crypto symbols loaded: {config.crypto_symbols}")
        
        if hasattr(config, 'timeframe'):
            print(f"✓ Timeframe: {config.timeframe}")
        
        if hasattr(config, 'risk_percentage'):
            print(f"✓ Risk percentage: {config.risk_percentage}")
        
        print("✓ Configuration loading successful")
        return True
        
    except Exception as e:
        print(f"✗ Configuration test failed: {e}")
        return False


async def test_telegram_format():
    """Test Telegram message formatting"""
    print("\nTesting Telegram Message Formatting...")
    
    try:
        from telegram_bot import TelegramNotifier
        
        # Create dummy notifier (won't actually send)
        notifier = TelegramNotifier("dummy_token", "dummy_chat_id")
        
        # Test signal formatting
        sample_signal = {
            'type': 'BUY',
            'price': 45234.56,
            'rsi': 52.34,
            'ema_9': 45100.23,
            'ema_21': 44890.45,
            'trend': 'BULLISH',
            'timestamp': pd.Timestamp.now()
        }
        
        message = notifier.format_trading_signal(sample_signal, 'BTCUSDT')
        
        if "BUY SIGNAL" in message and "BTCUSDT" in message:
            print("✓ Signal message formatting successful")
        else:
            print("✗ Signal message formatting failed")
            return False
        
        # Test status formatting
        sample_status = {
            'uptime': '2 hours, 30 minutes',
            'signals_sent': 5,
            'errors': 0,
            'last_update': '2024-01-15 14:30:25'
        }
        
        status_message = notifier.format_bot_status(sample_status)
        
        if "BOT STATUS" in status_message and "Signals Sent" in status_message:
            print("✓ Status message formatting successful")
        else:
            print("✗ Status message formatting failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Telegram formatting test failed: {e}")
        return False


def check_dependencies():
    """Check if all required dependencies are installed"""
    print("Checking Dependencies...")
    
    required_packages = [
        'pandas', 'numpy', 'yfinance', 'ccxt', 'requests', 
        'telegram', 'python-dotenv', 'asyncio'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'telegram':
                import telegram
            elif package == 'python-dotenv':
                import dotenv
            else:
                __import__(package)
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} - NOT INSTALLED")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠ Missing packages: {', '.join(missing_packages)}")
        print("Run: python setup.py to install dependencies")
        return False
    
    print("✓ All dependencies are installed")
    return True


async def main():
    """Main test function"""
    print("=== Trading Signal Bot Test Suite ===\n")
    
    tests = [
        ("Dependencies", check_dependencies),
        ("Technical Indicators", test_technical_indicators),
        ("Signal Generation", test_signal_generation),
        ("Configuration", test_configuration),
        ("Telegram Formatting", test_telegram_format),
        ("Data Fetcher", test_data_fetcher)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()
            
            if result:
                passed += 1
            else:
                failed += 1
                
        except Exception as e:
            print(f"✗ {test_name} failed with exception: {e}")
            failed += 1
        
        print()  # Add spacing between tests
    
    print("=== Test Results ===")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total:  {passed + failed}")
    
    if failed == 0:
        print("\n🎉 All tests passed! Your bot setup looks good.")
        print("Next steps:")
        print("1. Configure your .env file with real credentials")
        print("2. Run the bot: python trading_bot.py")
    else:
        print(f"\n⚠ {failed} test(s) failed. Please fix the issues before running the bot.")
    
    return failed == 0


if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Test suite failed: {e}")
        sys.exit(1)
