# MetaTrader 5 Trading Algorithm - Setup Guide

A Python-based trading algorithm for MetaTrader 5 with a simple Moving Average Crossover strategy. This is for **educational purposes only**.

## Features

- **MT5 Integration**: Connect to MetaTrader 5 terminal
- **Moving Average Crossover Strategy**: Simple but effective trend-following strategy
- **Live Trading Mode**: Execute trades on demo or live accounts
- **Backtesting Mode**: Test strategy on historical data
- **Risk Management**: Built-in stop loss and take profit
- **Real-time Monitoring**: Track positions and signals

## Strategy Overview

The algorithm implements a **Moving Average Crossover** strategy:
- **Buy Signal**: Fast MA crosses above Slow MA
- **Sell Signal**: Fast MA crosses below Slow MA
- **Exit**: Reverse crossover or stop loss/take profit hit

Default parameters:
- Fast MA: 10 periods
- Slow MA: 30 periods
- Timeframe: M15 (15 minutes)
- Risk: 50 pips stop loss, 100 pips take profit

## Prerequisites

### 1. MetaTrader 5 Terminal

Download and install MetaTrader 5:
- Windows: [Download from MetaQuotes](https://www.metatrader5.com/en/download)
- Mac: Use Wine or virtual machine
- Linux: Use Wine

### 2. Trading Account

You need either:
- **Demo Account** (recommended for learning): Free, no real money
- **Live Account**: Real money trading (use at your own risk)

### 3. Python Environment

- Python 3.8 or higher
- pip package manager

## Installation

### Step 1: Clone the Repository

```bash
git clone <your-repo-url>
cd Ecomm
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install MetaTrader5 pandas numpy
```

### Step 3: Configure MetaTrader 5

1. **Open MT5 Terminal**
2. **Enable Algo Trading**:
   - Click "Tools" → "Options" → "Expert Advisors"
   - Check "Allow automated trading"
   - Check "Allow DLL imports"
3. **Login to your account**:
   - File → Login to Trade Account
   - Enter your credentials

### Step 4: Verify MT5 Python Integration

Test the connection:

```python
import MetaTrader5 as mt5

# Initialize MT5
if mt5.initialize():
    print("MT5 initialized successfully!")
    print(f"Version: {mt5.version()}")
    mt5.shutdown()
else:
    print("MT5 initialization failed")
```

## Usage

### Running the Algorithm

```bash
python mt5_trading_algo.py
```

You'll see a menu:
```
MT5 Trading Algorithm
============================================================
1. Run live trading (demo/live account)
2. Run backtest
3. Exit
```

### Option 1: Live Trading

This mode connects to MT5 and executes real trades (on demo or live account):

```
Enter your choice: 1
Enter duration in minutes (default 60): 120
Enter check interval in seconds (default 60): 30
```

The algorithm will:
- Check for signals every 30 seconds
- Execute trades based on the strategy
- Run for 120 minutes
- Display real-time information

**⚠️ WARNING**: Even on demo accounts, make sure you understand the risks before running live trading.

### Option 2: Backtesting

Test the strategy on historical data:

```
Enter your choice: 2
Enter number of days to backtest (default 30): 90
```

This will:
- Download historical data from MT5
- Simulate trades based on the strategy
- Display performance metrics
- Show trade history

### Customizing Parameters

Edit `mt5_trading_algo.py` and modify these variables in the `main()` function:

```python
SYMBOL = "EURUSD"  # Trading pair
TIMEFRAME = mt5.TIMEFRAME_M15  # Timeframe
FAST_MA = 10  # Fast moving average
SLOW_MA = 30  # Slow moving average
LOT_SIZE = 0.1  # Position size
```

Available timeframes:
- `mt5.TIMEFRAME_M1` - 1 minute
- `mt5.TIMEFRAME_M5` - 5 minutes
- `mt5.TIMEFRAME_M15` - 15 minutes
- `mt5.TIMEFRAME_M30` - 30 minutes
- `mt5.TIMEFRAME_H1` - 1 hour
- `mt5.TIMEFRAME_H4` - 4 hours
- `mt5.TIMEFRAME_D1` - Daily

## Code Structure

### MT5TradingAlgo Class

Main class that implements the trading algorithm:

```python
class MT5TradingAlgo:
    def __init__(self, symbol, timeframe, fast_ma, slow_ma, lot_size)
    def initialize_mt5()  # Connect to MT5
    def get_historical_data()  # Retrieve price data
    def calculate_signals()  # Generate trading signals
    def get_current_position()  # Check open positions
    def open_position()  # Execute buy/sell orders
    def close_position()  # Close open positions
    def execute_strategy()  # Main trading logic
    def run()  # Live trading loop
    def backtest()  # Backtesting mode
```

### Key Methods

**`calculate_signals(df)`**: The core strategy logic
```python
# Calculate moving averages
df['fast_ma'] = df['close'].rolling(window=self.fast_ma).mean()
df['slow_ma'] = df['close'].rolling(window=self.slow_ma).mean()

# Generate signals
df['signal'] = 0
df.loc[df['fast_ma'] > df['slow_ma'], 'signal'] = 1  # Buy
df.loc[df['fast_ma'] < df['slow_ma'], 'signal'] = -1  # Sell
```

**`execute_strategy()`**: Decision making and trade execution
- Retrieves current market data
- Calculates signals
- Checks for entry/exit conditions
- Executes trades via MT5 API

## Learning Path

### Beginner

1. **Run backtests** on different symbols and timeframes
2. **Observe the strategy** in live mode without trading
3. **Modify parameters** (MA periods, stop loss, take profit)
4. **Add logging** to understand decision making

### Intermediate

1. **Add indicators**: RSI, MACD, Bollinger Bands
2. **Implement filters**: Trend filters, volatility filters
3. **Improve risk management**: Dynamic position sizing, trailing stops
4. **Add notifications**: Email or Telegram alerts

### Advanced

1. **Machine learning**: Train models to predict price movements
2. **Portfolio management**: Trade multiple symbols simultaneously
3. **Advanced strategies**: Mean reversion, arbitrage, market making
4. **Optimization**: Parameter optimization, walk-forward analysis

## Common Issues

### MT5 Initialization Failed

**Problem**: `MT5 initialization failed, error code: (-10000, 'System error')`

**Solution**:
- Make sure MT5 terminal is running
- Check that you're logged into an account
- Enable "Allow automated trading" in MT5 settings
- Restart MT5 terminal

### Symbol Not Found

**Problem**: `Symbol EURUSD not found`

**Solution**:
- Right-click on "Market Watch" in MT5
- Click "Show All" or manually add the symbol
- Make sure the symbol name is correct (may vary by broker)

### Order Failed

**Problem**: `Order failed, retcode=10030`

**Solution**:
- Check account balance
- Verify lot size is valid for your account type
- Check market hours (forex markets are closed on weekends)
- Use appropriate filling mode for your broker

## Risk Disclaimer

⚠️ **IMPORTANT**: This is for educational purposes only.

- Trading involves substantial risk of loss
- Past performance does not guarantee future results
- Start with a demo account
- Never risk more than you can afford to lose
- This is a simple strategy and may not be profitable
- Always do your own research

## Resources

### Learning Materials
- [MetaTrader 5 Python Documentation](https://www.mql5.com/en/docs/python_metatrader5)
- [Algorithmic Trading for Beginners](https://www.investopedia.com/articles/active-trading/101014/basics-algorithmic-trading-concepts-and-examples.asp)
- [Technical Analysis](https://www.investopedia.com/technical-analysis-4689657)

### MT5 Python API
- [Official MT5 Python Package](https://pypi.org/project/MetaTrader5/)
- [MQL5 Community](https://www.mql5.com/)

### Strategy Development
- [QuantConnect](https://www.quantconnect.com/) - Free backtesting platform
- [Backtrader](https://www.backtrader.com/) - Python backtesting library

## Next Steps

1. **Study the code**: Understand how each function works
2. **Run backtests**: Test on different time periods
3. **Paper trade**: Run on demo account to validate
4. **Keep learning**: Study more advanced strategies and techniques
5. **Risk management**: Always prioritize capital preservation

## Contributing

Feel free to fork this repository and experiment with:
- New trading strategies
- Additional technical indicators
- Improved risk management
- Better backtesting capabilities
- Portfolio management features

## License

This project is for educational purposes. Use at your own risk.

---

**Happy Learning!** 📈

Remember: The best way to learn algorithmic trading is through practice, experimentation, and continuous learning. Start small, test thoroughly, and never stop improving your strategy.
