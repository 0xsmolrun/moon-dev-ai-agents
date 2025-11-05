"""
🌙 Moon Dev's Trader XO Agent
Automated trading agent using Trader XO Strategy
Based on @btc_charlie's Trader XO Strategy - MPL 2.0 License
"""

import sys
import os
import time
import pandas as pd
from termcolor import cprint
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import *
from src.strategies.trader_xo_strategy import TraderXOStrategy
from src import nice_funcs as n

# Try to import exchange manager
try:
    from src.exchange_manager import ExchangeManager
    USE_EXCHANGE_MANAGER = True
except ImportError:
    USE_EXCHANGE_MANAGER = False


class TraderXOAgent:
    def __init__(self, config: dict = None):
        """
        Initialize the Trader XO Agent

        Args:
            config (dict): Strategy configuration (optional)
        """
        cprint("\n" + "=" * 80, "cyan")
        cprint("🌙 Moon Dev's Trader XO Agent - Initializing...", "cyan", attrs=['bold'])
        cprint("=" * 80, "cyan")

        # Initialize strategy
        self.strategy = TraderXOStrategy(config=config)
        cprint(f"✅ Strategy initialized: {self.strategy.name}", "green")

        # Initialize exchange manager if available
        if USE_EXCHANGE_MANAGER:
            self.em = ExchangeManager()
            cprint(f"✅ Using ExchangeManager for {EXCHANGE}", "green")
        else:
            self.em = None
            cprint("✅ Using direct nice_funcs", "green")

        # Show monitored tokens
        cprint("\n🎯 Monitored Tokens:", "yellow", attrs=['bold'])
        if EXCHANGE in ["ASTER", "HYPERLIQUID"]:
            tokens = SYMBOLS
            cprint(f"🏦 Exchange: {EXCHANGE} (using symbols)", "cyan")
        else:
            tokens = MONITORED_TOKENS
            cprint(f"🏦 Exchange: SOLANA (using contract addresses)", "cyan")

        for i, token in enumerate(tokens, 1):
            token_display = token[:8] + "..." if len(token) > 8 else token
            cprint(f"   {i}. {token_display}", "cyan")

        # Show configuration
        cprint("\n⚙️ Strategy Configuration:", "yellow", attrs=['bold'])
        cprint(f"   Fast EMA: {self.strategy.config['fast_ema']}", "white")
        cprint(f"   Slow EMA: {self.strategy.config['slow_ema']}", "white")
        cprint(f"   RSI Length: {self.strategy.config['rsi_length']}", "white")
        cprint(f"   Stoch Length: {self.strategy.config['stoch_length']}", "white")
        cprint(f"   MA Filter: {self.strategy.config['ma_filter_type']} ({self.strategy.config['ma_filter_length']})", "white")
        cprint(f"   Stop Loss: {self.strategy.config['stop_loss_percent']}% (enabled: {self.strategy.config['use_stop_loss']})", "white")
        cprint(f"   Timeframe: {self.strategy.config['timeframe']}", "white")

        cprint("\n✅ Trader XO Agent initialized and ready!", "green", attrs=['bold'])
        cprint("=" * 80 + "\n", "cyan")

        # Track signals history
        self.signals_history = []

    def execute_signal(self, signal: dict):
        """
        Execute a trading signal

        Args:
            signal (dict): Signal dictionary from strategy
        """
        try:
            token = signal.get('token')
            direction = signal.get('direction')
            strength = signal.get('signal', 0)
            metadata = signal.get('metadata', {})

            if not token or direction == 'NEUTRAL':
                cprint("⚠️ No actionable signal to execute", "yellow")
                return

            cprint(f"\n{'=' * 80}", "cyan")
            cprint(f"🚀 EXECUTING SIGNAL", "cyan", attrs=['bold'])
            cprint(f"{'=' * 80}", "cyan")
            cprint(f"Token: {token[:8]}...", "white")
            cprint(f"Direction: {direction}", "yellow", attrs=['bold'])
            cprint(f"Strength: {strength:.2f}", "yellow")
            cprint(f"Stop Loss: {metadata.get('stop_loss_price', 'N/A')}", "yellow")

            # Skip excluded tokens
            if token in EXCLUDED_TOKENS:
                cprint(f"💵 Skipping {token} (excluded token)", "yellow")
                return

            # Calculate position size
            max_position = usd_size * (MAX_POSITION_PERCENTAGE / 100)
            target_size = max_position * strength

            cprint(f"\n💰 Position Sizing:", "cyan")
            cprint(f"   Max Position: ${max_position:.2f}", "white")
            cprint(f"   Target Size: ${target_size:.2f}", "white")

            # Get current position
            if self.em:
                current_position = self.em.get_token_balance_usd(token)
            else:
                current_position = n.get_token_balance_usd(token) if hasattr(n, 'get_token_balance_usd') else 0

            cprint(f"   Current Position: ${current_position:.2f}", "white")

            # Execute based on direction
            if direction == 'BUY':
                if current_position < target_size:
                    size_to_buy = target_size - current_position
                    cprint(f"\n✅ Executing BUY of ${size_to_buy:.2f}", "green", attrs=['bold'])

                    if EXECUTE_TRADES:
                        if self.em:
                            self.em.ai_entry(token, target_size)
                        else:
                            n.ai_entry(token, target_size) if hasattr(n, 'ai_entry') else None
                        cprint("✅ BUY order executed!", "green")
                    else:
                        cprint("⚠️ EXECUTE_TRADES is False - simulated execution only", "yellow")
                else:
                    cprint("⏸️ Position already at or above target size - no action needed", "yellow")

            elif direction == 'SELL':
                if current_position > 0:
                    cprint(f"\n❌ Executing SELL of ${current_position:.2f}", "red", attrs=['bold'])

                    if EXECUTE_TRADES:
                        if self.em:
                            self.em.chunk_kill(token)
                        else:
                            n.chunk_kill(token, max_usd_order_size, slippage) if hasattr(n, 'chunk_kill') else None
                        cprint("✅ SELL order executed!", "green")
                    else:
                        cprint("⚠️ EXECUTE_TRADES is False - simulated execution only", "yellow")
                else:
                    cprint("⏸️ No position to sell - no action needed", "yellow")

            # Log the signal
            self.signals_history.append({
                'timestamp': datetime.now(),
                'token': token,
                'direction': direction,
                'strength': strength,
                'executed': EXECUTE_TRADES
            })

            cprint(f"\n{'=' * 80}\n", "cyan")

        except Exception as e:
            cprint(f"❌ Error executing signal: {str(e)}", "red")
            import traceback
            traceback.print_exc()

    def run_once(self):
        """Run the agent once to analyze all monitored tokens"""
        try:
            cprint("\n" + "=" * 80, "cyan")
            cprint(f"🔍 Trader XO Agent - Running Analysis", "cyan", attrs=['bold'])
            cprint(f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", "cyan")
            cprint("=" * 80 + "\n", "cyan")

            # Get tokens to analyze
            if EXCHANGE in ["ASTER", "HYPERLIQUID"]:
                tokens = SYMBOLS
            else:
                tokens = MONITORED_TOKENS

            signals_found = 0

            # Analyze each token
            for token in tokens:
                signal = self.strategy.generate_signals(token=token)

                if signal and signal['direction'] != 'NEUTRAL':
                    signals_found += 1
                    self.execute_signal(signal)
                    time.sleep(2)  # Small delay between trades

            # Summary
            cprint("\n" + "=" * 80, "cyan")
            cprint(f"📊 Analysis Complete", "cyan", attrs=['bold'])
            cprint("=" * 80, "cyan")
            cprint(f"Tokens Analyzed: {len(tokens)}", "white")
            cprint(f"Signals Found: {signals_found}", "yellow")
            cprint(f"Total Signals in History: {len(self.signals_history)}", "white")
            cprint("=" * 80 + "\n", "cyan")

        except Exception as e:
            cprint(f"❌ Error in run_once: {str(e)}", "red")
            import traceback
            traceback.print_exc()

    def run_loop(self, sleep_minutes: int = None):
        """
        Run the agent in a continuous loop

        Args:
            sleep_minutes (int): Minutes to sleep between runs (defaults to config)
        """
        if sleep_minutes is None:
            sleep_minutes = SLEEP_BETWEEN_RUNS_MINUTES

        cprint(f"\n🔄 Starting continuous loop (sleeping {sleep_minutes} minutes between runs)", "green", attrs=['bold'])
        cprint("Press Ctrl+C to stop\n", "yellow")

        try:
            while True:
                self.run_once()

                cprint(f"\n💤 Sleeping for {sleep_minutes} minutes...", "yellow")
                cprint(f"Next run at: {(datetime.now() + pd.Timedelta(minutes=sleep_minutes)).strftime('%Y-%m-%d %H:%M:%S')}\n", "yellow")

                time.sleep(sleep_minutes * 60)

        except KeyboardInterrupt:
            cprint("\n\n⚠️ Trader XO Agent stopped by user", "yellow")
            cprint("=" * 80, "cyan")
            cprint("📊 Final Statistics:", "cyan", attrs=['bold'])
            cprint(f"Total Signals Generated: {len(self.signals_history)}", "white")
            cprint("=" * 80 + "\n", "cyan")


# Standalone execution
if __name__ == "__main__":
    # Custom configuration (optional)
    custom_config = {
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

    # Initialize agent
    agent = TraderXOAgent(config=custom_config)

    # Run mode
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == '--once':
        # Run once
        agent.run_once()
    else:
        # Run in loop
        agent.run_loop()
