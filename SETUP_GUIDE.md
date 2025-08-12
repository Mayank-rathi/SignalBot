# 🚀 Quick Setup Guide

## Step 1: Telegram Bot Setup

### Create Your Telegram Bot
1. Open Telegram and search for **@BotFather**
2. Send `/start` to BotFather
3. Send `/newbot` command
4. Choose a name for your bot (e.g., "My Trading Signal Bot")
5. Choose a username for your bot (must end in 'bot', e.g., "mytradingbot")
6. **Copy the bot token** you receive (looks like: `1234567890:AABBCCDDEEFFgghhiijjkkllmmnnoopp`)

### Get Your Chat ID
1. Start a conversation with your new bot
2. Send any message to your bot
3. Open this URL in your browser (replace YOUR_BOT_TOKEN): 
   ```
   https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates
   ```
4. Look for `"chat":{"id":YOUR_CHAT_ID` in the response
5. **Copy your chat ID** (it's a number, e.g., `123456789`)

## Step 2: Configure the Bot

1. Open the `.env` file in a text editor
2. Replace `your_telegram_bot_token_here` with your actual bot token
3. Replace `your_chat_id_here` with your actual chat ID
4. Save the file

Example configuration:
```env
TELEGRAM_BOT_TOKEN=1234567890:AABBCCDDEEFFgghhiijjkkllmmnnoopp
TELEGRAM_CHAT_ID=123456789
```

## Step 3: Run the Bot

### Option 1: Use the Batch File (Recommended)
Simply double-click `run_bot.bat`

### Option 2: Command Line
Open Command Prompt in the bot folder and run:
```cmd
python trading_bot.py
```

## Step 4: Verify It's Working

You should see:
1. Console output showing the bot is starting
2. A test message from your bot in Telegram
3. A startup notification with your configured symbols

## ⚠️ Important Notes

- **The bot is for educational purposes only**
- **Never risk more than 1-2% of your trading capital**
- Test with small amounts first
- Monitor the bot's performance regularly

## 🛠️ Customization

You can modify these settings in the `.env` file:

### Trading Symbols
```env
TRADING_SYMBOLS=BTCUSDT,ETHUSDT,ADAUSDT,SOLUSDT,BNBUSDT
STOCK_SYMBOLS=AAPL,TSLA,NVDA,SPY,QQQ
```

### Update Frequency (in seconds)
```env
UPDATE_INTERVAL=300  # 5 minutes
UPDATE_INTERVAL=600  # 10 minutes
UPDATE_INTERVAL=900  # 15 minutes
```

### Risk Management
```env
RISK_PERCENTAGE=0.01  # 1% risk per trade
RISK_PERCENTAGE=0.02  # 2% risk per trade (default)
```

### Technical Indicators
```env
RSI_PERIOD=14          # RSI lookback period
RSI_OVERSOLD=30        # RSI oversold level
RSI_OVERBOUGHT=70      # RSI overbought level
EMA_FAST=9             # Fast EMA period
EMA_SLOW=21            # Slow EMA period
SUPERTREND_PERIOD=10   # SuperTrend ATR period
SUPERTREND_MULTIPLIER=3.0  # SuperTrend multiplier
```

## 📊 Understanding the Signals

### Buy Signal Criteria
✅ 9 EMA crosses above 21 EMA  
✅ SuperTrend is bullish (green)  
✅ RSI is above oversold level (30)  
✅ RSI is not overbought (below 70)  

### Sell Signal Criteria  
✅ 9 EMA crosses below 21 EMA  
✅ SuperTrend is bearish (red)  
✅ RSI is below overbought level (70)  
✅ RSI is not oversold (above 30)  

## 🔧 Troubleshooting

### Bot Not Sending Messages
- Check your bot token and chat ID
- Verify internet connection
- Look at the console output for errors

### No Market Data
- Check symbol names (use BTCUSDT, not BTC/USDT)
- Verify internet connection
- For stocks, ensure market is open

### High CPU Usage
- Increase UPDATE_INTERVAL (make it larger)
- Reduce number of monitored symbols
- Check for errors in the log file

## 📁 Files Explained

- `trading_bot.py` - Main bot application
- `indicators.py` - Technical indicator calculations
- `data_fetcher.py` - Market data retrieval
- `telegram_bot.py` - Telegram integration
- `.env` - Your configuration (keep this private!)
- `trading_bot.log` - Bot activity log
- `run_bot.bat` - Easy Windows launcher

## 🎯 Example Signal Message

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

## 🆘 Need Help?

1. Check the `trading_bot.log` file for detailed error messages
2. Read the full `README.md` for comprehensive documentation
3. Run `python test_bot.py` to validate your setup
4. Ensure all requirements are installed: `pip install -r requirements.txt`

---

**Remember: This is educational software. Always practice proper risk management!**
