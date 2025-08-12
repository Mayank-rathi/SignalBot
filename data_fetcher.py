"""
Data Fetcher Module
Handles data retrieval from multiple sources (Binance, Yahoo Finance, etc.)
"""

import pandas as pd
import yfinance as yf
import ccxt
import requests
from datetime import datetime, timedelta
import logging
from typing import Optional, Dict, List
import time
from functools import wraps

logger = logging.getLogger(__name__)


def retry_on_failure(max_retries: int = 3, delay: float = 1.0):
    """Decorator for retrying failed operations"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    logger.warning(f"Attempt {attempt + 1} failed for {func.__name__}: {e}")
                    if attempt == max_retries - 1:
                        logger.error(f"All {max_retries} attempts failed for {func.__name__}")
                        raise e
                    time.sleep(delay * (2 ** attempt))  # Exponential backoff
            return None
        return wrapper
    return decorator


class DataFetcher:
    """Unified data fetcher for multiple data sources"""
    
    def __init__(self, binance_api_key: str = None, binance_secret: str = None):
        self.binance_api_key = binance_api_key
        self.binance_secret = binance_secret
        self.binance_client = None
        
        # Initialize Binance client if credentials provided
        if binance_api_key and binance_secret:
            try:
                self.binance_client = ccxt.binance({
                    'apiKey': binance_api_key,
                    'secret': binance_secret,
                    'sandbox': False,  # Set to True for testnet
                    'rateLimit': 1200,  # Respect rate limits
                    'enableRateLimit': True,
                })
                logger.info("Binance client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Binance client: {e}")
    
    @retry_on_failure(max_retries=3)
    def get_crypto_data(self, symbol: str, timeframe: str = '5m', limit: int = 500) -> Optional[pd.DataFrame]:
        """
        Fetch cryptocurrency data from Binance
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            timeframe: Timeframe ('1m', '5m', '15m', '1h', '4h', '1d')
            limit: Number of candles to fetch
            
        Returns:
            pd.DataFrame: OHLCV data or None if failed
        """
        try:
            if not self.binance_client:
                # Fallback to public API if no client
                return self._get_crypto_data_public(symbol, timeframe, limit)
            
            # Use ccxt client
            ohlcv = self.binance_client.fetch_ohlcv(symbol, timeframe, limit=limit)
            
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            # Convert to numeric
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = pd.to_numeric(df[col])
            
            logger.info(f"Successfully fetched {len(df)} candles for {symbol}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching crypto data for {symbol}: {e}")
            return None
    
    @retry_on_failure(max_retries=3)
    def _get_crypto_data_public(self, symbol: str, timeframe: str, limit: int) -> Optional[pd.DataFrame]:
        """Fetch crypto data using public Binance API"""
        try:
            # Map timeframe to Binance format
            timeframe_map = {
                '1m': '1m', '5m': '5m', '15m': '15m', '30m': '30m',
                '1h': '1h', '4h': '4h', '1d': '1d'
            }
            
            interval = timeframe_map.get(timeframe, '5m')
            url = f"https://api.binance.com/api/v3/klines"
            
            params = {
                'symbol': symbol,
                'interval': interval,
                'limit': limit
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            df = pd.DataFrame(data, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
            ])
            
            # Keep only OHLCV data
            df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']].copy()
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            # Convert to numeric
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = pd.to_numeric(df[col])
            
            logger.info(f"Successfully fetched {len(df)} candles for {symbol} (public API)")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching crypto data (public API) for {symbol}: {e}")
            return None
    
    @retry_on_failure(max_retries=3)
    def get_stock_data(self, symbol: str, period: str = '5d', interval: str = '5m') -> Optional[pd.DataFrame]:
        """
        Fetch stock data from Yahoo Finance
        
        Args:
            symbol: Stock symbol (e.g., 'AAPL')
            period: Data period ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y')
            interval: Data interval ('1m', '2m', '5m', '15m', '30m', '60m', '90m', '1h', '1d')
            
        Returns:
            pd.DataFrame: OHLCV data or None if failed
        """
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            
            if df.empty:
                logger.warning(f"No data received for {symbol}")
                return None
            
            # Rename columns to match crypto format
            df.columns = [col.lower() for col in df.columns]
            df.rename(columns={'adj close': 'adj_close'}, inplace=True)
            
            # Keep only OHLCV data
            required_cols = ['open', 'high', 'low', 'close', 'volume']
            df = df[required_cols].copy()
            
            logger.info(f"Successfully fetched {len(df)} candles for {symbol}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching stock data for {symbol}: {e}")
            return None
    
    def get_latest_price(self, symbol: str, asset_type: str = 'crypto') -> Optional[float]:
        """
        Get the latest price for a symbol
        
        Args:
            symbol: Trading symbol
            asset_type: 'crypto' or 'stock'
            
        Returns:
            float: Latest price or None if failed
        """
        try:
            if asset_type == 'crypto':
                if self.binance_client:
                    ticker = self.binance_client.fetch_ticker(symbol)
                    return ticker['last']
                else:
                    # Use public API
                    url = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}"
                    response = requests.get(url, timeout=5)
                    response.raise_for_status()
                    data = response.json()
                    return float(data['price'])
            
            elif asset_type == 'stock':
                ticker = yf.Ticker(symbol)
                info = ticker.fast_info
                return info['last_price']
            
        except Exception as e:
            logger.error(f"Error fetching latest price for {symbol}: {e}")
            return None
    
    def validate_symbol(self, symbol: str, asset_type: str = 'crypto') -> bool:
        """
        Validate if a symbol exists and is tradeable
        
        Args:
            symbol: Trading symbol
            asset_type: 'crypto' or 'stock'
            
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            price = self.get_latest_price(symbol, asset_type)
            return price is not None and price > 0
        except:
            return False
    
    def get_market_status(self) -> Dict[str, bool]:
        """
        Get market status for different asset types
        
        Returns:
            Dict: Market status information
        """
        try:
            # Crypto markets are always open
            crypto_open = True
            
            # Check if stock market is open (simplified - US market hours)
            now = datetime.now()
            # Market open: 9:30 AM - 4:00 PM ET (simplified check)
            market_open_time = now.replace(hour=9, minute=30, second=0, microsecond=0)
            market_close_time = now.replace(hour=16, minute=0, second=0, microsecond=0)
            
            # Check if it's a weekday and within market hours
            stock_open = (
                now.weekday() < 5 and  # Monday = 0, Sunday = 6
                market_open_time <= now <= market_close_time
            )
            
            return {
                'crypto': crypto_open,
                'stock': stock_open,
                'timestamp': now
            }
            
        except Exception as e:
            logger.error(f"Error checking market status: {e}")
            return {'crypto': True, 'stock': False, 'timestamp': datetime.now()}


class DataManager:
    """Manages data fetching and caching for multiple symbols"""
    
    def __init__(self, data_fetcher: DataFetcher):
        self.data_fetcher = data_fetcher
        self.cache = {}
        self.cache_timeout = 300  # 5 minutes
    
    def get_data_for_symbols(self, symbols: List[str], asset_type: str = 'crypto', 
                           timeframe: str = '5m', limit: int = 200) -> Dict[str, pd.DataFrame]:
        """
        Get data for multiple symbols
        
        Args:
            symbols: List of trading symbols
            asset_type: 'crypto' or 'stock'
            timeframe: Timeframe for data
            limit: Number of candles
            
        Returns:
            Dict: Symbol -> DataFrame mapping
        """
        results = {}
        
        for symbol in symbols:
            try:
                # Check cache first
                cache_key = f"{symbol}_{asset_type}_{timeframe}_{limit}"
                if self._is_cache_valid(cache_key):
                    results[symbol] = self.cache[cache_key]['data']
                    continue
                
                # Fetch new data
                if asset_type == 'crypto':
                    data = self.data_fetcher.get_crypto_data(symbol, timeframe, limit)
                else:
                    period = '5d' if timeframe in ['1m', '2m', '5m'] else '1mo'
                    data = self.data_fetcher.get_stock_data(symbol, period, timeframe)
                
                if data is not None and not data.empty:
                    results[symbol] = data
                    # Cache the data
                    self.cache[cache_key] = {
                        'data': data,
                        'timestamp': datetime.now()
                    }
                    logger.info(f"Successfully fetched and cached data for {symbol}")
                else:
                    logger.warning(f"No data available for {symbol}")
                    
            except Exception as e:
                logger.error(f"Error fetching data for {symbol}: {e}")
        
        return results
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached data is still valid"""
        if cache_key not in self.cache:
            return False
        
        cache_time = self.cache[cache_key]['timestamp']
        return (datetime.now() - cache_time).total_seconds() < self.cache_timeout
    
    def clear_cache(self):
        """Clear all cached data"""
        self.cache.clear()
        logger.info("Data cache cleared")
    
    def get_cache_info(self) -> Dict:
        """Get cache statistics"""
        return {
            'cached_items': len(self.cache),
            'cache_keys': list(self.cache.keys()),
            'cache_timeout': self.cache_timeout
        }
