# config.py
import os

# Exchange and asset settings
TARGET_EXCHANGES = [
    "binance",
    "kraken",
    "coinbase",  # Fixed: Changed from coinbasepro to coinbase
]

TARGET_PAIRS = [
    "BTC/USDT",
    "ETH/USDT",
    "SOL/USDT",
]

# Z-score and Spread thresholds
Z_SCORE_THRESHOLD = 1.5      # Signals trigger at |Z| >= 1.5
MIN_SPREAD_PCT = 0.001       # 0.1% minimum spread

# Rolling window for calculations
ROLLING_WINDOW_SIZE = 30     # Reduced for faster convergence

# Cooldown period (seconds)
SIGNAL_COOLDOWN = 180        # 3 minutes cooldown

# Alert system settings
ALERT_EMAIL_ENABLED = False
ALERT_TELEGRAM_ENABLED = False
ALERT_DISCORD_ENABLED = False

# Email settings (dummy)
EMAIL_HOST = "smtp.example.com"
EMAIL_PORT = 587
EMAIL_SENDER = "your_email@example.com"
EMAIL_PASSWORD = "your_email_password"

# Telegram settings (dummy)
TELEGRAM_BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
TELEGRAM_CHAT_ID = "YOUR_TELEGRAM_CHAT_ID"

# Discord settings (dummy)
DISCORD_WEBHOOK_URL = "YOUR_DISCORD_WEBHOOK_URL"

# Database settings
USE_DATABASE = False
DATABASE_URI = "postgresql://user:password@localhost:5432/arbitrage_db"