@echo off
echo =====================================
echo  Trading Signal Bot - Starting...
echo =====================================
echo.
echo NOTE: In PowerShell, use: .\run_bot.bat
echo       In Command Prompt, use: run_bot.bat
echo.

REM Check if .env file exists and has been configured
if not exist ".env" (
    echo ERROR: .env file not found!
    echo Please copy config.env to .env and configure it first.
    echo.
    pause
    exit /b 1
)

REM Check if Telegram credentials are configured
findstr /c:"your_telegram_bot_token_here" .env >nul
if %errorlevel%==0 (
    echo WARNING: Telegram bot token not configured!
    echo Please edit .env file and set your actual Telegram bot token and chat ID.
    echo.
    echo To get a Telegram bot token:
    echo 1. Message @BotFather on Telegram
    echo 2. Send /newbot command
    echo 3. Follow the instructions
    echo.
    pause
    exit /b 1
)

echo Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found or not in PATH!
    echo Please install Python and add it to your PATH.
    echo.
    pause
    exit /b 1
)

echo Python found. Starting Trading Bot...
echo Press Ctrl+C to stop the bot
echo.

REM Try to start the bot with retry on network errors
:RETRY
python trading_bot.py
if %errorlevel%==1 (
    echo.
    echo Bot stopped with error. Checking if it's a network issue...
    timeout /t 5 /nobreak >nul
    set /p retry="Retry connection? (Y/N): "
    if /i "%retry%"=="Y" goto RETRY
)

echo.
echo Bot stopped.
echo Thank you for using Trading Signal Bot!
pause
