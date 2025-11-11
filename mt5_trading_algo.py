"""
MetaTrader 5 Trading Algorithm - Learning Example
This script demonstrates how to connect to MT5, retrieve data, and implement a simple trading strategy.
"""

import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time


class MT5TradingAlgo:
    """
    A simple moving average crossover trading algorithm for MT5.
    This is for educational purposes only.
    """

    def __init__(self, symbol="EURUSD", timeframe=mt5.TIMEFRAME_M15,
                 fast_ma=10, slow_ma=30, lot_size=0.1):
        """
        Initialize the trading algorithm.

        Args:
            symbol: Trading symbol (e.g., "EURUSD", "GBPUSD")
            timeframe: MT5 timeframe constant
            fast_ma: Fast moving average period
            slow_ma: Slow moving average period
            lot_size: Position size in lots
        """
        self.symbol = symbol
        self.timeframe = timeframe
        self.fast_ma = fast_ma
        self.slow_ma = slow_ma
        self.lot_size = lot_size
        self.position = None

    def initialize_mt5(self):
        """Initialize connection to MetaTrader 5."""
        if not mt5.initialize():
            print(f"MT5 initialization failed, error code: {mt5.last_error()}")
            return False

        print(f"MT5 initialized successfully")
        print(f"MT5 version: {mt5.version()}")
        print(f"Connected to account: {mt5.account_info().login}")
        return True

    def get_historical_data(self, num_bars=100):
        """
        Retrieve historical price data from MT5.

        Args:
            num_bars: Number of bars to retrieve

        Returns:
            DataFrame with OHLCV data
        """
        rates = mt5.copy_rates_from_pos(self.symbol, self.timeframe, 0, num_bars)

        if rates is None:
            print(f"Failed to get rates for {self.symbol}, error: {mt5.last_error()}")
            return None

        # Convert to DataFrame
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')

        return df

    def calculate_signals(self, df):
        """
        Calculate trading signals based on moving average crossover.

        Args:
            df: DataFrame with price data

        Returns:
            DataFrame with signals
        """
        # Calculate moving averages
        df['fast_ma'] = df['close'].rolling(window=self.fast_ma).mean()
        df['slow_ma'] = df['close'].rolling(window=self.slow_ma).mean()

        # Generate signals
        df['signal'] = 0
        df.loc[df['fast_ma'] > df['slow_ma'], 'signal'] = 1  # Buy signal
        df.loc[df['fast_ma'] < df['slow_ma'], 'signal'] = -1  # Sell signal

        # Detect crossovers
        df['position'] = df['signal'].diff()

        return df

    def get_current_position(self):
        """Check if there's an open position for the symbol."""
        positions = mt5.positions_get(symbol=self.symbol)

        if positions is None or len(positions) == 0:
            return None

        return positions[0]

    def open_position(self, order_type, price, sl=None, tp=None):
        """
        Open a trading position.

        Args:
            order_type: mt5.ORDER_TYPE_BUY or mt5.ORDER_TYPE_SELL
            price: Current price
            sl: Stop loss price (optional)
            tp: Take profit price (optional)
        """
        symbol_info = mt5.symbol_info(self.symbol)

        if symbol_info is None:
            print(f"Symbol {self.symbol} not found")
            return False

        if not symbol_info.visible:
            print(f"Symbol {self.symbol} is not visible, trying to enable...")
            if not mt5.symbol_select(self.symbol, True):
                print(f"Failed to select {self.symbol}")
                return False

        # Prepare the request
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": self.lot_size,
            "type": order_type,
            "price": price,
            "deviation": 20,
            "magic": 234000,
            "comment": "MT5 Algo Trade",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        if sl is not None:
            request["sl"] = sl
        if tp is not None:
            request["tp"] = tp

        # Send order
        result = mt5.order_send(request)

        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"Order failed, retcode={result.retcode}, comment={result.comment}")
            return False

        print(f"Order executed successfully: {result}")
        return True

    def close_position(self, position):
        """
        Close an open position.

        Args:
            position: Position object from MT5
        """
        # Determine opposite order type
        order_type = mt5.ORDER_TYPE_SELL if position.type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY

        # Get current price
        tick = mt5.symbol_info_tick(self.symbol)
        price = tick.bid if order_type == mt5.ORDER_TYPE_SELL else tick.ask

        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": position.volume,
            "type": order_type,
            "position": position.ticket,
            "price": price,
            "deviation": 20,
            "magic": 234000,
            "comment": "Close position",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        result = mt5.order_send(request)

        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"Failed to close position, retcode={result.retcode}")
            return False

        print(f"Position closed successfully")
        return True

    def execute_strategy(self):
        """
        Main strategy execution logic.
        This checks for signals and executes trades.
        """
        # Get historical data
        df = self.get_historical_data(num_bars=100)

        if df is None:
            return

        # Calculate signals
        df = self.calculate_signals(df)

        # Get latest signal
        latest_signal = df['signal'].iloc[-1]
        previous_signal = df['signal'].iloc[-2]

        # Get current position
        current_position = self.get_current_position()

        # Get current price
        tick = mt5.symbol_info_tick(self.symbol)

        print(f"\n[{datetime.now()}] {self.symbol}")
        print(f"Current Price: Bid={tick.bid}, Ask={tick.ask}")
        print(f"Fast MA: {df['fast_ma'].iloc[-1]:.5f}, Slow MA: {df['slow_ma'].iloc[-1]:.5f}")
        print(f"Signal: {latest_signal}, Previous: {previous_signal}")

        # Trading logic
        if current_position is None:
            # No open position, check for entry signals
            if latest_signal == 1 and previous_signal != 1:
                print(">>> BUY SIGNAL DETECTED <<<")
                # Calculate stop loss and take profit
                sl = tick.ask - 0.0050  # 50 pips stop loss
                tp = tick.ask + 0.0100  # 100 pips take profit
                self.open_position(mt5.ORDER_TYPE_BUY, tick.ask, sl, tp)

            elif latest_signal == -1 and previous_signal != -1:
                print(">>> SELL SIGNAL DETECTED <<<")
                sl = tick.bid + 0.0050  # 50 pips stop loss
                tp = tick.bid - 0.0100  # 100 pips take profit
                self.open_position(mt5.ORDER_TYPE_SELL, tick.bid, sl, tp)
        else:
            # We have an open position, check for exit signals
            print(f"Open position: Type={current_position.type}, Volume={current_position.volume}, Profit={current_position.profit}")

            if current_position.type == mt5.ORDER_TYPE_BUY and latest_signal == -1:
                print(">>> EXIT BUY POSITION <<<")
                self.close_position(current_position)

            elif current_position.type == mt5.ORDER_TYPE_SELL and latest_signal == 1:
                print(">>> EXIT SELL POSITION <<<")
                self.close_position(current_position)

    def run(self, duration_minutes=60, check_interval=60):
        """
        Run the trading algorithm for a specified duration.

        Args:
            duration_minutes: How long to run the algorithm (in minutes)
            check_interval: How often to check for signals (in seconds)
        """
        if not self.initialize_mt5():
            return

        print(f"\nStarting trading algorithm for {self.symbol}")
        print(f"Strategy: Moving Average Crossover ({self.fast_ma}/{self.slow_ma})")
        print(f"Duration: {duration_minutes} minutes")
        print(f"Check interval: {check_interval} seconds")
        print("=" * 60)

        start_time = datetime.now()
        end_time = start_time + timedelta(minutes=duration_minutes)

        try:
            while datetime.now() < end_time:
                self.execute_strategy()
                time.sleep(check_interval)

        except KeyboardInterrupt:
            print("\nAlgorithm stopped by user")

        finally:
            # Shutdown MT5 connection
            mt5.shutdown()
            print("\nMT5 connection closed")

    def backtest(self, start_date, end_date):
        """
        Simple backtest of the strategy.

        Args:
            start_date: Start date for backtest (datetime)
            end_date: End date for backtest (datetime)
        """
        if not self.initialize_mt5():
            return

        # Get historical data for backtesting period
        rates = mt5.copy_rates_range(self.symbol, self.timeframe, start_date, end_date)

        if rates is None:
            print(f"Failed to get historical data")
            mt5.shutdown()
            return

        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')

        # Calculate signals
        df = self.calculate_signals(df)

        # Simulate trading
        position = 0  # 0: no position, 1: long, -1: short
        entry_price = 0
        trades = []

        for i in range(len(df)):
            if pd.isna(df['fast_ma'].iloc[i]) or pd.isna(df['slow_ma'].iloc[i]):
                continue

            signal = df['signal'].iloc[i]
            price = df['close'].iloc[i]

            # Entry logic
            if position == 0:
                if signal == 1:  # Buy signal
                    position = 1
                    entry_price = price
                    trades.append({'time': df['time'].iloc[i], 'type': 'BUY', 'price': price})

                elif signal == -1:  # Sell signal
                    position = -1
                    entry_price = price
                    trades.append({'time': df['time'].iloc[i], 'type': 'SELL', 'price': price})

            # Exit logic
            elif position == 1 and signal == -1:
                profit = (price - entry_price) * 100000  # Convert to pips
                trades.append({'time': df['time'].iloc[i], 'type': 'CLOSE BUY', 'price': price, 'profit': profit})
                position = 0

            elif position == -1 and signal == 1:
                profit = (entry_price - price) * 100000  # Convert to pips
                trades.append({'time': df['time'].iloc[i], 'type': 'CLOSE SELL', 'price': price, 'profit': profit})
                position = 0

        # Display results
        print("\n" + "=" * 60)
        print("BACKTEST RESULTS")
        print("=" * 60)
        print(f"Symbol: {self.symbol}")
        print(f"Period: {start_date} to {end_date}")
        print(f"Strategy: MA Crossover ({self.fast_ma}/{self.slow_ma})")
        print(f"Total trades: {len([t for t in trades if 'profit' in t])}")

        if len([t for t in trades if 'profit' in t]) > 0:
            total_profit = sum([t['profit'] for t in trades if 'profit' in t])
            print(f"Total profit: {total_profit:.2f} pips")
            print(f"Average profit per trade: {total_profit / len([t for t in trades if 'profit' in t]):.2f} pips")

        print("\nTrade History:")
        for trade in trades:
            print(f"  {trade}")

        mt5.shutdown()


def main():
    """Main function to run the trading algorithm."""

    # Configuration
    SYMBOL = "EURUSD"  # Change to your preferred symbol
    TIMEFRAME = mt5.TIMEFRAME_M15  # 15-minute timeframe
    FAST_MA = 10  # Fast moving average period
    SLOW_MA = 30  # Slow moving average period
    LOT_SIZE = 0.1  # Position size

    # Create algorithm instance
    algo = MT5TradingAlgo(
        symbol=SYMBOL,
        timeframe=TIMEFRAME,
        fast_ma=FAST_MA,
        slow_ma=SLOW_MA,
        lot_size=LOT_SIZE
    )

    # Choose mode
    print("MT5 Trading Algorithm")
    print("=" * 60)
    print("1. Run live trading (demo/live account)")
    print("2. Run backtest")
    print("3. Exit")

    choice = input("\nEnter your choice (1-3): ")

    if choice == "1":
        duration = int(input("Enter duration in minutes (default 60): ") or "60")
        interval = int(input("Enter check interval in seconds (default 60): ") or "60")
        algo.run(duration_minutes=duration, check_interval=interval)

    elif choice == "2":
        print("\nBacktest mode")
        days_back = int(input("Enter number of days to backtest (default 30): ") or "30")
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        algo.backtest(start_date, end_date)

    else:
        print("Exiting...")


if __name__ == "__main__":
    main()
