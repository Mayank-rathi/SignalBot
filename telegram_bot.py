"""
Telegram Bot Module
Handles Telegram integration for sending trading signals and alerts
"""

import asyncio
import logging
from datetime import datetime
from typing import Optional, Dict, Any
from telegram import Bot
from telegram.error import TelegramError, NetworkError, RetryAfter
import time
from functools import wraps

logger = logging.getLogger(__name__)


def telegram_retry(max_retries: int = 3, delay: float = 1.0):
    """Decorator for retrying Telegram operations"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except RetryAfter as e:
                    wait_time = e.retry_after + 1
                    logger.warning(f"Rate limited. Waiting {wait_time}s before retry {attempt + 1}")
                    await asyncio.sleep(wait_time)
                except NetworkError as e:
                    logger.warning(f"Network error on attempt {attempt + 1}: {e}")
                    if attempt == max_retries - 1:
                        raise e
                    await asyncio.sleep(delay * (2 ** attempt))
                except Exception as e:
                    logger.error(f"Unexpected error on attempt {attempt + 1}: {e}")
                    if attempt == max_retries - 1:
                        raise e
                    await asyncio.sleep(delay)
            return None
        return wrapper
    return decorator


class TelegramNotifier:
    """Handles Telegram notifications for trading signals"""
    
    def __init__(self, bot_token: str, chat_id: str):
        """
        Initialize Telegram notifier
        
        Args:
            bot_token: Telegram bot token
            chat_id: Target chat ID for notifications
        """
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.bot = Bot(token=bot_token)
        self.last_message_time = {}
        self.min_message_interval = 60  # Minimum seconds between duplicate messages
    
    @telegram_retry(max_retries=3)
    async def send_message(self, message: str, parse_mode: str = 'HTML') -> bool:
        """
        Send a message to Telegram
        
        Args:
            message: Message text
            parse_mode: Message format ('HTML' or 'Markdown')
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode=parse_mode,
                disable_web_page_preview=True
            )
            logger.info("Message sent to Telegram successfully")
            return True
            
        except TelegramError as e:
            logger.error(f"Telegram error: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending message: {e}")
            return False
    
    def should_send_message(self, message_key: str) -> bool:
        """
        Check if enough time has passed since the last similar message
        
        Args:
            message_key: Unique key for the message type
            
        Returns:
            bool: True if message should be sent
        """
        current_time = time.time()
        last_time = self.last_message_time.get(message_key, 0)
        
        if current_time - last_time >= self.min_message_interval:
            self.last_message_time[message_key] = current_time
            return True
        return False
    
    def format_trading_signal(self, signal: Dict[str, Any], symbol: str) -> str:
        """
        Format a trading signal for Telegram
        
        Args:
            signal: Signal information dictionary
            symbol: Trading symbol
            
        Returns:
            str: Formatted message
        """
        try:
            signal_type = signal.get('type', 'UNKNOWN')
            price = signal.get('price', 0)
            rsi = signal.get('rsi', 0)
            ema_9 = signal.get('ema_9', 0)
            ema_21 = signal.get('ema_21', 0)
            trend = signal.get('trend', 'UNKNOWN')
            timestamp = signal.get('timestamp', datetime.now())
            
            # Determine emoji based on signal type
            emoji = "🟢" if signal_type == "BUY" else "🔴" if signal_type == "SELL" else "⚪"
            
            # Format timestamp
            time_str = timestamp.strftime("%Y-%m-%d %H:%M:%S") if hasattr(timestamp, 'strftime') else str(timestamp)
            
            message = f"""
{emoji} <b>{signal_type} SIGNAL</b> {emoji}

💰 <b>Symbol:</b> {symbol}
💵 <b>Price:</b> ${price:.4f}
📊 <b>RSI:</b> {rsi:.2f}
📈 <b>EMA 9:</b> ${ema_9:.4f}
📈 <b>EMA 21:</b> ${ema_21:.4f}
🎯 <b>Trend:</b> {trend}
⏰ <b>Time:</b> {time_str}

<i>⚠️ Risk Management: Never risk more than 1-2% of your capital on any single trade!</i>
            """.strip()
            
            return message
            
        except Exception as e:
            logger.error(f"Error formatting trading signal: {e}")
            return f"Trading Signal Error: {e}"
    
    def format_market_summary(self, market_data: Dict[str, Any]) -> str:
        """
        Format market summary for Telegram
        
        Args:
            market_data: Market information dictionary
            
        Returns:
            str: Formatted message
        """
        try:
            message = "📊 <b>MARKET SUMMARY</b> 📊\n\n"
            
            for symbol, data in market_data.items():
                if isinstance(data, dict):
                    price = data.get('price', 'N/A')
                    change = data.get('change', 'N/A')
                    change_emoji = "🟢" if isinstance(change, (int, float)) and change > 0 else "🔴"
                    
                    message += f"{change_emoji} <b>{symbol}:</b> ${price} ({change}%)\n"
            
            message += f"\n⏰ <i>Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</i>"
            
            return message
            
        except Exception as e:
            logger.error(f"Error formatting market summary: {e}")
            return f"Market Summary Error: {e}"
    
    def format_bot_status(self, status: Dict[str, Any]) -> str:
        """
        Format bot status for Telegram
        
        Args:
            status: Status information dictionary
            
        Returns:
            str: Formatted message
        """
        try:
            uptime = status.get('uptime', 'Unknown')
            signals_sent = status.get('signals_sent', 0)
            errors = status.get('errors', 0)
            last_update = status.get('last_update', 'Never')
            
            message = f"""
🤖 <b>BOT STATUS</b> 🤖

⏰ <b>Uptime:</b> {uptime}
📊 <b>Signals Sent:</b> {signals_sent}
❌ <b>Errors:</b> {errors}
🔄 <b>Last Update:</b> {last_update}

<i>Bot is running and monitoring markets...</i>
            """.strip()
            
            return message
            
        except Exception as e:
            logger.error(f"Error formatting bot status: {e}")
            return f"Bot Status Error: {e}"
    
    async def send_trading_signal(self, signal: Dict[str, Any], symbol: str) -> bool:
        """
        Send a trading signal notification
        
        Args:
            signal: Signal information
            symbol: Trading symbol
            
        Returns:
            bool: True if sent successfully
        """
        try:
            message_key = f"signal_{symbol}_{signal.get('type', 'unknown')}"
            
            # Check if we should send this message (avoid spam)
            if not self.should_send_message(message_key):
                logger.info(f"Skipping duplicate signal for {symbol}")
                return False
            
            message = self.format_trading_signal(signal, symbol)
            return await self.send_message(message)
            
        except Exception as e:
            logger.error(f"Error sending trading signal: {e}")
            return False
    
    async def send_market_summary(self, market_data: Dict[str, Any]) -> bool:
        """
        Send market summary
        
        Args:
            market_data: Market information
            
        Returns:
            bool: True if sent successfully
        """
        try:
            message = self.format_market_summary(market_data)
            return await self.send_message(message)
            
        except Exception as e:
            logger.error(f"Error sending market summary: {e}")
            return False
    
    async def send_bot_status(self, status: Dict[str, Any]) -> bool:
        """
        Send bot status update
        
        Args:
            status: Status information
            
        Returns:
            bool: True if sent successfully
        """
        try:
            message = self.format_bot_status(status)
            return await self.send_message(message)
            
        except Exception as e:
            logger.error(f"Error sending bot status: {e}")
            return False
    
    async def send_error_alert(self, error_message: str, context: str = None) -> bool:
        """
        Send error alert
        
        Args:
            error_message: Error description
            context: Additional context information
            
        Returns:
            bool: True if sent successfully
        """
        try:
            emoji = "⚠️"
            message = f"{emoji} <b>BOT ERROR</b> {emoji}\n\n"
            message += f"<b>Error:</b> {error_message}\n"
            
            if context:
                message += f"<b>Context:</b> {context}\n"
            
            message += f"<b>Time:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            message += "\n<i>Please check the bot logs for more details.</i>"
            
            return await self.send_message(message)
            
        except Exception as e:
            logger.error(f"Error sending error alert: {e}")
            return False
    
    async def send_startup_message(self, config_info: Dict[str, Any]) -> bool:
        """
        Send bot startup notification
        
        Args:
            config_info: Configuration information
            
        Returns:
            bool: True if sent successfully
        """
        try:
            symbols = config_info.get('symbols', [])
            timeframe = config_info.get('timeframe', 'Unknown')
            
            message = f"""
🚀 <b>TRADING BOT STARTED</b> 🚀

📊 <b>Monitoring Symbols:</b>
{chr(10).join([f"• {symbol}" for symbol in symbols])}

⏱️ <b>Timeframe:</b> {timeframe}
🔄 <b>Update Interval:</b> {config_info.get('update_interval', 'Unknown')} seconds

<i>Bot is now monitoring markets and will send signals when conditions are met.</i>

<b>⚠️ Risk Warning:</b> Always use proper risk management!
            """.strip()
            
            return await self.send_message(message)
            
        except Exception as e:
            logger.error(f"Error sending startup message: {e}")
            return False
    
    async def test_connection(self) -> bool:
        """
        Test Telegram bot connection
        
        Returns:
            bool: True if connection is working
        """
        try:
            me = await self.bot.get_me()
            logger.info(f"Telegram bot connected: @{me.username}")
            
            test_message = f"🤖 <b>Bot Connection Test</b>\n\nBot is working correctly!\n<i>Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</i>"
            return await self.send_message(test_message)
            
        except Exception as e:
            logger.error(f"Error testing Telegram connection: {e}")
            return False


class TelegramManager:
    """Manages Telegram notifications asynchronously"""
    
    def __init__(self, notifier: TelegramNotifier):
        self.notifier = notifier
        self.message_queue = asyncio.Queue()
        self.running = False
        self.task = None
    
    async def start(self):
        """Start the Telegram manager"""
        if not self.running:
            self.running = True
            self.task = asyncio.create_task(self._process_queue())
            logger.info("Telegram manager started")
    
    async def stop(self):
        """Stop the Telegram manager"""
        self.running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        logger.info("Telegram manager stopped")
    
    async def _process_queue(self):
        """Process message queue"""
        while self.running:
            try:
                # Wait for messages with timeout
                message_data = await asyncio.wait_for(
                    self.message_queue.get(), timeout=1.0
                )
                
                # Process the message
                message_type = message_data.get('type')
                
                if message_type == 'signal':
                    await self.notifier.send_trading_signal(
                        message_data['signal'], 
                        message_data['symbol']
                    )
                elif message_type == 'status':
                    await self.notifier.send_bot_status(message_data['status'])
                elif message_type == 'error':
                    await self.notifier.send_error_alert(
                        message_data['error'],
                        message_data.get('context')
                    )
                elif message_type == 'summary':
                    await self.notifier.send_market_summary(message_data['data'])
                
                # Mark task as done
                self.message_queue.task_done()
                
            except asyncio.TimeoutError:
                # No messages in queue, continue
                continue
            except Exception as e:
                logger.error(f"Error processing Telegram queue: {e}")
    
    def queue_signal(self, signal: Dict[str, Any], symbol: str):
        """Queue a trading signal for sending"""
        self.message_queue.put_nowait({
            'type': 'signal',
            'signal': signal,
            'symbol': symbol
        })
    
    def queue_status(self, status: Dict[str, Any]):
        """Queue a status update for sending"""
        self.message_queue.put_nowait({
            'type': 'status',
            'status': status
        })
    
    def queue_error(self, error_message: str, context: str = None):
        """Queue an error alert for sending"""
        self.message_queue.put_nowait({
            'type': 'error',
            'error': error_message,
            'context': context
        })
    
    def queue_summary(self, market_data: Dict[str, Any]):
        """Queue a market summary for sending"""
        self.message_queue.put_nowait({
            'type': 'summary',
            'data': market_data
        })
