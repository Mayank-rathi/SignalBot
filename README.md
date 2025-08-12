# Trading Signal Bot 🚀

A comprehensive Python-based cryptocurrency and stock trading signal bot with real-time Telegram alerts, advanced technical indicators, and robust risk management.

## ⚠️ **IMPORTANT DISCLAIMER**
This bot is for educational and informational purposes only. **NEVER risk more than 1-2% of your trading capital on any single trade.** Trading involves substantial risk and may result in loss of capital. Always use proper risk management and never trade with money you cannot afford to lose.

## 🚀 Features

### Technical Indicators
- **RSI (Relative Strength Index)** - Momentum oscillator (14-period default)
- **EMA Crossover** - 9 EMA and 21 EMA crossover detection
- **SuperTrend** - Trend-following indicator with customizable parameters
- **Multi-timeframe Analysis** - Support for various timeframes (1m, 5m, 15m, 1h, 4h, 1d)

### Signal Generation
- **Buy Signals**: 9 EMA > 21 EMA + SuperTrend bullish + RSI > oversold level
- **Sell Signals**: 9 EMA < 21 EMA + SuperTrend bearish + RSI confirmation
- **Smart Filtering**: Prevents duplicate signals and spam

### Risk Management
- **Maximum Risk Per Trade**: Configurable (default 2%)
- **Daily Trade Limits**: Prevents overtrading
- **Position Sizing Calculator**: Risk-based position sizing
- **Stop Loss Integration**: Automatic risk calculation

### Multi-Platform Support
- **Cryptocurrencies**: Real-time data from Binance
- **Stocks**: Data from Yahoo Finance
- **Market Hours Detection**: Automatic stock market hours checking
- **Cross-Platform**: Windows, macOS, Linux compatible

### Telegram Integration
- **Real-time Alerts**: Instant signal notifications
- **Rich Formatting**: Beautiful HTML-formatted messages
- **Status Updates**: Periodic bot health reports
- **Error Alerts**: Immediate notification of issues
- **Anti-spam**: Intelligent message filtering

## 📋 Requirements

- **Python 3.8+**
- **Windows** (Primary support, with cross-platform compatibility)
- **Telegram Bot Token** (from @BotFather)
- **Internet Connection** (for market data and Telegram)

## 🛠️ Quick Setup

### 1. Clone or Download
```bash
git clone https://github.com/yourusername/SignalBot.git
cd SignalBot
```

### 2. Run Setup Script
```bash
python setup.py
```

The setup script will:
- ✅ Check Python version compatibility
- ✅ Create virtual environment
- ✅ Install all required packages
- ✅ Create configuration file
- ✅ Generate run scripts
- ✅ Validate installation

### 3. Configure Bot
Edit the `.env` file with your settings:

```env
# Telegram Bot Settings
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here

# Trading Symbols
TRADING_SYMBOLS=BTCUSDT,ETHUSDT,ADAUSDT,SOLUSDT
STOCK_SYMBOLS=AAPL,TSLA,NVDA,SPY

# Bot Settings
TIMEFRAME=5m
UPDATE_INTERVAL=300
RISK_PERCENTAGE=0.02
```

### 4. Run the Bot
**Windows:**
```cmd
run_bot.bat
```

**Unix/Linux/macOS:**
```bash
./run_bot.sh
```

## 🔧 Configuration Guide

### Telegram Setup

1. **Create Bot:**
   - Message @BotFather on Telegram
   - Send `/newbot` command
   - Follow instructions to get your bot token

2. **Get Chat ID:**
   - Start a conversation with your bot
   - Send any message to your bot
   - Visit: `https://api.telegram.org/bot<YourBotToken>/getUpdates`
   - Find your `chat_id` in the response

### Trading Symbols

**Cryptocurrency Symbols (Binance format):**
- BTCUSDT (Bitcoin)
- ETHUSDT (Ethereum)
- ADAUSDT (Cardano)
- SOLUSDT (Solana)
- BNBUSDT (Binance Coin)

**Stock Symbols (Yahoo Finance format):**
- AAPL (Apple)
- TSLA (Tesla)
- NVDA (NVIDIA)
- SPY (S&P 500 ETF)
- QQQ (NASDAQ ETF)

### Technical Indicators Configuration

```env
# RSI Settings
RSI_PERIOD=14
RSI_OVERSOLD=30
RSI_OVERBOUGHT=70

# EMA Settings
EMA_FAST=9
EMA_SLOW=21

# SuperTrend Settings
SUPERTREND_PERIOD=10
SUPERTREND_MULTIPLIER=3.0
```

### Risk Management

```env
# Risk per trade (2% = 0.02)
RISK_PERCENTAGE=0.02

# Update frequency (seconds)
UPDATE_INTERVAL=300
```

## 📊 Signal Logic

### Buy Signal Criteria
1. **EMA Crossover**: 9 EMA crosses above 21 EMA
2. **SuperTrend**: Must be in bullish trend (green)
3. **RSI**: Above oversold level (30) but not overbought

### Sell Signal Criteria
1. **EMA Crossover**: 9 EMA crosses below 21 EMA
2. **SuperTrend**: Must be in bearish trend (red)
3. **RSI**: Below overbought level (70) but not oversold

### Signal Example
```
🟢 BUY SIGNAL 🟢

💰 Symbol: BTCUSDT
💵 Price: $45,234.56
📊 RSI: 52.34
📈 EMA 9: $45,100.23
📈 EMA 21: $44,890.45
🎯 Trend: BULLISH
⏰ Time: 2024-01-15 14:30:25

⚠️ Risk Management: Never risk more than 1-2% of your capital on any single trade!
```

## 🔍 Technical Indicator Details

### RSI (Relative Strength Index)
- **Formula**: RSI = 100 - (100 / (1 + RS))
- **RS**: Average Gain / Average Loss
- **Period**: 14 (configurable)
- **Overbought**: 70 (sell signal consideration)
- **Oversold**: 30 (buy signal consideration)

### EMA (Exponential Moving Average)
- **Formula**: EMA = (Value × (2/(n+1))) + (EMA_prev × (1-(2/(n+1))))
- **Fast EMA**: 9 periods
- **Slow EMA**: 21 periods
- **Signal**: Crossover indicates trend change

### SuperTrend
- **Formula**: Based on Average True Range (ATR)
- **Upper Band**: (H+L)/2 + (Multiplier × ATR)
- **Lower Band**: (H+L)/2 - (Multiplier × ATR)
- **Period**: 10 (configurable)
- **Multiplier**: 3.0 (configurable)

## 🛡️ Risk Management Features

### Built-in Protections
- **Daily Trade Limit**: Maximum 10 signals per day
- **Duplicate Prevention**: No repeated signals within 1 hour
- **Position Sizing**: Risk-based calculation
- **Error Handling**: Comprehensive exception management
- **Logging**: Detailed operation logs

### Position Size Calculator
```python
def calculate_position_size(account_balance, entry_price, stop_loss):
    risk_amount = account_balance * risk_percentage
    price_difference = abs(entry_price - stop_loss)
    position_size = risk_amount / price_difference
    return position_size
```

## 📁 Project Structure

```
SignalBot/
├── trading_bot.py          # Main bot application
├── indicators.py           # Technical indicators
├── data_fetcher.py         # Market data retrieval
├── telegram_bot.py         # Telegram integration
├── setup.py               # Installation script
├── requirements.txt       # Python dependencies
├── config.env            # Configuration template
├── .env                  # Your configuration (created by setup)
├── run_bot.bat          # Windows run script
├── run_bot.sh           # Unix run script
├── trading_bot.log      # Bot logs
├── venv/                # Virtual environment
└── README.md           # This file
```

## 🔄 Bot Lifecycle

### Startup Sequence
1. Load configuration from `.env`
2. Validate settings and credentials
3. Initialize data sources and Telegram
4. Test connections
5. Send startup notification
6. Begin monitoring loop

### Monitoring Loop
1. Fetch market data for all symbols
2. Calculate technical indicators
3. Generate trading signals
4. Apply risk management filters
5. Send Telegram notifications
6. Update statistics and logs
7. Wait for next iteration

### Shutdown
- Graceful handling of interrupts (Ctrl+C)
- Save state and close connections
- Send shutdown notification

## 📱 Telegram Commands

The bot automatically sends:
- **🟢 Buy Signals**: When all bullish criteria are met
- **🔴 Sell Signals**: When all bearish criteria are met
- **📊 Status Updates**: Hourly bot health reports
- **⚠️ Error Alerts**: Immediate issue notifications
- **🚀 Startup Messages**: Bot initialization confirmation

## 🐛 Troubleshooting

### Common Issues

**1. Bot Not Sending Messages**
- Check Telegram bot token and chat ID
- Verify internet connection
- Check bot logs for errors

**2. No Market Data**
- Verify symbol names (BTCUSDT not BTC/USDT)
- Check API rate limits
- Ensure market is open for stocks

**3. Installation Errors**
- Verify Python 3.8+ is installed
- Check internet connection for package downloads
- Run as administrator if permission errors

**4. High CPU Usage**
- Increase UPDATE_INTERVAL in config
- Reduce number of monitored symbols
- Check for infinite loops in logs

### Log Files
Check `trading_bot.log` for detailed information:
```bash
tail -f trading_bot.log  # Unix/Linux
Get-Content trading_bot.log -Wait  # Windows PowerShell
```

## 📈 Performance Tips

### Optimization
- **Update Interval**: 300 seconds (5 minutes) is optimal
- **Symbol Limit**: Monitor 5-10 symbols maximum
- **Timeframe**: 5m or 15m for active trading
- **VPS Hosting**: Consider cloud hosting for 24/7 operation

### Resource Usage
- **CPU**: Low usage (~1-5%)
- **RAM**: ~50-100 MB
- **Network**: ~1-5 MB/hour
- **Storage**: Logs grow ~10 MB/day

## 🔧 Advanced Configuration

### Custom Indicators
Modify `indicators.py` to add custom technical indicators:

```python
def custom_indicator(data, period=20):
    # Your custom indicator logic
    return indicator_values
```

### API Integration
Add your own data sources in `data_fetcher.py`:

```python
def custom_data_source(self, symbol):
    # Your custom data fetching logic
    return ohlcv_data
```

### Alert Customization
Modify message templates in `telegram_bot.py`:

```python
def format_custom_alert(self, data):
    # Your custom message formatting
    return formatted_message
```

## 📜 License

This project is released under the MIT License. See LICENSE file for details.

## ⚖️ Legal Notice

**DISCLAIMER**: This software is provided for educational purposes only. The authors are not responsible for any financial losses incurred from using this bot. Trading carries substantial risk, and past performance does not guarantee future results. Always consult with a financial advisor before making investment decisions.

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

### Development Setup
```bash
python setup.py  # Install dependencies
python -m pytest tests/  # Run tests (if available)
```

## 🆘 Support

**Before asking for help:**
1. Check the logs (`trading_bot.log`)
2. Read this README thoroughly
3. Verify your configuration
4. Test with minimal settings

**Getting Help:**
- Create an issue on GitHub
- Include relevant log excerpts
- Describe your setup and problem
- Provide configuration (remove sensitive data)

## 🔮 Roadmap

### Planned Features
- [ ] Web dashboard for monitoring
- [ ] Backtesting capabilities
- [ ] More technical indicators (MACD, Bollinger Bands)
- [ ] Database storage for historical data
- [ ] Portfolio management features
- [ ] Mobile app integration

### Version History
- **v1.0.0**: Initial release with core functionality
- **v1.1.0**: Added risk management features
- **v1.2.0**: Enhanced Telegram integration
- **v1.3.0**: Multi-timeframe support

---

### To Run In Windowsrun_bot.bat
-   start /B python trading_bot.py
### To Run On Telegrame One Time
- python C:\Users\mayan\OneDrive\Documents\GitHub\SignalBot\trading_bot.py
**Made with ❤️ for the trading community**

Remember: **NEVER RISK MORE THAN YOU CAN AFFORD TO LOSE!**
