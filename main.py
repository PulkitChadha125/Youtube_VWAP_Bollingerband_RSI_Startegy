"""
VWAP Scalping Strategy
A structured implementation of the VWAP-based trading strategy with RSI and Bollinger Bands.
"""

import pandas as pd
import numpy as np
import pandas_ta as ta
from backtesting import Strategy, Backtest
from typing import Optional
import warnings
import plotly.graph_objects as go
from datetime import datetime
import os
import json

warnings.filterwarnings('ignore')


class DataProcessor:
    """Handles data loading and preprocessing."""
    
    def __init__(self, csv_path: str):
        """
        Initialize DataProcessor.
        
        Args:
            csv_path: Path to the CSV file containing candlestick data
        """
        self.csv_path = csv_path
        self.df = None
    
    def load_data(self) -> pd.DataFrame:
        """Load and preprocess the CSV data."""
        print(f"Loading data from {self.csv_path}...")
        self.df = pd.read_csv(self.csv_path)
        
        # Clean and format datetime
        self.df["Gmt time"] = self.df["Gmt time"].str.replace(".000", "")
        self.df['Gmt time'] = pd.to_datetime(
            self.df['Gmt time'], 
            format='%d.%m.%Y %H:%M:%S'
        )
        self.df.set_index("Gmt time", inplace=True)
        
        # Remove zero-range candles
        self.df = self.df[self.df.High != self.df.Low].copy()
        
        print(f"Data loaded: {len(self.df)} rows")
        return self.df
    
    def get_data(self) -> pd.DataFrame:
        """Get the processed dataframe."""
        if self.df is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        return self.df


class TechnicalIndicators:
    """Calculates technical indicators."""
    
    @staticmethod
    def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate all technical indicators.
        
        Args:
            df: DataFrame with OHLCV data
            
        Returns:
            DataFrame with added indicator columns
        """
        df = df.copy()
        
        # VWAP
        df["VWAP"] = ta.vwap(df.High, df.Low, df.Close, df.Volume)
        
        # RSI
        df['RSI'] = ta.rsi(df.Close, length=16)
        
        # Bollinger Bands
        my_bbands = ta.bbands(df.Close, length=14, std=2.0)
        df = df.join(my_bbands)
        
        # ATR
        df['ATR'] = ta.atr(df.High, df.Low, df.Close, length=7)
        
        return df


class SignalGenerator:
    """Generates trading signals based on VWAP, RSI, and Bollinger Bands."""
    
    def __init__(self, backcandles: int = 15):
        """
        Initialize SignalGenerator.
        
        Args:
            backcandles: Number of candles to look back for VWAP signal
        """
        self.backcandles = backcandles
    
    def calculate_vwap_signal(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate VWAP signal.
        
        Signal values:
        - 0: No signal
        - 1: Short signal (price below VWAP)
        - 2: Long signal (price above VWAP)
        - 3: Both conditions (rare)
        
        Args:
            df: DataFrame with VWAP column
            
        Returns:
            DataFrame with VWAPSignal column added
        """
        df = df.copy()
        VWAPsignal = [0] * len(df)
        
        for row in range(self.backcandles, len(df)):
            upt = 1
            dnt = 1
            
            for i in range(row - self.backcandles, row + 1):
                if max(df.Open.iloc[i], df.Close.iloc[i]) >= df.VWAP.iloc[i]:
                    dnt = 0
                if min(df.Open.iloc[i], df.Close.iloc[i]) <= df.VWAP.iloc[i]:
                    upt = 0
            
            if upt == 1 and dnt == 1:
                VWAPsignal[row] = 3
            elif upt == 1:
                VWAPsignal[row] = 2
            elif dnt == 1:
                VWAPsignal[row] = 1
        
        df['VWAPSignal'] = VWAPsignal
        return df
    
    def calculate_total_signal(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate total trading signal combining VWAP, RSI, and Bollinger Bands.
        
        Signal values:
        - 0: No signal
        - 1: Short signal
        - 2: Long signal
        
        Args:
            df: DataFrame with VWAPSignal, RSI, and Bollinger Bands
            
        Returns:
            DataFrame with TotalSignal column added
        """
        df = df.copy()
        
        # Find Bollinger Band column names dynamically
        bbl_col = None
        bbu_col = None
        
        # Search for BB columns
        bband_cols = [col for col in df.columns if 'BB' in col.upper()]
        
        if len(bband_cols) >= 2:
            # Typically: BBL (lower), BBM (middle), BBU (upper)
            for col in bband_cols:
                col_upper = col.upper()
                if 'BBL' in col_upper or ('LOWER' in col_upper and 'BB' in col_upper):
                    bbl_col = col
                elif 'BBU' in col_upper or ('UPPER' in col_upper and 'BB' in col_upper):
                    bbu_col = col
            
            # If not found by name pattern, try common naming conventions
            if not bbl_col or not bbu_col:
                # Check for common pandas_ta naming: BBL_14_2.0, BBU_14_2.0, etc.
                for col in bband_cols:
                    if 'BBL' in col.upper() or col.upper().startswith('BBL'):
                        bbl_col = col
                    elif 'BBU' in col.upper() or col.upper().startswith('BBU'):
                        bbu_col = col
            
            # Fallback: use first and last BB column (assuming lower and upper)
            if not bbl_col and bband_cols:
                bbl_col = bband_cols[0]
            if not bbu_col and bband_cols:
                bbu_col = bband_cols[-1] if len(bband_cols) > 1 else bband_cols[0]
        
        if not bbl_col or not bbu_col:
            raise ValueError(f"Could not find Bollinger Band columns. Available columns: {list(df.columns)}")
        
        print(f"Using Bollinger Band columns: Lower={bbl_col}, Upper={bbu_col}")
        
        def total_signal(row_idx):
            """Calculate signal for a specific row."""
            if (df.VWAPSignal.iloc[row_idx] == 2
                and df.Close.iloc[row_idx] <= df[bbl_col].iloc[row_idx]
                and df.RSI.iloc[row_idx] < 45):
                return 2  # Long signal
            if (df.VWAPSignal.iloc[row_idx] == 1
                and df.Close.iloc[row_idx] >= df[bbu_col].iloc[row_idx]
                and df.RSI.iloc[row_idx] > 55):
                return 1  # Short signal
            return 0
        
        TotSignal = [0] * len(df)
        for row in range(self.backcandles, len(df)):
            TotSignal[row] = total_signal(row)
        
        df['TotalSignal'] = TotSignal
        # Store column names as metadata in the dataframe
        df._bbl_col = bbl_col
        df._bbu_col = bbu_col
        
        return df
    
    def add_signal_markers(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add point positions for signal visualization.
        
        Args:
            df: DataFrame with TotalSignal column
            
        Returns:
            DataFrame with pointposbreak column added
        """
        df = df.copy()
        
        def pointposbreak(x):
            if x['TotalSignal'] == 1:
                return x['High'] + 1e-4
            elif x['TotalSignal'] == 2:
                return x['Low'] - 1e-4
            else:
                return np.nan
        
        df['pointposbreak'] = df.apply(lambda row: pointposbreak(row), axis=1)
        return df


class VWAPStrategy(Strategy):
    """Backtesting strategy implementation."""
    
    # Strategy parameters
    initsize = 0.99
    mysize = initsize
    sl_atr_multiplier = 1.2
    tp_sl_ratio = 1.5
    rsi_exit_long = 90
    rsi_exit_short = 10
    
    def init(self):
        """Initialize the strategy."""
        super().init()
        # Get TotalSignal from the data
        self.signal1 = self.I(lambda: self.data.TotalSignal)
    
    def next(self):
        """Execute strategy logic on each bar."""
        super().next()
        
        slatr = self.sl_atr_multiplier * self.data.ATR[-1]
        
        # Exit conditions based on RSI
        if len(self.trades) > 0:
            if self.trades[-1].is_long and self.data.RSI[-1] >= self.rsi_exit_long:
                self.trades[-1].close()
            elif self.trades[-1].is_short and self.data.RSI[-1] <= self.rsi_exit_short:
                self.trades[-1].close()
        
        # Entry conditions
        current_signal = self.signal1[-1] if len(self.signal1) > 0 else 0
        
        if current_signal == 2 and len(self.trades) == 0:  # Long signal
            sl1 = self.data.Close[-1] - slatr
            tp1 = self.data.Close[-1] + slatr * self.tp_sl_ratio
            self.buy(sl=sl1, tp=tp1, size=self.mysize)
        
        elif current_signal == 1 and len(self.trades) == 0:  # Short signal
            sl1 = self.data.Close[-1] + slatr
            tp1 = self.data.Close[-1] - slatr * self.tp_sl_ratio
            self.sell(sl=sl1, tp=tp1, size=self.mysize)


class VWAPScalpingStrategy:
    """Main strategy orchestrator."""
    
    def __init__(
        self,
        csv_path: str,
        backcandles: int = 15,
        data_limit: Optional[int] = 75000
    ):
        """
        Initialize the VWAP Scalping Strategy.
        
        Args:
            csv_path: Path to CSV file with candlestick data
            backcandles: Number of candles to look back for VWAP signal
            data_limit: Limit number of rows for backtesting (None for all data)
        """
        self.csv_path = csv_path
        self.backcandles = backcandles
        self.data_limit = data_limit
        
        self.data_processor = DataProcessor(csv_path)
        self.signal_generator = SignalGenerator(backcandles)
        self.df = None
        self.df_backtest = None
    
    def prepare_data(self) -> pd.DataFrame:
        """Load and prepare data with all indicators and signals."""
        print("Preparing data...")
        
        # Load data
        self.df = self.data_processor.load_data()
        
        # Calculate technical indicators
        print("Calculating technical indicators...")
        self.df = TechnicalIndicators.calculate_indicators(self.df)
        
        # Generate signals
        print("Generating VWAP signals...")
        self.df = self.signal_generator.calculate_vwap_signal(self.df)
        
        print("Generating total signals...")
        self.df = self.signal_generator.calculate_total_signal(self.df)
        
        # Add signal markers for visualization
        self.df = self.signal_generator.add_signal_markers(self.df)
        
        # Prepare backtest data
        if self.data_limit:
            self.df_backtest = self.df[:self.data_limit].copy()
        else:
            self.df_backtest = self.df.copy()
        
        # Print signal statistics
        signal_count = (self.df_backtest.TotalSignal != 0).sum()
        print(f"\nSignal Statistics:")
        print(f"Total signals generated: {signal_count}")
        print(f"Long signals: {(self.df_backtest.TotalSignal == 2).sum()}")
        print(f"Short signals: {(self.df_backtest.TotalSignal == 1).sum()}")
        
        return self.df_backtest
    
    def run_backtest(
        self,
        cash: float = 100,
        margin: float = 1/10,
        commission: float = 0.00
    ):
        """
        Run backtest on prepared data.
        
        Args:
            cash: Initial cash
            margin: Margin requirement
            commission: Commission per trade
            
        Returns:
            Backtest statistics
        """
        if self.df_backtest is None:
            raise ValueError("Data not prepared. Call prepare_data() first.")
        
        print("\nRunning backtest...")
        bt = Backtest(
            self.df_backtest,
            VWAPStrategy,
            cash=cash,
            margin=margin,
            commission=commission
        )
        
        stats = bt.run()
        print("\nBacktest Results:")
        print(stats)
        
        return bt, stats
    
    def plot_results(self, bt: Backtest, output_dir: str = ".", show_legend: bool = False):
        """
        Plot backtest results and save to file.
        
        Args:
            bt: Backtest object
            output_dir: Directory to save the plot (default: current directory)
            show_legend: Whether to show legend
        """
        print("\nGenerating backtest plot...")
        plot_filename = os.path.join(output_dir, "backtest_results.html")
        
        # Try multiple methods to save the plot
        saved = False
        
        # Method 1: Try to get figure and save it
        try:
            import inspect
            sig = inspect.signature(bt.plot)
            params = list(sig.parameters.keys())
            
            # Call plot() with appropriate parameters
            if 'open_browser' in params:
                fig = bt.plot(show_legend=show_legend, open_browser=False)
            else:
                fig = bt.plot(show_legend=show_legend)
            
            # Debug: Check what we got
            if fig is None:
                print(f"Debug: plot() returned None")
            else:
                print(f"Debug: plot() returned type: {type(fig)}, has write_html: {hasattr(fig, 'write_html')}")
            
            # Check if we got a figure object
            if fig is not None:
                if hasattr(fig, 'write_html'):
                    fig.write_html(plot_filename)
                    print(f"Backtest plot saved to: {plot_filename}")
                    saved = True
                elif hasattr(fig, 'to_html'):
                    html_str = fig.to_html()
                    with open(plot_filename, 'w', encoding='utf-8') as f:
                        f.write(html_str)
                    print(f"Backtest plot saved to: {plot_filename}")
                    saved = True
                else:
                    print(f"Debug: Figure object doesn't have write_html or to_html. Type: {type(fig)}")
        except Exception as e1:
            pass  # Continue to next method
        
        if not saved:
            # Method 2: Try filename parameter
            try:
                import inspect
                sig = inspect.signature(bt.plot)
                params = list(sig.parameters.keys())
                
                if 'filename' in params:
                    if 'open_browser' in params:
                        bt.plot(show_legend=show_legend, filename=plot_filename, open_browser=False)
                    else:
                        bt.plot(show_legend=show_legend, filename=plot_filename)
                else:
                    raise ValueError("filename parameter not available")
                
                if os.path.exists(plot_filename):
                    print(f"Backtest plot saved to: {plot_filename}")
                    saved = True
            except Exception as e2:
                pass  # Continue to next method
        
        if not saved:
            # Method 3: Last resort - generate plot and inform user
            try:
                print("Note: Automatic saving not available. Plot will open in browser.")
                print("You can save it manually using your browser's save function (Ctrl+S).")
                bt.plot(show_legend=show_legend)
            except Exception as e3:
                print(f"Warning: Could not generate backtest plot: {e3}")
    
    def plot_candlestick_with_signals(
        self,
        start_idx: int = 10400,
        num_candles: int = 350,
        output_dir: str = "."
    ):
        """
        Create and save a candlestick chart with VWAP, Bollinger Bands, and signals.
        
        Args:
            start_idx: Starting index for the chart
            num_candles: Number of candles to display
            output_dir: Directory to save the plot (default: current directory)
        """
        if self.df is None:
            raise ValueError("Data not prepared. Call prepare_data() first.")
        
        print(f"\nGenerating candlestick chart (starting at index {start_idx}, {num_candles} candles)...")
        
        # Prepare data for plotting
        dfpl = self.df[start_idx:start_idx + num_candles].copy()
        dfpl.reset_index(inplace=True)
        
        # Find Bollinger Band column names
        bbl_col = None
        bbu_col = None
        
        # Try to get from stored metadata first
        if hasattr(self.df, '_bbl_col') and hasattr(self.df, '_bbu_col'):
            bbl_col = self.df._bbl_col
            bbu_col = self.df._bbu_col
        
        # If not found, search for BB columns
        if not bbl_col or not bbu_col:
            bband_cols = [col for col in dfpl.columns if 'BB' in col.upper()]
            if len(bband_cols) >= 2:
                for col in bband_cols:
                    col_upper = col.upper()
                    if 'BBL' in col_upper or ('LOWER' in col_upper and 'BB' in col_upper):
                        bbl_col = col
                    elif 'BBU' in col_upper or ('UPPER' in col_upper and 'BB' in col_upper):
                        bbu_col = col
                
                # If not found by name pattern, try common naming
                if not bbl_col or not bbu_col:
                    for col in bband_cols:
                        if 'BBL' in col.upper() or col.upper().startswith('BBL'):
                            bbl_col = col
                        elif 'BBU' in col.upper() or col.upper().startswith('BBU'):
                            bbu_col = col
                
                # Fallback: use first and last BB column
                if not bbl_col and bband_cols:
                    bbl_col = bband_cols[0]
                if not bbu_col and bband_cols:
                    bbu_col = bband_cols[-1] if len(bband_cols) > 1 else bband_cols[0]
        
        if not bbl_col or not bbu_col:
            raise ValueError(f"Could not find Bollinger Band columns. Available columns: {list(dfpl.columns)}")
        
        # Create figure
        fig = go.Figure(data=[
            go.Candlestick(
                x=dfpl.index,
                open=dfpl['Open'],
                high=dfpl['High'],
                low=dfpl['Low'],
                close=dfpl['Close'],
                name="Price"
            ),
            go.Scatter(
                x=dfpl.index,
                y=dfpl.VWAP,
                line=dict(color='blue', width=1),
                name="VWAP"
            ),
            go.Scatter(
                x=dfpl.index,
                y=dfpl[bbl_col],
                line=dict(color='green', width=1),
                name="BBL"
            ),
            go.Scatter(
                x=dfpl.index,
                y=dfpl[bbu_col],
                line=dict(color='green', width=1),
                name="BBU"
            )
        ])
        
        # Add signal markers
        fig.add_scatter(
            x=dfpl.index,
            y=dfpl['pointposbreak'],
            mode="markers",
            marker=dict(size=10, color="MediumPurple"),
            name="Signal"
        )
        
        # Update layout
        fig.update_layout(
            title="VWAP Scalping Strategy - Candlestick Chart with Signals",
            xaxis_title="Candle Index",
            yaxis_title="Price",
            template="plotly_white",
            height=600
        )
        
        # Save plot
        plot_filename = os.path.join(output_dir, "candlestick_with_signals.html")
        fig.write_html(plot_filename)
        print(f"Candlestick chart saved to: {plot_filename}")
        
        return fig
    
    def save_statistics(self, stats, output_dir: str = "."):
        """
        Extract and save backtest statistics to CSV and JSON files.
        
        Args:
            stats: Backtest statistics object from bt.run()
            output_dir: Directory to save the statistics files (default: current directory)
        """
        print("\nSaving backtest statistics...")
        
        # Convert stats to dictionary if it's a Series
        if hasattr(stats, 'to_dict'):
            stats_dict = stats.to_dict()
        elif isinstance(stats, dict):
            stats_dict = stats
        else:
            # Try to access as attributes
            stats_dict = {}
            for key in dir(stats):
                if not key.startswith('_') and not callable(getattr(stats, key, None)):
                    try:
                        value = getattr(stats, key)
                        if not isinstance(value, (type, type(pd.DataFrame), type(pd.Series))):
                            stats_dict[key] = value
                    except:
                        pass
        
        # Create a comprehensive statistics dictionary with formatted values
        statistics = {
            # Returns
            'Start': str(stats_dict.get('Start', 'N/A')),
            'End': str(stats_dict.get('End', 'N/A')),
            'Duration': str(stats_dict.get('Duration', 'N/A')),
            'Return [%]': float(stats_dict.get('Return [%]', 0)) if stats_dict.get('Return [%]') is not None else 0.0,
            'Buy & Hold Return [%]': float(stats_dict.get('Buy & Hold Return [%]', 0)) if stats_dict.get('Buy & Hold Return [%]') is not None else 0.0,
            
            # Volatility & Risk Metrics
            'Volatility (Ann.) [%]': float(stats_dict.get('Volatility (Ann.) [%]', 0)) if stats_dict.get('Volatility (Ann.) [%]') is not None else 0.0,
            'Sharpe Ratio': float(stats_dict.get('Sharpe Ratio', 0)) if stats_dict.get('Sharpe Ratio') is not None else 0.0,
            'Sortino Ratio': float(stats_dict.get('Sortino Ratio', 0)) if stats_dict.get('Sortino Ratio') is not None else 0.0,
            'Calmar Ratio': float(stats_dict.get('Calmar Ratio', 0)) if stats_dict.get('Calmar Ratio') is not None else 0.0,
            
            # Drawdown Metrics
            'Max. Drawdown [%]': float(stats_dict.get('Max. Drawdown [%]', 0)) if stats_dict.get('Max. Drawdown [%]') is not None else 0.0,
            'Avg. Drawdown [%]': float(stats_dict.get('Avg. Drawdown [%]', 0)) if stats_dict.get('Avg. Drawdown [%]') is not None else 0.0,
            'Max. Drawdown Duration': str(stats_dict.get('Max. Drawdown Duration', 'N/A')),
            'Avg. Drawdown Duration': str(stats_dict.get('Avg. Drawdown Duration', 'N/A')),
            
            # Trade Statistics
            '# Trades': int(stats_dict.get('# Trades', 0)) if stats_dict.get('# Trades') is not None else 0,
            'Win Rate [%]': float(stats_dict.get('Win Rate [%]', 0)) if stats_dict.get('Win Rate [%]') is not None else 0.0,
            'Best Trade [%]': float(stats_dict.get('Best Trade [%]', 0)) if stats_dict.get('Best Trade [%]') is not None else 0.0,
            'Worst Trade [%]': float(stats_dict.get('Worst Trade [%]', 0)) if stats_dict.get('Worst Trade [%]') is not None else 0.0,
            'Avg. Trade [%]': float(stats_dict.get('Avg. Trade [%]', 0)) if stats_dict.get('Avg. Trade [%]') is not None else 0.0,
            'Max. Trade Duration': str(stats_dict.get('Max. Trade Duration', 'N/A')),
            'Avg. Trade Duration': str(stats_dict.get('Avg. Trade Duration', 'N/A')),
            'Profit Factor': float(stats_dict.get('Profit Factor', 0)) if stats_dict.get('Profit Factor') is not None else 0.0,
            
            # Additional metrics if available
            'Expectancy [%]': float(stats_dict.get('Expectancy [%]', 0)) if stats_dict.get('Expectancy [%]') is not None else 0.0,
            'SQN': float(stats_dict.get('SQN', 0)) if stats_dict.get('SQN') is not None else 0.0,
        }
        
        # Add any additional metrics from stats that aren't in our predefined list
        for key, value in stats_dict.items():
            if key not in statistics:
                try:
                    # Try to convert to a serializable format
                    if isinstance(value, (int, float, str, bool)):
                        statistics[key] = value
                    elif hasattr(value, '__str__'):
                        statistics[key] = str(value)
                except:
                    pass
        
        # Save to CSV
        csv_filename = os.path.join(output_dir, "backtest_statistics.csv")
        stats_df = pd.DataFrame([statistics])
        stats_df.to_csv(csv_filename, index=False)
        print(f"Statistics saved to CSV: {csv_filename}")
        
        # Save to JSON
        json_filename = os.path.join(output_dir, "backtest_statistics.json")
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(statistics, f, indent=4, ensure_ascii=False)
        print(f"Statistics saved to JSON: {json_filename}")
        
        # Save formatted text report
        txt_filename = os.path.join(output_dir, "backtest_statistics.txt")
        with open(txt_filename, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write("VWAP SCALPING STRATEGY - BACKTEST STATISTICS\n")
            f.write("=" * 70 + "\n\n")
            
            f.write("PERIOD:\n")
            f.write(f"  Start: {statistics['Start']}\n")
            f.write(f"  End: {statistics['End']}\n")
            f.write(f"  Duration: {statistics['Duration']}\n\n")
            
            f.write("RETURNS:\n")
            f.write(f"  Return [%]: {statistics['Return [%]']:.4f}\n")
            f.write(f"  Buy & Hold Return [%]: {statistics['Buy & Hold Return [%]']:.4f}\n\n")
            
            f.write("RISK METRICS:\n")
            f.write(f"  Volatility (Ann.) [%]: {statistics['Volatility (Ann.) [%]']:.4f}\n")
            f.write(f"  Sharpe Ratio: {statistics['Sharpe Ratio']:.4f}\n")
            f.write(f"  Sortino Ratio: {statistics['Sortino Ratio']:.4f}\n")
            f.write(f"  Calmar Ratio: {statistics['Calmar Ratio']:.4f}\n\n")
            
            f.write("DRAWDOWN:\n")
            f.write(f"  Max. Drawdown [%]: {statistics['Max. Drawdown [%]']:.4f}\n")
            f.write(f"  Avg. Drawdown [%]: {statistics['Avg. Drawdown [%]']:.4f}\n")
            f.write(f"  Max. Drawdown Duration: {statistics['Max. Drawdown Duration']}\n")
            f.write(f"  Avg. Drawdown Duration: {statistics['Avg. Drawdown Duration']}\n\n")
            
            f.write("TRADE STATISTICS:\n")
            f.write(f"  # Trades: {statistics['# Trades']}\n")
            f.write(f"  Win Rate [%]: {statistics['Win Rate [%]']:.4f}\n")
            f.write(f"  Best Trade [%]: {statistics['Best Trade [%]']:.4f}\n")
            f.write(f"  Worst Trade [%]: {statistics['Worst Trade [%]']:.4f}\n")
            f.write(f"  Avg. Trade [%]: {statistics['Avg. Trade [%]']:.4f}\n")
            f.write(f"  Max. Trade Duration: {statistics['Max. Trade Duration']}\n")
            f.write(f"  Avg. Trade Duration: {statistics['Avg. Trade Duration']}\n")
            f.write(f"  Profit Factor: {statistics['Profit Factor']:.4f}\n")
            
            if statistics.get('Expectancy [%]', 0) != 0:
                f.write(f"  Expectancy [%]: {statistics['Expectancy [%]']:.4f}\n")
            if statistics.get('SQN', 0) != 0:
                f.write(f"  SQN: {statistics['SQN']:.4f}\n")
            
            f.write("\n" + "=" * 70 + "\n")
        
        print(f"Statistics saved to text report: {txt_filename}")
        
        return statistics


def main():
    """Main execution function."""
    # Configuration
    CSV_PATH = "EURUSD_Candlestick_5_M_Data.csv"
    BACKCANDLES = 15
    DATA_LIMIT = 75000  # Set to None to use all data
    
    # Backtest parameters
    INITIAL_CASH = 100
    MARGIN = 1/10
    COMMISSION = 0.00
    
    # Output directory (root directory)
    OUTPUT_DIR = "."
    
    # Plotting parameters
    CANDLESTICK_START_IDX = 10400
    CANDLESTICK_NUM_CANDLES = 350
    
    # Initialize strategy
    strategy = VWAPScalpingStrategy(
        csv_path=CSV_PATH,
        backcandles=BACKCANDLES,
        data_limit=DATA_LIMIT
    )
    
    # Prepare data
    strategy.prepare_data()
    
    # Run backtest
    bt, stats = strategy.run_backtest(
        cash=INITIAL_CASH,
        margin=MARGIN,
        commission=COMMISSION
    )
    
    # Save statistics to files
    strategy.save_statistics(stats, output_dir=OUTPUT_DIR)
    
    # Save backtest plot
    strategy.plot_results(bt, output_dir=OUTPUT_DIR, show_legend=False)
    
    # Create and save candlestick chart with signals
    strategy.plot_candlestick_with_signals(
        start_idx=CANDLESTICK_START_IDX,
        num_candles=CANDLESTICK_NUM_CANDLES,
        output_dir=OUTPUT_DIR
    )
    
    print(f"\n{'='*60}")
    print("All files have been saved to the root directory:")
    print(f"  - backtest_statistics.csv")
    print(f"  - backtest_statistics.json")
    print(f"  - backtest_statistics.txt")
    print(f"  - backtest_results.html")
    print(f"  - candlestick_with_signals.html")
    print(f"{'='*60}")
    
    return strategy, bt, stats


if __name__ == "__main__":
    strategy, backtest, statistics = main()

