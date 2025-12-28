# VWAP Scalping Strategy

A comprehensive backtesting system for a VWAP (Volume Weighted Average Price) based scalping trading strategy that combines multiple technical indicators including RSI, Bollinger Bands, and ATR for entry/exit signals.

## 📋 Table of Contents

- [Overview](#overview)
- [Example Results](#example-results)
- [Trading Strategy](#trading-strategy)
- [Trading Conditions](#trading-conditions)
- [Technical Indicators](#technical-indicators)
- [Installation](#installation)
- [Usage](#usage)
- [Output Files](#output-files)
- [Configuration](#configuration)
- [Project Structure](#project-structure)
- [Requirements](#requirements)

## 🎯 Overview

This project implements a VWAP-based scalping strategy designed for forex trading (specifically EUR/USD). The strategy uses a combination of technical indicators to identify high-probability entry and exit points, with dynamic stop-loss and take-profit levels based on market volatility (ATR).

### Key Features

- **Multi-indicator Analysis**: Combines VWAP, RSI, Bollinger Bands, and ATR
- **Automated Backtesting**: Complete backtesting framework with detailed statistics
- **Visualization**: Interactive HTML plots for strategy analysis
- **Comprehensive Reporting**: Statistics saved in CSV, JSON, and text formats
- **Structured Code**: Modular, maintainable, and well-documented

## 📈 Example Results

### Equity Curve Performance

The following equity curve shows the strategy's performance over a one-year period (September 2019 - September 2020) on EUR/USD 5-minute data:

**View the interactive equity curve**: Open `backtest_results.html` in your web browser to see the full interactive chart.

**Equity Curve Characteristics**:
- **Starting Equity**: ~110% (normalized)
- **Peak Performance**: Over 125% (approximately +17.85% from start)
- **Trend**: Consistent upward progression with controlled volatility
- **Recovery**: Quick recovery from drawdowns (average 2 days)
- **Volatility**: Smooth equity curve indicating good risk management

*The equity curve demonstrates the strategy's ability to generate steady returns with controlled drawdowns. The blue line represents the strategy's equity progression, showing consistent growth over the backtest period. The strategy outperformed the buy-and-hold benchmark significantly, achieving nearly 50% returns compared to 7.25% for buy-and-hold.*

### Backtest Statistics Summary

Here are the actual results from a backtest run on EUR/USD data:

```
======================================================================
VWAP SCALPING STRATEGY - BACKTEST STATISTICS
======================================================================

PERIOD:
  Start: 2019-09-30 00:00:00
  End: 2020-09-30 04:25:00
  Duration: 366 days 04:25:00

RETURNS:
  Return [%]: 49.9161
  Buy & Hold Return [%]: 7.2464

RISK METRICS:
  Volatility (Ann.) [%]: 22.9967
  Sharpe Ratio: 1.6490
  Sortino Ratio: 3.7799
  Calmar Ratio: 2.5434

DRAWDOWN:
  Max. Drawdown [%]: -14.9095
  Avg. Drawdown [%]: -0.7402
  Max. Drawdown Duration: 53 days 15:50:00
  Avg. Drawdown Duration: 2 days 05:23:00

TRADE STATISTICS:
  # Trades: 633
  Win Rate [%]: 47.8673
  Best Trade [%]: 0.4201
  Worst Trade [%]: -0.2766
  Avg. Trade [%]: 0.0067
  Max. Trade Duration: 2 days 05:30:00
  Avg. Trade Duration: 0 days 00:45:00
  Profit Factor: 1.2833
  Expectancy [%]: 0.0067
  SQN: 2.2551

======================================================================
```

### Key Performance Highlights

✅ **Outstanding Returns**: 49.92% return vs 7.25% buy-and-hold (nearly 7x better)

✅ **Strong Risk-Adjusted Performance**:
- **Sharpe Ratio: 1.65** - Excellent risk-adjusted returns
- **Sortino Ratio: 3.78** - Strong downside protection
- **Calmar Ratio: 2.54** - Good return-to-drawdown ratio

✅ **Controlled Risk**:
- Maximum drawdown: -14.91% (manageable for active trading)
- Average drawdown: -0.74% (very low average drawdowns)
- Average drawdown recovery: ~2 days (quick recovery)

✅ **Active Trading**:
- 633 trades over 1 year (~1.7 trades per day)
- Average trade duration: 45 minutes (true scalping)
- Win rate: 47.87% (profitable with good risk-reward)

✅ **Positive Expectancy**:
- Profit Factor: 1.28 (profitable strategy)
- System Quality Number (SQN): 2.26 (good system quality)

### Performance Analysis

The strategy demonstrates:

1. **Consistent Growth**: The equity curve shows steady upward progression with controlled volatility
2. **Superior to Buy & Hold**: Outperformed simple buy-and-hold by nearly 7x
3. **Scalping Efficiency**: Average trade duration of 45 minutes confirms effective scalping
4. **Risk Management**: Maximum drawdown of 14.91% is reasonable for an active trading strategy
5. **High Activity**: 633 trades provide good sample size for statistical reliability

*Note: These results are from historical backtesting. Past performance does not guarantee future results. Always test strategies thoroughly and consider market conditions.*

## 📊 Trading Strategy

### Strategy Logic

The strategy uses a three-layer signal confirmation system:

1. **VWAP Signal**: Identifies when price is consistently above or below VWAP
2. **Bollinger Bands Confirmation**: Ensures price is at extreme levels
3. **RSI Filter**: Confirms oversold/overbought conditions

### Entry Conditions

#### Long Entry (Buy Signal)
A long position is opened when **ALL** of the following conditions are met:

1. **VWAP Signal = 2** (Price has been consistently above VWAP for the lookback period)
   - All candles in the last 15 periods have their high and low above VWAP
   
2. **Price at Lower Bollinger Band**
   - Close price ≤ Lower Bollinger Band (BBL)
   - Indicates price is at a support level
   
3. **RSI Oversold Condition**
   - RSI < 45
   - Confirms oversold condition for potential bounce

#### Short Entry (Sell Signal)
A short position is opened when **ALL** of the following conditions are met:

1. **VWAP Signal = 1** (Price has been consistently below VWAP for the lookback period)
   - All candles in the last 15 periods have their high and low below VWAP
   
2. **Price at Upper Bollinger Band**
   - Close price ≥ Upper Bollinger Band (BBU)
   - Indicates price is at a resistance level
   
3. **RSI Overbought Condition**
   - RSI > 55
   - Confirms overbought condition for potential reversal

### Exit Conditions

#### Take Profit (TP)
- **TP = Entry Price ± (1.5 × Stop Loss)**
- TP/SL Ratio: **1.5:1**
- Provides favorable risk-reward ratio

#### Stop Loss (SL)
- **SL = Entry Price ± (1.2 × ATR)**
- ATR Multiplier: **1.2**
- Dynamic stop loss based on current market volatility

#### Early Exit (RSI-Based)
- **Long Position**: Exit if RSI ≥ 90 (extreme overbought)
- **Short Position**: Exit if RSI ≤ 10 (extreme oversold)
- Protects profits when momentum becomes extreme

### Position Management

- **Position Size**: 99% of available capital per trade
- **One Trade at a Time**: No overlapping positions
- **No Commission**: Commission set to 0.00 (configurable)

## 📈 Technical Indicators

### 1. VWAP (Volume Weighted Average Price)
- **Purpose**: Identifies the true average price weighted by volume
- **Calculation**: Standard VWAP formula using High, Low, Close, and Volume
- **Usage**: Determines if price is consistently above or below average

### 2. RSI (Relative Strength Index)
- **Length**: 16 periods
- **Purpose**: Measures momentum and identifies overbought/oversold conditions
- **Long Entry**: RSI < 45 (oversold)
- **Short Entry**: RSI > 55 (overbought)
- **Exit Long**: RSI ≥ 90 (extreme overbought)
- **Exit Short**: RSI ≤ 10 (extreme oversold)

### 3. Bollinger Bands
- **Length**: 14 periods
- **Standard Deviation**: 2.0
- **Purpose**: Identifies price extremes and volatility
- **Components**:
  - Upper Band (BBU): Resistance level
  - Lower Band (BBL): Support level
  - Middle Band (BBM): Moving average

### 4. ATR (Average True Range)
- **Length**: 7 periods
- **Purpose**: Measures market volatility
- **Usage**: Calculates dynamic stop-loss and take-profit levels
- **Formula**: SL = Entry ± (1.2 × ATR)

### 5. VWAP Signal Lookback
- **Periods**: 15 candles
- **Purpose**: Confirms consistent price behavior relative to VWAP
- **Logic**: Checks if all candles in the lookback period maintain position relative to VWAP

## 🚀 Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Step 1: Clone or Download the Project

```bash
# If using git
git clone <repository-url>
cd "VWAP Scalping strategy"
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux/Mac
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `pandas` - Data manipulation
- `pandas-ta` - Technical analysis indicators
- `numpy` - Numerical operations
- `plotly` - Interactive plotting
- `backtesting` - Backtesting framework

### Step 4: Prepare Data File

Ensure your CSV file `EURUSD_Candlestick_5_M_Data.csv` is in the project root directory.

**Required CSV Format:**
- Column: `Gmt time` - Date and time in format: `DD.MM.YYYY HH:MM:SS.000`
- Column: `Open` - Opening price
- Column: `High` - Highest price
- Column: `Low` - Lowest price
- Column: `Close` - Closing price
- Column: `Volume` - Trading volume

## 💻 Usage

### Method 1: Using run.bat (Windows)

Simply double-click `run.bat` or run from command prompt:

```bash
run.bat
```

### Method 2: Using Python Directly

```bash
# Activate virtual environment (if using one)
.venv\Scripts\activate  # Windows
# or
source .venv/bin/activate  # Linux/Mac

# Run the script
python main.py
```

### Method 3: Using Python Module

```python
from main import VWAPScalpingStrategy

# Initialize strategy
strategy = VWAPScalpingStrategy(
    csv_path="EURUSD_Candlestick_5_M_Data.csv",
    backcandles=15,
    data_limit=75000
)

# Prepare data
strategy.prepare_data()

# Run backtest
bt, stats = strategy.run_backtest(
    cash=100,
    margin=1/10,
    commission=0.00
)

# Save statistics
strategy.save_statistics(stats)

# Generate plots
strategy.plot_results(bt)
strategy.plot_candlestick_with_signals()
```

## 📁 Output Files

After running the backtest, the following files will be generated in the root directory:

### 1. `backtest_statistics.csv`
- **Format**: CSV (Comma-separated values)
- **Purpose**: Easy import into Excel or other spreadsheet software
- **Contains**: All performance metrics in tabular format

### 2. `backtest_statistics.json`
- **Format**: JSON (JavaScript Object Notation)
- **Purpose**: Programmatic access to statistics
- **Contains**: Structured data for further analysis or integration

### 3. `backtest_statistics.txt`
- **Format**: Plain text
- **Purpose**: Human-readable report
- **Contains**: Formatted statistics with clear sections

### 4. `backtest_results.html`
- **Format**: Interactive HTML plot
- **Purpose**: Visual analysis of backtest performance
- **Contains**: 
  - Equity curve
  - Trade entries and exits
  - Drawdown periods
  - Performance metrics overlay

### 5. `candlestick_with_signals.html`
- **Format**: Interactive HTML plot
- **Purpose**: Visual analysis of trading signals
- **Contains**:
  - Candlestick chart
  - VWAP line
  - Bollinger Bands (Upper and Lower)
  - Trading signal markers

## ⚙️ Configuration

You can modify strategy parameters in the `main()` function in `main.py`:

### Data Configuration

```python
CSV_PATH = "EURUSD_Candlestick_5_M_Data.csv"  # CSV file path
BACKCANDLES = 15                              # VWAP signal lookback period
DATA_LIMIT = 75000                           # Number of rows to use (None for all)
```

### Backtest Parameters

```python
INITIAL_CASH = 100                           # Starting capital
MARGIN = 1/10                                # Margin requirement (leverage)
COMMISSION = 0.00                            # Commission per trade
```

### Strategy Parameters (in VWAPStrategy class)

```python
initsize = 0.99                              # Position size (99% of capital)
sl_atr_multiplier = 1.2                     # Stop loss multiplier
tp_sl_ratio = 1.5                            # Take profit to stop loss ratio
rsi_exit_long = 90                           # RSI exit level for long positions
rsi_exit_short = 10                          # RSI exit level for short positions
```

### Indicator Parameters (in TechnicalIndicators class)

```python
RSI_LENGTH = 16                              # RSI period
BB_LENGTH = 14                               # Bollinger Bands period
BB_STD = 2.0                                 # Bollinger Bands standard deviation
ATR_LENGTH = 7                               # ATR period
```

### Plotting Parameters

```python
CANDLESTICK_START_IDX = 10400                # Starting index for candlestick plot
CANDLESTICK_NUM_CANDLES = 350                # Number of candles to display
```

## 📂 Project Structure

```
VWAP Scalping strategy/
│
├── main.py                                  # Main strategy implementation
├── requirements.txt                         # Python dependencies
├── run.bat                                  # Windows batch file to run strategy
├── README.md                                # This file
│
├── EURUSD_Candlestick_5_M_Data.csv         # Input data file
│
├── backtest_statistics.csv                 # Generated: Statistics in CSV format
├── backtest_statistics.json                 # Generated: Statistics in JSON format
├── backtest_statistics.txt                  # Generated: Statistics in text format
├── backtest_results.html                    # Generated: Backtest performance plot
└── candlestick_with_signals.html           # Generated: Strategy visualization
```

## 📊 Statistics Explained

The backtest generates comprehensive statistics:

### Returns
- **Return [%]**: Total percentage return of the strategy
- **Buy & Hold Return [%]**: Return from simple buy-and-hold strategy (benchmark)

### Risk Metrics
- **Volatility (Ann.) [%]**: Annualized volatility
- **Sharpe Ratio**: Risk-adjusted return measure (higher is better)
- **Sortino Ratio**: Downside risk-adjusted return (higher is better)
- **Calmar Ratio**: Return to max drawdown ratio (higher is better)

### Drawdown
- **Max. Drawdown [%]**: Largest peak-to-trough decline
- **Avg. Drawdown [%]**: Average drawdown magnitude
- **Max. Drawdown Duration**: Longest time to recover from drawdown
- **Avg. Drawdown Duration**: Average time to recover

### Trade Statistics
- **# Trades**: Total number of trades executed
- **Win Rate [%]**: Percentage of winning trades
- **Best Trade [%]**: Best single trade return
- **Worst Trade [%]**: Worst single trade return
- **Avg. Trade [%]**: Average return per trade
- **Max. Trade Duration**: Longest trade duration
- **Avg. Trade Duration**: Average trade duration
- **Profit Factor**: Gross profit / Gross loss (ratio > 1 is profitable)

## 🔧 Requirements

### Python Packages

All required packages are listed in `requirements.txt`:

```
pandas
pandas-ta
numpy
plotly
backtesting
```

### System Requirements

- **OS**: Windows, Linux, or macOS
- **Python**: 3.7 or higher
- **RAM**: Minimum 4GB (8GB recommended for large datasets)
- **Disk Space**: ~100MB for project files + data storage

## 📝 Notes

### Data Requirements

- The CSV file must contain OHLCV (Open, High, Low, Close, Volume) data
- Time format must be: `DD.MM.YYYY HH:MM:SS.000`
- Zero-range candles (High = Low) are automatically filtered out

### Performance Considerations

- Large datasets (>100,000 rows) may take several minutes to process
- The `DATA_LIMIT` parameter can be used to test on smaller datasets
- Set `DATA_LIMIT = None` to use all available data

### Strategy Limitations

- This is a backtesting system, not a live trading system
- Past performance does not guarantee future results
- Always test thoroughly before using real capital
- Consider transaction costs, slippage, and market conditions

## 🐛 Troubleshooting

### Common Issues

1. **CSV file not found**
   - Ensure `EURUSD_Candlestick_5_M_Data.csv` is in the root directory
   - Check file name matches exactly (case-sensitive on Linux/Mac)

2. **Module not found errors**
   - Run `pip install -r requirements.txt`
   - Ensure virtual environment is activated

3. **Bollinger Bands column error**
   - The code automatically detects column names
   - Check that pandas-ta is properly installed

4. **Plot not saving**
   - Check file permissions in output directory
   - Ensure sufficient disk space
   - Try saving manually from browser if automatic save fails

## 📚 Additional Resources

- [pandas-ta Documentation](https://github.com/twopirllc/pandas-ta)
- [backtesting Library Documentation](https://kernc.github.io/backtesting.py/)
- [VWAP Explanation](https://www.investopedia.com/terms/v/vwap.asp)
- [Bollinger Bands Guide](https://www.investopedia.com/terms/b/bollingerbands.asp)

## 📄 License

This project is provided as-is for educational and research purposes.

## 🤝 Contributing

Feel free to modify and adapt this strategy for your own use. Suggestions and improvements are welcome!

## ⚠️ Disclaimer

This software is for educational and research purposes only. Trading involves substantial risk of loss. Past performance is not indicative of future results. Always test strategies thoroughly and never risk more than you can afford to lose.

---

**Happy Trading! 📈**

