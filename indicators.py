"""
Technical Indicators Module
Implements RSI, EMA, SuperTrend, and other trading indicators
"""

import pandas as pd
import numpy as np
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class TechnicalIndicators:
    """Class containing all technical indicator calculations"""
    
    @staticmethod
    def rsi(data: pd.Series, period: int = 14) -> pd.Series:
        """
        Calculate Relative Strength Index (RSI)
        
        Formula:
        RSI = 100 - (100 / (1 + RS))
        RS = Average Gain / Average Loss
        
        Args:
            data: Price data (typically close prices)
            period: Lookback period (default 14)
            
        Returns:
            pd.Series: RSI values
        """
        try:
            delta = data.diff()
            gain = delta.where(delta > 0, 0)
            loss = -delta.where(delta < 0, 0)
            
            # Calculate exponential moving averages
            avg_gain = gain.ewm(span=period, adjust=False).mean()
            avg_loss = loss.ewm(span=period, adjust=False).mean()
            
            # Avoid division by zero
            rs = avg_gain / avg_loss.replace(0, np.nan)
            rsi = 100 - (100 / (1 + rs))
            
            return rsi.fillna(50)  # Fill NaN values with neutral RSI
            
        except Exception as e:
            logger.error(f"Error calculating RSI: {e}")
            return pd.Series(index=data.index, data=50)  # Return neutral RSI on error
    
    @staticmethod
    def ema(data: pd.Series, period: int) -> pd.Series:
        """
        Calculate Exponential Moving Average (EMA)
        
        Formula:
        EMA_today = (Value_today * (2 / (period + 1))) + (EMA_yesterday * (1 - (2 / (period + 1))))
        
        Args:
            data: Price data
            period: EMA period
            
        Returns:
            pd.Series: EMA values
        """
        try:
            return data.ewm(span=period, adjust=False).mean()
        except Exception as e:
            logger.error(f"Error calculating EMA: {e}")
            return data.rolling(window=period).mean()  # Fallback to SMA
    
    @staticmethod
    def supertrend(high: pd.Series, low: pd.Series, close: pd.Series, 
                   period: int = 10, multiplier: float = 3.0) -> Tuple[pd.Series, pd.Series]:
        """
        Calculate SuperTrend indicator
        
        Formula:
        HL2 = (High + Low) / 2
        ATR = Average True Range
        Basic Upper Band = HL2 + (multiplier * ATR)
        Basic Lower Band = HL2 - (multiplier * ATR)
        
        Args:
            high: High prices
            low: Low prices
            close: Close prices
            period: ATR period (default 10)
            multiplier: ATR multiplier (default 3.0)
            
        Returns:
            Tuple[pd.Series, pd.Series]: (SuperTrend values, Trend direction)
        """
        try:
            # Calculate True Range
            tr1 = high - low
            tr2 = abs(high - close.shift(1))
            tr3 = abs(low - close.shift(1))
            tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
            
            # Calculate ATR
            atr = tr.rolling(window=period).mean()
            
            # Calculate basic bands
            hl2 = (high + low) / 2
            upper_band = hl2 + (multiplier * atr)
            lower_band = hl2 - (multiplier * atr)
            
            # Initialize SuperTrend
            supertrend = pd.Series(index=close.index, dtype=float)
            trend = pd.Series(index=close.index, dtype=int)
            
            # Calculate SuperTrend
            for i in range(len(close)):
                if i == 0:
                    supertrend.iloc[i] = upper_band.iloc[i]
                    trend.iloc[i] = 1
                else:
                    # Upper band calculation
                    if upper_band.iloc[i] < supertrend.iloc[i-1] or close.iloc[i-1] > supertrend.iloc[i-1]:
                        final_upper_band = upper_band.iloc[i]
                    else:
                        final_upper_band = supertrend.iloc[i-1]
                    
                    # Lower band calculation
                    if lower_band.iloc[i] > supertrend.iloc[i-1] or close.iloc[i-1] < supertrend.iloc[i-1]:
                        final_lower_band = lower_band.iloc[i]
                    else:
                        final_lower_band = supertrend.iloc[i-1]
                    
                    # Determine trend
                    if close.iloc[i] <= final_lower_band:
                        supertrend.iloc[i] = final_lower_band
                        trend.iloc[i] = -1
                    elif close.iloc[i] >= final_upper_band:
                        supertrend.iloc[i] = final_upper_band
                        trend.iloc[i] = 1
                    else:
                        supertrend.iloc[i] = supertrend.iloc[i-1]
                        trend.iloc[i] = trend.iloc[i-1]
            
            return supertrend, trend
            
        except Exception as e:
            logger.error(f"Error calculating SuperTrend: {e}")
            # Return neutral values on error
            neutral_st = pd.Series(index=close.index, data=close.mean())
            neutral_trend = pd.Series(index=close.index, data=0)
            return neutral_st, neutral_trend
    
    @staticmethod
    def atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        """
        Calculate Average True Range (ATR)
        
        Args:
            high: High prices
            low: Low prices
            close: Close prices
            period: ATR period
            
        Returns:
            pd.Series: ATR values
        """
        try:
            tr1 = high - low
            tr2 = abs(high - close.shift(1))
            tr3 = abs(low - close.shift(1))
            tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
            return tr.rolling(window=period).mean()
        except Exception as e:
            logger.error(f"Error calculating ATR: {e}")
            return pd.Series(index=high.index, data=0)


class SignalGenerator:
    """Generate trading signals based on technical indicators"""
    
    def __init__(self, rsi_oversold: float = 30, rsi_overbought: float = 70):
        self.rsi_oversold = rsi_oversold
        self.rsi_overbought = rsi_overbought
        self.indicators = TechnicalIndicators()
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate buy/sell signals based on multiple indicators
        
        Signal Logic:
        BUY: 9 EMA > 21 EMA AND SuperTrend is bullish AND RSI > oversold
        SELL: 9 EMA < 21 EMA AND SuperTrend is bearish AND RSI < overbought
        
        Args:
            data: OHLCV data with columns ['open', 'high', 'low', 'close', 'volume']
            
        Returns:
            pd.DataFrame: Data with signals and indicators
        """
        try:
            df = data.copy()
            
            # Calculate indicators
            df['rsi'] = self.indicators.rsi(df['close'])
            df['ema_9'] = self.indicators.ema(df['close'], 9)
            df['ema_21'] = self.indicators.ema(df['close'], 21)
            df['supertrend'], df['st_trend'] = self.indicators.supertrend(
                df['high'], df['low'], df['close']
            )
            
            # Generate signals
            df['signal'] = 0
            
            # Buy conditions
            buy_condition = (
                (df['ema_9'] > df['ema_21']) &  # EMA crossover bullish
                (df['st_trend'] == 1) &          # SuperTrend bullish
                (df['rsi'] > self.rsi_oversold) & # RSI above oversold
                (df['rsi'] < self.rsi_overbought) # RSI below overbought (not overextended)
            )
            
            # Sell conditions
            sell_condition = (
                (df['ema_9'] < df['ema_21']) &   # EMA crossover bearish
                (df['st_trend'] == -1) &         # SuperTrend bearish
                (df['rsi'] < self.rsi_overbought) & # RSI below overbought
                (df['rsi'] > self.rsi_oversold)   # RSI above oversold (not oversold)
            )
            
            df.loc[buy_condition, 'signal'] = 1   # Buy signal
            df.loc[sell_condition, 'signal'] = -1  # Sell signal
            
            # Detect signal changes (new signals only)
            df['signal_change'] = df['signal'].diff().fillna(0)
            df['new_buy'] = (df['signal_change'] == 1) | (df['signal_change'] == 2)
            df['new_sell'] = (df['signal_change'] == -1) | (df['signal_change'] == -2)
            
            return df
            
        except Exception as e:
            logger.error(f"Error generating signals: {e}")
            return data
    
    def get_latest_signal(self, data: pd.DataFrame) -> Optional[dict]:
        """
        Get the latest trading signal
        
        Args:
            data: DataFrame with signals
            
        Returns:
            dict: Latest signal information or None
        """
        try:
            latest = data.iloc[-1]
            
            if latest['new_buy']:
                return {
                    'type': 'BUY',
                    'price': latest['close'],
                    'rsi': latest['rsi'],
                    'ema_9': latest['ema_9'],
                    'ema_21': latest['ema_21'],
                    'supertrend': latest['supertrend'],
                    'trend': 'BULLISH' if latest['st_trend'] == 1 else 'BEARISH',
                    'timestamp': latest.name
                }
            elif latest['new_sell']:
                return {
                    'type': 'SELL',
                    'price': latest['close'],
                    'rsi': latest['rsi'],
                    'ema_9': latest['ema_9'],
                    'ema_21': latest['ema_21'],
                    'supertrend': latest['supertrend'],
                    'trend': 'BULLISH' if latest['st_trend'] == 1 else 'BEARISH',
                    'timestamp': latest.name
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting latest signal: {e}")
            return None
