"""
Setup Script for Trading Signal Bot
Handles installation, configuration, and initial setup
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import pkg_resources
from typing import List, Dict


class BotInstaller:
    """Handles bot installation and setup"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.venv_path = self.project_root / "venv"
        self.config_file = self.project_root / ".env"
        self.required_packages = self._load_requirements()
    
    def _load_requirements(self) -> List[str]:
        """Load requirements from requirements.txt"""
        req_file = self.project_root / "requirements.txt"
        if req_file.exists():
            return req_file.read_text().strip().split('\n')
        return []
    
    def check_python_version(self) -> bool:
        """Check if Python version is compatible"""
        version = sys.version_info
        if version.major >= 3 and version.minor >= 8:
            print(f"✓ Python {version.major}.{version.minor}.{version.micro} is compatible")
            return True
        else:
            print(f"✗ Python {version.major}.{version.minor}.{version.micro} is not supported. Minimum required: Python 3.8")
            return False
    
    def create_virtual_environment(self) -> bool:
        """Create virtual environment"""
        try:
            print("Creating virtual environment...")
            subprocess.run([sys.executable, "-m", "venv", str(self.venv_path)], 
                         check=True, capture_output=True)
            print("✓ Virtual environment created successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to create virtual environment: {e}")
            return False
    
    def get_pip_path(self) -> str:
        """Get pip executable path for the virtual environment"""
        if os.name == 'nt':  # Windows
            return str(self.venv_path / "Scripts" / "pip.exe")
        else:  # Unix-like
            return str(self.venv_path / "bin" / "pip")
    
    def get_python_path(self) -> str:
        """Get Python executable path for the virtual environment"""
        if os.name == 'nt':  # Windows
            return str(self.venv_path / "Scripts" / "python.exe")
        else:  # Unix-like
            return str(self.venv_path / "bin" / "python")
    
    def install_packages(self) -> bool:
        """Install required packages"""
        try:
            pip_path = self.get_pip_path()
            
            # Upgrade pip first
            print("Upgrading pip...")
            subprocess.run([pip_path, "install", "--upgrade", "pip"], 
                         check=True, capture_output=True)
            
            # Install packages
            print("Installing required packages...")
            for package in self.required_packages:
                if package.strip():
                    print(f"Installing {package}...")
                    subprocess.run([pip_path, "install", package], 
                                 check=True, capture_output=True)
            
            print("✓ All packages installed successfully")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to install packages: {e}")
            return False
    
    def create_config_file(self) -> bool:
        """Create configuration file from template"""
        try:
            template_file = self.project_root / "config.env"
            
            if not template_file.exists():
                print("✗ Configuration template not found")
                return False
            
            if self.config_file.exists():
                response = input(f"{self.config_file} already exists. Overwrite? (y/N): ")
                if response.lower() != 'y':
                    print("Configuration file not modified")
                    return True
            
            # Copy template to .env
            shutil.copy2(template_file, self.config_file)
            print(f"✓ Configuration file created: {self.config_file}")
            print("⚠️  Please edit .env file with your actual configuration values")
            return True
            
        except Exception as e:
            print(f"✗ Failed to create configuration file: {e}")
            return False
    
    def validate_installation(self) -> bool:
        """Validate installation by importing modules"""
        try:
            python_path = self.get_python_path()
            
            # Test imports
            test_script = '''
import pandas
import numpy
import yfinance
import ccxt
import requests
import telegram
import asyncio
import dotenv
print("All modules imported successfully")
'''
            
            result = subprocess.run([python_path, "-c", test_script], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✓ Installation validation successful")
                return True
            else:
                print(f"✗ Installation validation failed: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"✗ Installation validation error: {e}")
            return False
    
    def create_run_script(self) -> bool:
        """Create platform-specific run scripts"""
        try:
            python_path = self.get_python_path()
            
            if os.name == 'nt':  # Windows
                # Create .bat file
                bat_content = f'''@echo off
echo Starting Trading Signal Bot...
"{python_path}" trading_bot.py
pause
'''
                bat_file = self.project_root / "run_bot.bat"
                bat_file.write_text(bat_content)
                print(f"✓ Windows run script created: {bat_file}")
            
            else:  # Unix-like
                # Create .sh file
                sh_content = f'''#!/bin/bash
echo "Starting Trading Signal Bot..."
"{python_path}" trading_bot.py
'''
                sh_file = self.project_root / "run_bot.sh"
                sh_file.write_text(sh_content)
                sh_file.chmod(0o755)  # Make executable
                print(f"✓ Unix run script created: {sh_file}")
            
            return True
            
        except Exception as e:
            print(f"✗ Failed to create run script: {e}")
            return False
    
    def install(self) -> bool:
        """Run complete installation process"""
        print("=== Trading Signal Bot Setup ===\n")
        
        # Check Python version
        if not self.check_python_version():
            return False
        
        # Create virtual environment
        if not self.venv_path.exists():
            if not self.create_virtual_environment():
                return False
        else:
            print("✓ Virtual environment already exists")
        
        # Install packages
        if not self.install_packages():
            return False
        
        # Create configuration file
        if not self.create_config_file():
            return False
        
        # Validate installation
        if not self.validate_installation():
            return False
        
        # Create run scripts
        if not self.create_run_script():
            return False
        
        print("\n=== Setup Complete ===")
        print("Next steps:")
        print("1. Edit .env file with your configuration")
        print("2. Set up Telegram bot token and chat ID")
        print("3. Configure trading symbols and parameters")
        if os.name == 'nt':
            print("4. Run the bot using run_bot.bat")
        else:
            print("4. Run the bot using ./run_bot.sh")
        print("\nFor help with configuration, see README.md")
        
        return True


class ConfigHelper:
    """Helper for configuration setup"""
    
    def __init__(self, config_file: Path):
        self.config_file = config_file
    
    def interactive_setup(self):
        """Interactive configuration setup"""
        print("\n=== Interactive Configuration Setup ===")
        print("This will help you configure the trading bot.")
        print("Press Enter to skip optional fields.\n")
        
        config = {}
        
        # Telegram settings
        print("1. Telegram Configuration:")
        config['TELEGRAM_BOT_TOKEN'] = input("Enter Telegram Bot Token: ").strip()
        config['TELEGRAM_CHAT_ID'] = input("Enter Telegram Chat ID: ").strip()
        
        # Trading symbols
        print("\n2. Trading Symbols:")
        crypto_default = "BTCUSDT,ETHUSDT,ADAUSDT"
        crypto_symbols = input(f"Crypto symbols ({crypto_default}): ").strip() or crypto_default
        config['TRADING_SYMBOLS'] = crypto_symbols
        
        stock_default = "AAPL,TSLA,NVDA"
        stock_symbols = input(f"Stock symbols ({stock_default}): ").strip() or stock_default
        config['STOCK_SYMBOLS'] = stock_symbols
        
        # Timeframe
        print("\n3. Trading Settings:")
        timeframe = input("Timeframe (5m): ").strip() or "5m"
        config['TIMEFRAME'] = timeframe
        
        update_interval = input("Update interval in seconds (300): ").strip() or "300"
        config['UPDATE_INTERVAL'] = update_interval
        
        # Risk management
        risk_pct = input("Risk percentage per trade (0.02): ").strip() or "0.02"
        config['RISK_PERCENTAGE'] = risk_pct
        
        # Optional API keys
        print("\n4. Optional API Keys (press Enter to skip):")
        binance_key = input("Binance API Key: ").strip()
        if binance_key:
            config['BINANCE_API_KEY'] = binance_key
            config['BINANCE_SECRET_KEY'] = input("Binance Secret Key: ").strip()
        
        # Write configuration
        self.write_config(config)
        print(f"\n✓ Configuration saved to {self.config_file}")
    
    def write_config(self, config: Dict[str, str]):
        """Write configuration to file"""
        lines = [
            "# Trading Bot Configuration",
            "# Generated by setup script\n",
            "# Telegram Bot Settings",
            f"TELEGRAM_BOT_TOKEN={config.get('TELEGRAM_BOT_TOKEN', '')}",
            f"TELEGRAM_CHAT_ID={config.get('TELEGRAM_CHAT_ID', '')}\n",
            "# Trading Settings",
            f"TRADING_SYMBOLS={config.get('TRADING_SYMBOLS', '')}",
            f"STOCK_SYMBOLS={config.get('STOCK_SYMBOLS', '')}",
            f"TIMEFRAME={config.get('TIMEFRAME', '5m')}",
            f"UPDATE_INTERVAL={config.get('UPDATE_INTERVAL', '300')}",
            f"RISK_PERCENTAGE={config.get('RISK_PERCENTAGE', '0.02')}\n",
            "# Technical Indicator Settings",
            "RSI_PERIOD=14",
            "RSI_OVERSOLD=30",
            "RSI_OVERBOUGHT=70",
            "EMA_FAST=9",
            "EMA_SLOW=21",
            "SUPERTREND_PERIOD=10",
            "SUPERTREND_MULTIPLIER=3.0\n",
            "# Optional API Keys",
            f"BINANCE_API_KEY={config.get('BINANCE_API_KEY', '')}",
            f"BINANCE_SECRET_KEY={config.get('BINANCE_SECRET_KEY', '')}\n",
            "# Logging Settings",
            "LOG_LEVEL=INFO",
            "LOG_FILE=trading_bot.log\n"
        ]
        
        self.config_file.write_text('\n'.join(lines))


def main():
    """Main setup function"""
    installer = BotInstaller()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--config":
        # Interactive configuration only
        config_helper = ConfigHelper(installer.config_file)
        config_helper.interactive_setup()
        return
    
    # Full installation
    success = installer.install()
    
    if success:
        # Ask for interactive configuration
        response = input("\nWould you like to run interactive configuration? (y/N): ")
        if response.lower() == 'y':
            config_helper = ConfigHelper(installer.config_file)
            config_helper.interactive_setup()
    else:
        print("Setup failed. Please check the errors above and try again.")
        sys.exit(1)


if __name__ == "__main__":
    main()
