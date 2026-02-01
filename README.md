# 📈 Z-Score Arbitrage Monitor - Complete Documentation

## 📋 Table of Contents
1. [Overview](#-overview)
2. [Features](#-features)
3. [Project Structure](#-project-structure)
4. [Installation](#-installation)
5. [Configuration](#-configuration)
6. [Usage](#-usage)
7. [How It Works](#-how-it-works)
8. [Signal Detection](#-signal-detection)
9. [Performance Optimization](#-performance-optimization)
10. [Troubleshooting](#-troubleshooting)
11. [FAQs](#-faqs)
12. [Disclaimer](#-disclaimer)

## 🎯 Overview

**Z-Score Arbitrage Monitor** is a real-time statistical arbitrage detection system that identifies price discrepancies across multiple cryptocurrency exchanges. Using rolling Z-score analysis, the bot detects statistically significant deviations from mean price relationships, signaling profitable arbitrage opportunities.

### Key Capabilities:
- **Real-time monitoring** of BTC/USDT, ETH/USDT, SOL/USDT across Binance, Kraken, Coinbase
- **Statistical analysis** using rolling Z-scores with configurable thresholds
- **Multi-channel alerts** via console, email, Telegram, Discord
- **Modular architecture** for easy customization and extension

## ✨ Features

### 📊 **Core Features**
- **Multi-exchange support**: Binance, Kraken, Coinbase (easily extensible)
- **Real-time price feeds**: REST API integration via CCXT library
- **Rolling statistics**: Mean, standard deviation, and Z-score calculations
- **Configurable thresholds**: Adjustable Z-score and spread parameters
- **Signal cooldown**: Prevents signal spam for same opportunity
- **Data persistence**: Optional PostgreSQL storage for signals

### 🔔 **Alert System**
- **Console alerts**: Real-time colored output with signal details
- **Email notifications**: SMTP integration for email alerts
- **Telegram bot**: Instant messaging via Telegram Bot API
- **Discord webhooks**: Channel notifications via Discord webhooks

### 📈 **Advanced Analytics**
- **Dynamic window sizing**: Configurable rolling window (20-1000 points)
- **Spread percentage calculation**: Both absolute and relative spreads
- **Directional signals**: BUY/SELL recommendations with specific exchanges
- **Historical analysis**: Price and spread trend visualization

## 📁 Project Structure

```
Z-Score-Arbitrage-Monitor/
│
├── 📄 main.py                    # Main entry point - runs the arbitrage bot
├── 📄 config.py                  # Configuration settings and parameters
├── 📄 data_feed.py               # Exchange data collection and price feeds
├── 📄 stats_engine.py            # Statistical calculations and Z-score analysis
├── 📄 signal_manager.py          # Signal generation and threshold logic
├── 📄 alert_system.py            # Multi-channel alert delivery system
├── 📄 storage.py                 # Database storage (optional)
├── 📄 requirements.txt           # Python dependencies
├── 📄 README.md                  # This documentation file
│
├── 🗂️ run.bat                    # Windows launcher script
├── 🗂️ run_streamlit.bat          # Streamlit interface launcher
├── 🗂️ install_deps.ps1           # PowerShell dependency installer
│
└── 📁 test_files/               # Testing and debugging scripts
    ├── test_bot_simple.py       # Quick bot functionality test
    ├── test_imports.py          # Module import verification
    └── debug_config.py          # Configuration debug tool
```

## 🚀 Installation

### **Prerequisites**
- Python 3.8 or higher
- Windows, macOS, or Linux
- Internet connection for exchange API access
- (Optional) PostgreSQL database for signal storage

### **Step-by-Step Setup**

```bash
# 1. Clone or extract the project
# 2. Navigate to project directory
cd Z-Score-Arbitrage-Monitor

# 3. Create virtual environment (recommended)
python -m venv venv

# 4. Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 5. Install dependencies
pip install -r requirements.txt
```

### **Quick Windows Setup**
```powershell
# Run the automated installer
.\install_deps.ps1
```

### **Dependencies**
```txt
ccxt>=4.0.0           # Cryptocurrency exchange API library
numpy>=1.24.0         # Numerical computations
pandas>=2.0.0         # Data analysis and manipulation
requests>=2.31.0      # HTTP requests for APIs
# Optional:
psycopg2-binary>=2.9.0  # PostgreSQL database connector
```

## ⚙️ Configuration

### **Main Configuration File (`config.py`)**

```python
# Exchange and Asset Settings
TARGET_EXCHANGES = [
    "binance",      # Binance exchange
    "kraken",       # Kraken exchange  
    "coinbase",     # Coinbase exchange (formerly coinbasepro)
]

TARGET_PAIRS = [
    "BTC/USDT",     # Bitcoin vs Tether
    "ETH/USDT",     # Ethereum vs Tether  
    "SOL/USDT",     # Solana vs Tether
]

# Signal Detection Thresholds
Z_SCORE_THRESHOLD = 1.5      # |Z| >= 1.5 triggers signal
MIN_SPREAD_PCT = 0.001       # Minimum 0.1% spread required

# Statistical Parameters
ROLLING_WINDOW_SIZE = 50     # Data points for rolling calculations
SIGNAL_COOLDOWN = 300        # 5 minutes cooldown between signals

# Alert System (Enable as needed)
ALERT_EMAIL_ENABLED = False
ALERT_TELEGRAM_ENABLED = False  
ALERT_DISCORD_ENABLED = False

# Database (Optional)
USE_DATABASE = False
DATABASE_URI = "postgresql://user:password@localhost:5432/arbitrage_db"
```

### **Threshold Recommendations**

| Purpose | Z-Score | Min Spread | Window Size |
|---------|---------|------------|-------------|
| **Testing** | 1.0-1.5 | 0.05-0.1% | 20-30 |
| **Conservative** | 2.0-2.5 | 0.2-0.3% | 100-200 |
| **Aggressive** | 1.5-2.0 | 0.1-0.15% | 50-100 |

## 🏃 Usage

### **Basic Operation**

```bash
# Start the arbitrage bot
python main.py

# Or use the Windows batch file
run.bat
```

### **Expected Output**
```
Starting Cross-Exchange Arbitrage Signal System...
Successfully initialized binance
Successfully initialized kraken

[DEBUG] Fetched binance BTC/USDT: bid=50000, ask=50001, mid=50000.5
[DEBUG] Checking binance vs kraken, pair=BTC/USDT, spread=$-0.50, z_score=-0.2

🚨🚨🚨 ARBITRAGE SIGNAL DETECTED! 🚨🚨🚨
💰 Pair: BTC/USDT
📊 Z-Score: -2.47
📈 Spread: $-4.47 (-0.186%)
🎯 Direction: BUY BINANCE, SELL KRAKEN
💱 BINANCE: $2396.03
💱 KRAKEN: $2400.51
```

### **Monitoring Dashboard**
```bash
# Launch Streamlit interface (optional)
streamlit run app.py
# or
run_streamlit.bat
```

## 🔧 How It Works

### **Data Flow Architecture**
```
Exchange APIs (Binance, Kraken, Coinbase)
        ↓
    Data Feed Layer (data_feed.py)
        ↓
  Price Collection & Normalization
        ↓
  Statistical Engine (stats_engine.py)
        ↓
  Spread Calculation → Z-Score Analysis
        ↓
  Signal Manager (signal_manager.py)
        ↓
  Threshold Check → Cooldown Check
        ↓
  Alert System (alert_system.py)
        ↓
  Console / Email / Telegram / Discord
```

### **Key Algorithms**

#### **1. Spread Calculation**
```python
spread = price_exchange_a - price_exchange_b
spread_percentage = (spread / average_price) * 100
```

#### **2. Z-Score Calculation**
```python
# For each exchange pair and trading pair:
rolling_spreads = [spread₁, spread₂, ..., spreadₙ]
mean = average(rolling_spreads)
std_dev = standard_deviation(rolling_spreads)
current_z_score = (current_spread - mean) / std_dev
```

#### **3. Signal Logic**
```python
if abs(z_score) >= Z_SCORE_THRESHOLD and abs(spread_percentage) >= MIN_SPREAD_PCT:
    if z_score > 0:
        # Price_A significantly higher than Price_B
        signal = "SELL Exchange_A, BUY Exchange_B"
    else:
        # Price_B significantly higher than Price_A  
        signal = "BUY Exchange_A, SELL Exchange_B"
```

## 🎯 Signal Detection

### **Understanding Z-Scores**
- **Z-Score = 0**: Price difference is exactly at historical average
- **|Z-Score| = 1**: Price difference is 1 standard deviation from mean
- **|Z-Score| = 2**: Price difference is 2 standard deviations from mean (significant)
- **|Z-Score| ≥ 1.5**: Recommended threshold for arbitrage signals

### **Practical Example**
```
Exchange A (Binance): BTC/USDT = $50,000
Exchange B (Kraken): BTC/USDT = $50,250

Spread = $50,000 - $50,250 = -$250
Average Price = ($50,000 + $50,250) / 2 = $50,125
Spread Percentage = (-250 / 50,125) * 100 = -0.499%

If historical spread mean = -$50 with std dev = $100:
Z-Score = (-250 - (-50)) / 100 = -200 / 100 = -2.0

Signal: |Z-Score| = 2.0 ≥ 1.5 AND |Spread%| = 0.499% ≥ 0.1%
Action: BUY Binance @ $50,000, SELL Kraken @ $50,250
Potential Profit: 0.499% (minus fees)
```

## ⚡ Performance Optimization

### **For Faster Testing**
```python
# In config.py:
ROLLING_WINDOW_SIZE = 20      # Faster convergence
Z_SCORE_THRESHOLD = 1.0       # More sensitive
MIN_SPREAD_PCT = 0.0005       # Lower spread requirement
SIGNAL_COOLDOWN = 60          # 1 minute cooldown
```

### **For Production Trading**
```python
# In config.py:  
ROLLING_WINDOW_SIZE = 100     # More stable statistics
Z_SCORE_THRESHOLD = 2.0       # Fewer, higher-quality signals
MIN_SPREAD_PCT = 0.002        # Account for trading fees (0.2%)
SIGNAL_COOLDOWN = 300         # 5 minute cooldown
```

### **Exchange Selection Tips**
1. **High liquidity exchanges** (Binance, Coinbase) for accurate pricing
2. **Multiple exchanges** increase arbitrage opportunities
3. **Regional exchanges** may have larger price discrepancies
4. **Check API limits** to avoid rate limiting

## 🐛 Troubleshooting

### **Common Issues & Solutions**

#### **1. "Python not found" error**
```powershell
# Use py command instead
py main.py

# Or fix Windows alias:
# Settings → Apps → App execution aliases → Turn off Python
```

#### **2. "Module not found" errors**
```powershell
# Install missing dependencies
pip install ccxt numpy pandas requests

# Or install all at once
pip install -r requirements.txt
```

#### **3. "Exchange initialization failed"**
```python
# In config.py, try fewer exchanges:
TARGET_EXCHANGES = ["binance", "kraken"]  # Most reliable
```

#### **4. "No signals detected"**
```python
# Lower thresholds in config.py:
Z_SCORE_THRESHOLD = 1.0       # More sensitive
MIN_SPREAD_PCT = 0.0005       # Smaller spreads
ROLLING_WINDOW_SIZE = 20      # Faster data collection
```

#### **5. "Too many signals / false positives"**
```python
# Increase thresholds in config.py:
Z_SCORE_THRESHOLD = 2.0       # More strict
MIN_SPREAD_PCT = 0.002        # Larger spreads only
SIGNAL_COOLDOWN = 600         # 10 minute cooldown
```

### **Debug Commands**
```powershell
# Test module imports
python -c "import ccxt, numpy, pandas; print('All imports successful')"

# Test configuration
python -c "from config import TARGET_EXCHANGES; print(f'Exchanges: {TARGET_EXCHANGES}')"

# Quick bot test
python test_bot_simple.py
```

## ❓ FAQs

### **Q1: How much profit can I expect?**
**A:** Typical arbitrage opportunities range from 0.1% to 1.0% profit. After accounting for trading fees (0.1-0.2% per trade), net profits are usually 0.1-0.5%.

### **Q2: Is this risk-free?**
**A:** No arbitrage is completely risk-free. Risks include:
- Exchange downtime during trades
- Price slippage between signal and execution
- Withdrawal limits and delays
- Exchange solvency risk

### **Q3: What capital do I need?**
**A:** Minimum varies by exchange:
- Binance: ~$10 for altcoins, more for BTC/ETH
- Kraken: ~$10 minimum
- Coinbase: ~$2 minimum
**Recommendation:** Start with $100-500 for testing.

### **Q4: How fast do I need to execute?**
**A:** Opportunities typically last seconds to minutes. Automated trading is recommended for consistent profits.

### **Q5: Can I add more exchanges?**
**A:** Yes! CCXT supports 100+ exchanges. Add exchange IDs to `TARGET_EXCHANGES` in `config.py`.

### **Q6: How do I enable Telegram alerts?**
```python
# In config.py:
ALERT_TELEGRAM_ENABLED = True
TELEGRAM_BOT_TOKEN = "your_bot_token_here"
TELEGRAM_CHAT_ID = "your_chat_id_here"
```

## ⚠️ Disclaimer

### **Important Legal & Risk Information**

**THIS SOFTWARE IS FOR EDUCATIONAL PURPOSES ONLY.**

1. **Not Financial Advice**: This bot is a tool for identifying statistical opportunities, not financial advice.
2. **Trading Risks**: Cryptocurrency trading involves substantial risk of loss.
3. **No Guarantees**: Past performance does not guarantee future results.
4. **Testing Required**: Always test with small amounts before deploying significant capital.
5. **Compliance**: Ensure your trading activities comply with local laws and regulations.
6. **Exchange Rules**: Abide by exchange terms of service and API usage limits.
7. **Tax Implications**: Profits may be taxable in your jurisdiction.

### **Recommended Risk Management**
- Start with paper trading or very small amounts
- Implement stop-loss mechanisms
- Diversify across multiple opportunities
- Monitor bot performance regularly
- Keep detailed logs for analysis and tax purposes

## 📚 Resources & Next Steps

### **Learning Resources**
- [CCXT Documentation](https://github.com/ccxt/ccxt) - Exchange API library
- [Statistical Arbitrage Basics](https://www.investopedia.com/terms/s/statisticalarbitrage.asp)
- [Python for Finance](https://www.amazon.com/Python-Finance-Yves-Hilpisch/dp/1492024333)

### **Advanced Features to Implement**
1. **Automated Trading**: Connect to exchange APIs for automatic execution
2. **Risk Management**: Position sizing, stop-loss, portfolio balancing
3. **Backtesting**: Historical data analysis to optimize parameters
4. **Machine Learning**: Predictive models for better signal timing
5. **Multi-timeframe Analysis**: Combine different time windows
6. **Correlation Analysis**: Account for market-wide movements
7. **Fee Optimization**: Smart routing to minimize trading costs

### **Community & Support**
- Report issues on GitHub
- Share configurations and results
- Contribute improvements via pull requests
- Join cryptocurrency trading communities for discussion

---

## 🏁 Getting Started Checklist

- [ ] Install Python 3.8+
- [ ] Install dependencies (`pip install -r requirements.txt`)
- [ ] Configure exchanges in `config.py`
- [ ] Test with `python test_bot_simple.py`
- [ ] Run main bot: `python main.py`
- [ ] Monitor first signals (allow 1-2 minutes for data collection)
- [ ] Adjust thresholds based on observed signals
- [ ] (Optional) Set up Telegram/Discord alerts
- [ ] (Optional) Configure database for signal logging

**Happy arbitrage hunting! Remember to always trade responsibly.** 🚀

---
*Last Updated: January 2024 | Version: 2.0 | License: MIT*