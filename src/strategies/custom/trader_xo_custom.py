"""
🌙 Moon Dev's Trader XO Custom Strategy Wrapper
This wrapper integrates the Trader XO Strategy into the strategy agent
"""

from src.strategies.trader_xo_strategy import TraderXOStrategy
from src.strategies.base_strategy import BaseStrategy


class TraderXOCustom(BaseStrategy):
    def __init__(self):
        """Initialize Trader XO Custom Strategy with default configuration"""
        super().__init__("Trader XO Strategy")

        # Configure the strategy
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
            'ma_filter_type': 'EMA',  # 'EMA', 'WMA', 'SMA', 'None'
            'ma_filter_length': 200,
            'stop_loss_percent': 7.0,
            'use_stop_loss': True,
            'timeframe': '15m',
            'days_back': 7
        }

        # Initialize the actual strategy
        self.strategy = TraderXOStrategy(config=config)

    def generate_signals(self, token: str = None) -> dict:
        """
        Generate trading signals using Trader XO Strategy

        Args:
            token (str): Optional token address

        Returns:
            dict: Signal dictionary compatible with strategy agent
        """
        return self.strategy.generate_signals(token=token)


# For backwards compatibility and easy import
TraderXO = TraderXOCustom
