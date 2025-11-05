"""
🌙 Moon Dev's Trader XO Strategy
Enhanced EMA Crossover with Stochastic RSI and S/R Levels
Based on @btc_charlie's Trader XO Strategy - MPL 2.0 License
"""

import sys
import os
import pandas as pd
import pandas_ta as ta
from termcolor import cprint
import numpy as np

# Handle imports for both package and standalone execution
try:
    from .base_strategy import BaseStrategy
except ImportError:
    # Add parent directories to path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)  # src/
    grandparent_dir = os.path.dirname(parent_dir)  # project root
    sys.path.insert(0, grandparent_dir)
    from src.strategies.base_strategy import BaseStrategy

from src.config import MONITORED_TOKENS
from src import nice_funcs as n


class TraderXOStrategy(BaseStrategy):
    def __init__(self, config: dict = None):
        """
        Initialize the Trader XO Strategy

        Args:
            config (dict): Strategy configuration with keys:
                - fast_ema (int): Fast EMA period (default: 12)
                - slow_ema (int): Slow EMA period (default: 25)
                - rsi_length (int): RSI length (default: 14)
                - stoch_length (int): Stochastic length (default: 14)
                - smooth_k (int): K smoothing (default: 3)
                - smooth_d (int): D smoothing (default: 3)
                - upper_band (int): Upper band level (default: 80)
                - middle_band (int): Middle band level (default: 50)
                - lower_band (int): Lower band level (default: 20)
                - ma_filter_type (str): MA filter type - 'EMA', 'WMA', 'SMA', 'None' (default: 'EMA')
                - ma_filter_length (int): MA filter length (default: 200)
                - stop_loss_percent (float): Stop loss percentage (default: 7.0)
                - use_stop_loss (bool): Enable stop loss (default: True)
                - timeframe (str): Data timeframe (default: '15m')
                - days_back (int): Days of historical data (default: 7)
        """
        super().__init__("Trader XO Strategy")

        # Default configuration
        default_config = {
            'fast_ema': 12,
            'slow_ema': 25,
            'rsi_length': 14,
            'stoch_length': 14,
            'smooth_k': 3,
            'smooth_d': 3,
            'upper_band': 80,
            'middle_band': 50,
            'lower_band': 20,
            'ma_filter_type': 'EMA',  # 'EMA', 'WMA', 'SMA', 'None'
            'ma_filter_length': 200,
            'stop_loss_percent': 7.0,
            'use_stop_loss': True,
            'timeframe': '15m',
            'days_back': 7
        }

        # Merge with user config
        if config:
            default_config.update(config)

        self.config = default_config

    def calculate_stoch_rsi(self, df: pd.DataFrame) -> tuple:
        """
        Calculate Stochastic RSI with K and D lines

        Args:
            df (pd.DataFrame): OHLCV data with 'Close' column

        Returns:
            tuple: (k, d) pandas Series
        """
        # Calculate RSI
        rsi = ta.rsi(df['Close'], length=self.config['rsi_length'])

        # Calculate Stochastic of RSI
        stoch_length = self.config['stoch_length']
        rsi_low = rsi.rolling(window=stoch_length).min()
        rsi_high = rsi.rolling(window=stoch_length).max()

        # Stochastic calculation
        stoch = 100 * (rsi - rsi_low) / (rsi_high - rsi_low)

        # Smooth K
        k = stoch.rolling(window=self.config['smooth_k']).mean()

        # Smooth D
        d = k.rolling(window=self.config['smooth_d']).mean()

        return k, d

    def calculate_ma_filter(self, df: pd.DataFrame) -> pd.Series:
        """
        Calculate MA filter based on configuration

        Args:
            df (pd.DataFrame): OHLCV data with 'Close' column

        Returns:
            pd.Series: MA values or None if filter disabled
        """
        ma_type = self.config['ma_filter_type']
        length = self.config['ma_filter_length']

        if ma_type == 'EMA':
            return ta.ema(df['Close'], length=length)
        elif ma_type == 'WMA':
            return ta.wma(df['Close'], length=length)
        elif ma_type == 'SMA':
            return ta.sma(df['Close'], length=length)
        else:  # 'None'
            return None

    def detect_ema_crossover(self, fast_ema: pd.Series, slow_ema: pd.Series) -> tuple:
        """
        Detect EMA crossovers

        Args:
            fast_ema (pd.Series): Fast EMA values
            slow_ema (pd.Series): Slow EMA values

        Returns:
            tuple: (bullish_cross, bearish_cross) boolean values
        """
        # Current values
        current_fast = fast_ema.iloc[-1]
        current_slow = slow_ema.iloc[-1]

        # Previous values
        prev_fast = fast_ema.iloc[-2]
        prev_slow = slow_ema.iloc[-2]

        # Detect crossovers
        bullish_cross = (prev_fast <= prev_slow) and (current_fast > current_slow)
        bearish_cross = (prev_fast >= prev_slow) and (current_fast < current_slow)

        return bullish_cross, bearish_cross

    def check_stoch_rsi_confirmation(self, k: pd.Series, d: pd.Series, signal_type: str) -> bool:
        """
        Check Stochastic RSI confirmation for signals

        Args:
            k (pd.Series): Stochastic K line
            d (pd.Series): Stochastic D line
            signal_type (str): 'BUY' or 'SELL'

        Returns:
            bool: True if confirmed
        """
        current_k = k.iloc[-1]
        current_d = d.iloc[-1]
        prev_k = k.iloc[-2]
        prev_d = d.iloc[-2]

        # Detect K/D crossovers
        k_crosses_above_d = (prev_k <= prev_d) and (current_k > current_d)
        k_crosses_below_d = (prev_k >= prev_d) and (current_k < current_d)

        if signal_type == 'BUY':
            # Bullish: K crosses above D in oversold region or below middle band
            in_oversold = current_k < self.config['lower_band'] or current_d < self.config['lower_band']
            below_middle = current_k < self.config['middle_band'] or current_d < self.config['middle_band']
            return k_crosses_above_d and (in_oversold or below_middle)

        elif signal_type == 'SELL':
            # Bearish: K crosses below D in overbought region or above middle band
            in_overbought = current_k > self.config['upper_band'] or current_d > self.config['upper_band']
            above_middle = current_k > self.config['middle_band'] or current_d > self.config['middle_band']
            return k_crosses_below_d and (in_overbought or above_middle)

        return False

    def check_ma_filter(self, df: pd.DataFrame, ma_values: pd.Series, signal_type: str) -> bool:
        """
        Check if MA filter allows the signal

        Args:
            df (pd.DataFrame): OHLCV data
            ma_values (pd.Series): MA values or None
            signal_type (str): 'BUY' or 'SELL'

        Returns:
            bool: True if signal passes MA filter
        """
        # No filter = always pass
        if ma_values is None or self.config['ma_filter_type'] == 'None':
            return True

        current_price = df['Close'].iloc[-1]
        current_ma = ma_values.iloc[-1]

        if signal_type == 'BUY':
            return current_price > current_ma
        elif signal_type == 'SELL':
            return current_price < current_ma

        return False

    def calculate_signal_strength(self, k: pd.Series, d: pd.Series,
                                  fast_ema: pd.Series, slow_ema: pd.Series,
                                  signal_type: str) -> float:
        """
        Calculate signal strength (0-1)

        Args:
            k (pd.Series): Stochastic K line
            d (pd.Series): Stochastic D line
            fast_ema (pd.Series): Fast EMA
            slow_ema (pd.Series): Slow EMA
            signal_type (str): 'BUY' or 'SELL'

        Returns:
            float: Signal strength 0-1
        """
        strength = 0.5  # Base strength for EMA crossover

        current_k = k.iloc[-1]
        current_d = d.iloc[-1]

        # Add strength based on Stochastic RSI position
        if signal_type == 'BUY':
            # Stronger in oversold region
            if current_k < self.config['lower_band']:
                strength += 0.3
            elif current_k < self.config['middle_band']:
                strength += 0.2
        elif signal_type == 'SELL':
            # Stronger in overbought region
            if current_k > self.config['upper_band']:
                strength += 0.3
            elif current_k > self.config['middle_band']:
                strength += 0.2

        # Add strength based on EMA separation
        ema_separation = abs(fast_ema.iloc[-1] - slow_ema.iloc[-1]) / slow_ema.iloc[-1]
        strength += min(ema_separation * 5, 0.2)  # Cap at 0.2

        return min(strength, 1.0)  # Cap at 1.0

    def generate_signals(self, token: str = None) -> dict:
        """
        Generate trading signals based on Trader XO Strategy

        Args:
            token (str): Specific token address to analyze (optional)

        Returns:
            dict: Signal data or None
        """
        try:
            # Get tokens to analyze
            tokens = [token] if token else MONITORED_TOKENS

            for token_address in tokens:
                cprint(f"\n🔍 Analyzing {token_address[:8]}... with Trader XO Strategy", "cyan")

                # Get market data
                df = n.get_data(
                    token_address,
                    days_back_4_data=self.config['days_back'],
                    timeframe=self.config['timeframe']
                )

                if df is None or df.empty or len(df) < self.config['ma_filter_length']:
                    cprint(f"⚠️ Insufficient data for {token_address[:8]}", "yellow")
                    continue

                # Calculate EMAs
                fast_ema = ta.ema(df['Close'], length=self.config['fast_ema'])
                slow_ema = ta.ema(df['Close'], length=self.config['slow_ema'])

                # Calculate Stochastic RSI
                k, d = self.calculate_stoch_rsi(df)

                # Calculate MA filter
                ma_filter = self.calculate_ma_filter(df)

                # Detect EMA crossovers
                bullish_cross, bearish_cross = self.detect_ema_crossover(fast_ema, slow_ema)

                # Initialize signal
                signal = {
                    'token': token_address,
                    'signal': 0,
                    'direction': 'NEUTRAL',
                    'metadata': {
                        'strategy': 'Trader XO',
                        'fast_ema': float(fast_ema.iloc[-1]),
                        'slow_ema': float(slow_ema.iloc[-1]),
                        'stoch_k': float(k.iloc[-1]),
                        'stoch_d': float(d.iloc[-1]),
                        'current_price': float(df['Close'].iloc[-1]),
                        'stop_loss_percent': self.config['stop_loss_percent'] if self.config['use_stop_loss'] else None
                    }
                }

                # Check for BUY signal
                if bullish_cross:
                    # Check MA filter
                    if self.check_ma_filter(df, ma_filter, 'BUY'):
                        # Check Stochastic RSI confirmation
                        stoch_confirmed = self.check_stoch_rsi_confirmation(k, d, 'BUY')

                        if stoch_confirmed:
                            signal_strength = self.calculate_signal_strength(k, d, fast_ema, slow_ema, 'BUY')
                            signal.update({
                                'signal': signal_strength,
                                'direction': 'BUY'
                            })
                            signal['metadata']['stoch_confirmed'] = True

                            # Calculate stop loss price
                            if self.config['use_stop_loss']:
                                stop_price = df['Close'].iloc[-1] * (1 - self.config['stop_loss_percent'] / 100)
                                signal['metadata']['stop_loss_price'] = float(stop_price)

                            cprint(f"🚀 BUY Signal Generated! Strength: {signal_strength:.2f}", "green")
                            return signal

                # Check for SELL signal
                elif bearish_cross:
                    # Check MA filter
                    if self.check_ma_filter(df, ma_filter, 'SELL'):
                        # Check Stochastic RSI confirmation
                        stoch_confirmed = self.check_stoch_rsi_confirmation(k, d, 'SELL')

                        if stoch_confirmed:
                            signal_strength = self.calculate_signal_strength(k, d, fast_ema, slow_ema, 'SELL')
                            signal.update({
                                'signal': signal_strength,
                                'direction': 'SELL'
                            })
                            signal['metadata']['stoch_confirmed'] = True

                            # Calculate stop loss price
                            if self.config['use_stop_loss']:
                                stop_price = df['Close'].iloc[-1] * (1 + self.config['stop_loss_percent'] / 100)
                                signal['metadata']['stop_loss_price'] = float(stop_price)

                            cprint(f"🔻 SELL Signal Generated! Strength: {signal_strength:.2f}", "red")
                            return signal

                # No clear signal for this token
                cprint(f"➖ No signal for {token_address[:8]}", "white")

            # No signals found
            return None

        except Exception as e:
            cprint(f"❌ Error generating signals: {str(e)}", "red")
            import traceback
            traceback.print_exc()
            return None


# Standalone execution for testing
if __name__ == "__main__":
    cprint("\n🌙 Moon Dev's Trader XO Strategy - Standalone Test", "cyan")
    cprint("=" * 60, "cyan")

    # Example configuration
    config = {
        'fast_ema': 12,
        'slow_ema': 25,
        'rsi_length': 14,
        'stoch_length': 14,
        'smooth_k': 3,
        'smooth_d': 3,
        'upper_band': 80,
        'middle_band': 50,
        'lower_band': 20,
        'ma_filter_type': 'EMA',  # Try: 'EMA', 'WMA', 'SMA', 'None'
        'ma_filter_length': 200,
        'stop_loss_percent': 7.0,
        'use_stop_loss': True,
        'timeframe': '15m',
        'days_back': 7
    }

    # Initialize strategy
    strategy = TraderXOStrategy(config=config)

    # Generate signals
    cprint("\n📊 Analyzing monitored tokens...", "yellow")
    signal = strategy.generate_signals()

    if signal:
        cprint("\n✅ Signal Generated:", "green")
        cprint(f"Token: {signal['token']}", "white")
        cprint(f"Direction: {signal['direction']}", "yellow")
        cprint(f"Strength: {signal['signal']:.2f}", "yellow")
        cprint(f"\nMetadata:", "cyan")
        for key, value in signal['metadata'].items():
            cprint(f"  {key}: {value}", "white")
    else:
        cprint("\n⚠️ No signals generated", "yellow")

    cprint("\n" + "=" * 60, "cyan")
