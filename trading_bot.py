"""
Main Trading Bot Application
Combines all components for comprehensive trading signal generation
"""

import asyncio
import logging
import os
import sys
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import signal
import json
from pathlib import Path

# Environment and configuration
from dotenv import load_dotenv

# Local imports
from indicators import SignalGenerator, TechnicalIndicators
from data_fetcher import DataFetcher, DataManager
from telegram_bot import TelegramNotifier, TelegramManager

# Setup logging
def setup_logging(log_level: str = 'INFO', log_file: str = 'trading_bot.log'):
    """Setup comprehensive logging"""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=log_format,
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Reduce noise from external libraries
    logging.getLogger('ccxt').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('telegram').setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


class RiskManager:
    """Handles risk management calculations and validation"""
    
    def __init__(self, max_risk_percent: float = 0.02):
        """
        Initialize risk manager
        
        Args:
            max_risk_percent: Maximum risk per trade (default 2%)
        """
        self.max_risk_percent = max_risk_percent
        self.max_daily_trades = 10
        self.daily_trade_count = 0
        self.last_reset_date = datetime.now().date()
    
    def reset_daily_counters(self):
        """Reset daily counters if needed"""
        today = datetime.now().date()
        if today != self.last_reset_date:
            self.daily_trade_count = 0
            self.last_reset_date = today
            logger.info("Daily trade counters reset")
    
    def can_trade(self, signal_type: str) -> bool:
        """
        Check if trading is allowed based on risk parameters
        
        Args:
            signal_type: 'BUY' or 'SELL'
            
        Returns:
            bool: True if trade is allowed
        """
        self.reset_daily_counters()
        
        # Check daily trade limit
        if self.daily_trade_count >= self.max_daily_trades:
            logger.warning(f"Daily trade limit reached: {self.daily_trade_count}")
            return False
        
        return True
    
    def calculate_position_size(self, account_balance: float, entry_price: float, 
                              stop_loss: float) -> float:
        """
        Calculate position size based on risk management
        
        Args:
            account_balance: Total account balance
            entry_price: Entry price for position
            stop_loss: Stop loss price
            
        Returns:
            float: Position size
        """
        try:
            risk_amount = account_balance * self.max_risk_percent
            price_difference = abs(entry_price - stop_loss)
            
            if price_difference == 0:
                return 0
            
            position_size = risk_amount / price_difference
            return position_size
            
        except Exception as e:
            logger.error(f"Error calculating position size: {e}")
            return 0
    
    def log_trade(self, signal_type: str, symbol: str, price: float):
        """Log trade for tracking"""
        self.daily_trade_count += 1
        logger.info(f"Trade logged: {signal_type} {symbol} at {price} (Daily count: {self.daily_trade_count})")


class TradingBotConfig:
    """Configuration management for the trading bot"""
    
    def __init__(self, config_file: str = '.env'):
        """Load configuration from environment file"""
        load_dotenv(config_file)
        self.load_config()
    
    def load_config(self):
        """Load all configuration parameters"""
        # Telegram settings
        self.telegram_bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.telegram_chat_id = os.getenv('TELEGRAM_CHAT_ID')
        
        # Trading symbols
        crypto_symbols = os.getenv('TRADING_SYMBOLS', 'BTCUSDT,ETHUSDT').split(',')
        stock_symbols = os.getenv('STOCK_SYMBOLS', 'AAPL,TSLA').split(',')
        self.crypto_symbols = [s.strip() for s in crypto_symbols]
        self.stock_symbols = [s.strip() for s in stock_symbols]
        
        # Technical settings
        self.timeframe = os.getenv('TIMEFRAME', '5m')
        self.rsi_period = int(os.getenv('RSI_PERIOD', '14'))
        self.rsi_oversold = float(os.getenv('RSI_OVERSOLD', '30'))
        self.rsi_overbought = float(os.getenv('RSI_OVERBOUGHT', '70'))
        self.ema_fast = int(os.getenv('EMA_FAST', '9'))
        self.ema_slow = int(os.getenv('EMA_SLOW', '21'))
        self.supertrend_period = int(os.getenv('SUPERTREND_PERIOD', '10'))
        self.supertrend_multiplier = float(os.getenv('SUPERTREND_MULTIPLIER', '3.0'))
        
        # Risk management
        self.risk_percentage = float(os.getenv('RISK_PERCENTAGE', '0.02'))
        
        # API credentials
        self.binance_api_key = os.getenv('BINANCE_API_KEY')
        self.binance_secret_key = os.getenv('BINANCE_SECRET_KEY')
        self.alpha_vantage_api_key = os.getenv('ALPHA_VANTAGE_API_KEY')
        
        # Bot settings
        self.update_interval = int(os.getenv('UPDATE_INTERVAL', '300'))
        self.max_retries = int(os.getenv('MAX_RETRIES', '3'))
        self.reconnect_delay = int(os.getenv('RECONNECT_DELAY', '5'))
        
        # Logging
        self.log_level = os.getenv('LOG_LEVEL', 'INFO')
        self.log_file = os.getenv('LOG_FILE', 'trading_bot.log')
    
    def validate_config(self) -> bool:
        """Validate configuration parameters"""
        if not self.telegram_bot_token or not self.telegram_chat_id:
            logger.error("Telegram credentials not provided")
            return False
        
        if not self.crypto_symbols and not self.stock_symbols:
            logger.error("No trading symbols configured")
            return False
        
        return True
    
    def get_config_summary(self) -> Dict:
        """Get configuration summary for logging"""
        return {
            'crypto_symbols': self.crypto_symbols,
            'stock_symbols': self.stock_symbols,
            'timeframe': self.timeframe,
            'update_interval': self.update_interval,
            'risk_percentage': self.risk_percentage
        }


class TradingBot:
    """Main trading bot class"""
    
    def __init__(self, config: TradingBotConfig):
        """Initialize trading bot with configuration"""
        self.config = config
        self.running = False
        self.start_time = datetime.now()
        self.signals_sent = 0
        self.errors = 0
        self.last_update = None
        
        # Initialize components
        self.risk_manager = RiskManager(config.risk_percentage)
        self.signal_generator = SignalGenerator(config.rsi_oversold, config.rsi_overbought)
        
        # Initialize data fetcher
        self.data_fetcher = DataFetcher(
            binance_api_key=config.binance_api_key,
            binance_secret=config.binance_secret_key
        )
        self.data_manager = DataManager(self.data_fetcher)
        
        # Initialize Telegram
        self.telegram_notifier = TelegramNotifier(
            config.telegram_bot_token,
            config.telegram_chat_id
        )
        self.telegram_manager = TelegramManager(self.telegram_notifier)
        
        # Track last signals to avoid duplicates
        self.last_signals = {}
        
        logger.info("Trading bot initialized successfully")
    
    async def start(self):
        """Start the trading bot"""
        try:
            logger.info("Starting trading bot...")
            self.running = True
            
            # Start Telegram manager
            await self.telegram_manager.start()
            
            # Test Telegram connection
            connection_ok = await self.telegram_notifier.test_connection()
            if not connection_ok:
                logger.error("Failed to connect to Telegram")
                return
            
            # Send startup message
            await self.telegram_notifier.send_startup_message(
                self.config.get_config_summary()
            )
            
            # Start main loop
            await self.run_main_loop()
            
        except Exception as e:
            logger.error(f"Error starting bot: {e}")
            self.errors += 1
            await self.telegram_manager.queue_error(str(e), "Bot startup")
        finally:
            await self.stop()
    
    async def stop(self):
        """Stop the trading bot"""
        logger.info("Stopping trading bot...")
        self.running = False
        
        if hasattr(self, 'telegram_manager'):
            await self.telegram_manager.stop()
        
        logger.info("Trading bot stopped")
    
    async def run_main_loop(self):
        """Main trading bot loop"""
        logger.info("Starting main trading loop")
        
        while self.running:
            try:
                # Process crypto symbols (24/7 operation)
                if self.config.crypto_symbols:
                    await self.process_symbols(self.config.crypto_symbols, 'crypto')
                else:
                    logger.warning("No crypto symbols configured for monitoring")
                
                # Process stock symbols (only if configured and during market hours)
                if self.config.stock_symbols:
                    market_status = self.data_fetcher.get_market_status()
                    if market_status.get('stock', False):
                        await self.process_symbols(self.config.stock_symbols, 'stock')
                    else:
                        logger.debug("Stock market is closed, skipping stock analysis")
                
                # Send status update periodically
                await self.send_status_update()
                
                # Update last update time
                self.last_update = datetime.now()
                
                # Wait for next iteration
                logger.info(f"Waiting {self.config.update_interval} seconds for next update")
                await asyncio.sleep(self.config.update_interval)
                
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                self.errors += 1
                self.telegram_manager.queue_error(str(e), "Main loop")
                await asyncio.sleep(self.config.reconnect_delay)
    
    async def process_symbols(self, symbols: List[str], asset_type: str):
        """Process trading signals for a list of symbols"""
        logger.info(f"Processing {len(symbols)} {asset_type} symbols")
        
        try:
            # Fetch data for all symbols
            data_dict = self.data_manager.get_data_for_symbols(
                symbols, asset_type, self.config.timeframe, 200
            )
            
            # Process each symbol
            for symbol, data in data_dict.items():
                if data is None or data.empty:
                    logger.warning(f"No data available for {symbol}")
                    continue
                
                try:
                    # Generate signals
                    signals_df = self.signal_generator.generate_signals(data)
                    latest_signal = self.signal_generator.get_latest_signal(signals_df)
                    
                    if latest_signal:
                        # Check risk management
                        if self.risk_manager.can_trade(latest_signal['type']):
                            # Check if this is a new signal
                            if self.is_new_signal(symbol, latest_signal):
                                await self.handle_new_signal(symbol, latest_signal)
                            else:
                                logger.info(f"Duplicate signal ignored for {symbol}")
                        else:
                            logger.warning(f"Trade blocked by risk management for {symbol}")
                    
                except Exception as e:
                    logger.error(f"Error processing {symbol}: {e}")
                    self.errors += 1
                    
        except Exception as e:
            logger.error(f"Error processing {asset_type} symbols: {e}")
            self.errors += 1
    
    def is_new_signal(self, symbol: str, signal: Dict) -> bool:
        """Check if this is a new signal"""
        signal_key = f"{symbol}_{signal['type']}"
        last_signal_time = self.last_signals.get(signal_key)
        
        # Consider signals older than 1 hour as new
        if last_signal_time is None:
            return True
        
        time_diff = datetime.now() - last_signal_time
        return time_diff.total_seconds() > 3600  # 1 hour
    
    async def handle_new_signal(self, symbol: str, signal: Dict):
        """Handle a new trading signal"""
        try:
            logger.info(f"New {signal['type']} signal for {symbol} at {signal['price']}")
            
            # Log the trade in risk manager
            self.risk_manager.log_trade(signal['type'], symbol, signal['price'])
            
            # Send Telegram notification
            self.telegram_manager.queue_signal(signal, symbol)
            
            # Update tracking
            signal_key = f"{symbol}_{signal['type']}"
            self.last_signals[signal_key] = datetime.now()
            self.signals_sent += 1
            
            logger.info(f"Signal processed successfully for {symbol}")
            
        except Exception as e:
            logger.error(f"Error handling signal for {symbol}: {e}")
            self.errors += 1
    
    async def send_status_update(self):
        """Send periodic status updates"""
        try:
            # Send status every hour
            if (datetime.now().minute == 0 and 
                datetime.now().second < self.config.update_interval):
                
                uptime = str(datetime.now() - self.start_time)
                status = {
                    'uptime': uptime,
                    'signals_sent': self.signals_sent,
                    'errors': self.errors,
                    'last_update': self.last_update.strftime('%Y-%m-%d %H:%M:%S') if self.last_update else 'Never'
                }
                
                self.telegram_manager.queue_status(status)
                logger.info("Status update queued")
                
        except Exception as e:
            logger.error(f"Error sending status update: {e}")
    
    def get_bot_stats(self) -> Dict:
        """Get bot statistics"""
        uptime = datetime.now() - self.start_time
        return {
            'uptime_seconds': uptime.total_seconds(),
            'uptime_str': str(uptime),
            'signals_sent': self.signals_sent,
            'errors': self.errors,
            'last_update': self.last_update,
            'daily_trades': self.risk_manager.daily_trade_count
        }


def signal_handler(signum, frame):
    """Handle system signals for graceful shutdown"""
    logger.info(f"Received signal {signum}, shutting down gracefully...")
    sys.exit(0)


async def main():
    """Main entry point"""
    # Setup signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Load configuration
        config = TradingBotConfig()
        
        # Setup logging
        setup_logging(config.log_level, config.log_file)
        
        logger.info("=== Trading Bot Starting ===")
        logger.info(f"Configuration: {config.get_config_summary()}")
        
        # Validate configuration
        if not config.validate_config():
            logger.error("Configuration validation failed")
            return
        
        # Create and start bot
        bot = TradingBot(config)
        await bot.start()
        
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        raise


if __name__ == "__main__":
    """Entry point for the trading bot"""
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nBot stopped by user")
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)
