# 🌙 Trader XO Strategy Integration Guide

## Overview

This document describes the integration of the **Trader XO Strategy** into the Moon Dev AI Agents trading system. The strategy is based on [@btc_charlie's Trader XO Strategy](https://www.tradingview.com/script/xxx/) and is licensed under MPL 2.0.

## What is Trader XO Strategy?

Trader XO is an enhanced EMA crossover strategy that combines:
- **Fast/Slow EMA Crossovers** for trend detection
- **Stochastic RSI** for momentum confirmation
- **MA Filter** (EMA/WMA/SMA) to filter trades with the trend
- **Support/Resistance Levels** (monthly/weekly open/close)
- **Configurable Stop Loss** for risk management

## Strategy Components

### 1. EMA Crossover (Primary Signal)
- **Fast EMA**: Default 12 periods
- **Slow EMA**: Default 25 periods
- **BUY Signal**: Fast EMA crosses above Slow EMA
- **SELL Signal**: Fast EMA crosses below Slow EMA

### 2. Stochastic RSI (Confirmation)
- **RSI Length**: 14 periods
- **Stochastic Length**: 14 periods
- **K Smoothing**: 3 periods
- **D Smoothing**: 3 periods
- **Bands**: Upper (80), Middle (50), Lower (20)

**Confirmation Logic**:
- **Bullish**: K crosses above D in oversold/below middle band
- **Bearish**: K crosses below D in overbought/above middle band

### 3. MA Filter (Optional Trend Filter)
- **Types**: EMA, WMA, SMA, or None
- **Default**: 200-period EMA
- **BUY Requirement**: Price must be above MA
- **SELL Requirement**: Price must be below MA

### 4. Stop Loss
- **Default**: 7% from entry price
- **Configurable**: Can be adjusted or disabled
- **Dynamic**: Calculated per trade based on entry price

## Files Created

### Core Strategy Files

1. **`src/strategies/trader_xo_strategy.py`** (471 lines)
   - Main strategy implementation
   - Full EMA, Stochastic RSI, and MA filter logic
   - Signal generation and strength calculation
   - Standalone executable for testing

2. **`src/strategies/custom/trader_xo_custom.py`** (48 lines)
   - Wrapper for integration with strategy agent
   - Configurable parameters
   - Compatible with existing strategy framework

3. **`src/agents/trader_xo_agent.py`** (329 lines)
   - Dedicated agent for Trader XO strategy
   - Autonomous trading loop
   - Signal execution and position management
   - Comprehensive logging and monitoring

## Usage

### Method 1: Standalone Strategy Testing

Test the strategy without executing trades:

```bash
python src/strategies/trader_xo_strategy.py
```

This will:
- Analyze all monitored tokens
- Generate signals based on Trader XO logic
- Display signal details without executing trades

### Method 2: Dedicated Trader XO Agent

Run the dedicated agent for autonomous trading:

```bash
# Run once (single analysis cycle)
python src/agents/trader_xo_agent.py --once

# Run in continuous loop
python src/agents/trader_xo_agent.py
```

The agent will:
- Analyze all monitored tokens every N minutes (configurable)
- Generate and execute signals automatically
- Manage positions with stop losses
- Log all activity with colored output

### Method 3: Integration with Strategy Agent

Add to `src/agents/strategy_agent.py`:

```python
from src.strategies.custom.trader_xo_custom import TraderXOCustom

# In __init__:
self.enabled_strategies.append(TraderXOCustom())
```

Then run the strategy agent:

```bash
python src/agents/strategy_agent.py
```

### Method 4: Integration with Main Orchestrator

Edit `src/main.py` and add to `ACTIVE_AGENTS`:

```python
ACTIVE_AGENTS = {
    "risk_agent": True,
    "trader_xo_agent": True,  # Add this line
    "trading_agent": False,
    # ... other agents
}
```

Then run:

```bash
python src/main.py
```

## Configuration

### Default Configuration

```python
config = {
    'fast_ema': 12,              # Fast EMA period
    'slow_ema': 25,              # Slow EMA period
    'rsi_length': 14,            # RSI calculation period
    'stoch_length': 14,          # Stochastic period
    'smooth_k': 3,               # K line smoothing
    'smooth_d': 3,               # D line smoothing
    'upper_band': 80,            # Overbought level
    'middle_band': 50,           # Middle level
    'lower_band': 20,            # Oversold level
    'ma_filter_type': 'EMA',     # 'EMA', 'WMA', 'SMA', 'None'
    'ma_filter_length': 200,     # MA filter period
    'stop_loss_percent': 7.0,    # Stop loss percentage
    'use_stop_loss': True,       # Enable/disable stop loss
    'timeframe': '15m',          # Candle timeframe
    'days_back': 7               # Days of historical data
}
```

### Customizing Parameters

#### In Standalone Strategy:

Edit `trader_xo_strategy.py` (bottom of file):

```python
config = {
    'fast_ema': 10,              # Faster EMA
    'slow_ema': 20,              # Faster slow EMA
    'ma_filter_type': 'SMA',     # Use SMA instead
    'stop_loss_percent': 5.0,    # Tighter stop loss
}
```

#### In Trader XO Agent:

Edit `trader_xo_agent.py` (bottom of file):

```python
custom_config = {
    'fast_ema': 12,
    'slow_ema': 25,
    # ... your custom settings
}
```

#### In Custom Strategy Wrapper:

Edit `trader_xo_custom.py`:

```python
config = {
    # Your custom configuration
}
```

## Signal Output Format

The strategy returns signals in this format:

```python
{
    'token': 'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v',
    'signal': 0.85,  # Strength (0-1)
    'direction': 'BUY',  # 'BUY', 'SELL', or 'NEUTRAL'
    'metadata': {
        'strategy': 'Trader XO',
        'fast_ema': 42.5,
        'slow_ema': 41.2,
        'stoch_k': 35.7,
        'stoch_d': 30.2,
        'current_price': 43.15,
        'stop_loss_price': 40.13,
        'stop_loss_percent': 7.0,
        'stoch_confirmed': True
    }
}
```

## Signal Strength Calculation

Signal strength (0-1) is calculated based on:

1. **Base Strength**: 0.5 for any EMA crossover
2. **Stochastic RSI Position**:
   - BUY: +0.3 if in oversold (<20), +0.2 if below middle (<50)
   - SELL: +0.3 if in overbought (>80), +0.2 if above middle (>50)
3. **EMA Separation**: Up to +0.2 based on distance between EMAs

**Maximum strength**: 1.0

## Trade Execution Logic

### BUY Signal Execution:
1. EMA crossover detected (fast crosses above slow)
2. Stochastic RSI confirms (K crosses above D in favorable zone)
3. MA filter passes (price > MA, if enabled)
4. Calculate position size based on signal strength
5. Execute buy if current position < target position
6. Set stop loss at entry price - stop_loss_percent

### SELL Signal Execution:
1. EMA crossover detected (fast crosses below slow)
2. Stochastic RSI confirms (K crosses below D in favorable zone)
3. MA filter passes (price < MA, if enabled)
4. Close entire position
5. Stop loss at entry price + stop_loss_percent (if short allowed)

## Risk Management

### Position Sizing
- **Max Position**: `usd_size * (MAX_POSITION_PERCENTAGE / 100)`
- **Target Size**: `max_position * signal_strength`
- Example: $10,000 portfolio, 10% max, 0.8 strength = $800 position

### Stop Loss
- **Default**: 7% from entry price
- **Calculation**: Entry price × (1 ± stop_loss_percent/100)
- **Stored in signal metadata** for tracking

### MA Filter Protection
- Only takes BUY signals when price is above the long-term MA
- Only takes SELL signals when price is below the long-term MA
- Helps avoid counter-trend trades

## Performance Optimization

### Data Requirements
- **Minimum bars**: 200+ (for 200-period MA filter)
- **Recommended**: 7 days of 15m data = ~672 bars
- **Timeframe**: 15m default (adjustable to 1m, 5m, 1H, 4H, 1D)

### Computational Efficiency
- EMA calculations: O(n) using pandas_ta
- Stochastic RSI: O(n) with rolling windows
- Signal generation: ~1-2 seconds per token
- Parallel processing: Can analyze multiple tokens

## Monitoring and Logging

The Trader XO agent provides comprehensive logging:

### Color-Coded Output:
- 🟢 **Green**: Successful operations, BUY signals
- 🔴 **Red**: SELL signals, errors
- 🟡 **Yellow**: Warnings, neutral information
- 🔵 **Cyan**: Headers, informational messages
- ⚪ **White**: Data details

### Logged Information:
- Token analysis start/completion
- EMA values and crossovers
- Stochastic RSI levels
- Signal generation with strength
- Position sizing calculations
- Trade execution confirmation
- Stop loss prices

## Backtesting

To backtest the Trader XO strategy:

1. **Prepare OHLCV data**: CSV with columns [Datetime, Open, High, Low, Close, Volume]
2. **Use backtesting.py library** (as per CLAUDE.md guidelines)
3. **Sample data location**: `/src/data/rbi/BTC-USD-15m.csv`

Example backtest structure:

```python
from backtesting import Backtest, Strategy
from src.strategies.trader_xo_strategy import TraderXOStrategy
import pandas as pd

# Load your OHLCV data
data = pd.read_csv('src/data/rbi/BTC-USD-15m.csv')

# Convert to format expected by backtesting.py
# ... data preparation ...

# Run backtest
# Note: You'll need to adapt TraderXOStrategy to backtesting.py format
```

## Troubleshooting

### Common Issues

#### 1. "Insufficient data for analysis"
- **Cause**: Not enough historical bars for MA filter
- **Solution**: Increase `days_back` parameter or reduce `ma_filter_length`

#### 2. "No signals generated"
- **Cause**: No EMA crossovers or Stochastic confirmation
- **Solution**: Check market conditions, adjust EMA periods for more sensitivity

#### 3. "Position already at target size"
- **Cause**: Signal generated but position already sized correctly
- **Solution**: Normal behavior, no action needed

#### 4. "Import errors"
- **Cause**: Missing dependencies or path issues
- **Solution**: Ensure all packages installed: `pip install -r requirements.txt`

### Debug Mode

Enable verbose logging by editing the strategy:

```python
# In trader_xo_strategy.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Integration with Other Agents

### Risk Agent Integration
The Trader XO agent respects risk limits from `src/config.py`:
- `MAX_LOSS_USD`: Circuit breaker for max loss
- `MAX_POSITION_PERCENTAGE`: Per-token position limit
- `MINIMUM_BALANCE_USD`: Minimum account balance

### Sentiment Agent Integration
Combine Trader XO signals with sentiment analysis:

```python
# In main.py orchestrator
trader_xo_signal = trader_xo_agent.run_once()
sentiment_score = sentiment_agent.analyze_token(token)

# Only execute if both agree
if trader_xo_signal['direction'] == 'BUY' and sentiment_score > 0.7:
    execute_trade(trader_xo_signal)
```

## Advanced Features

### Dynamic Parameter Tuning
Adjust parameters based on market volatility:

```python
# Example: Adaptive EMA periods
volatility = calculate_volatility(data)
if volatility > threshold:
    config['fast_ema'] = 8   # Faster in volatile markets
    config['slow_ema'] = 17
else:
    config['fast_ema'] = 12  # Slower in calm markets
    config['slow_ema'] = 25
```

### Multi-Timeframe Analysis
Run strategy on multiple timeframes:

```python
# Analyze on 15m, 1H, 4H
timeframes = ['15m', '1H', '4H']
signals = []
for tf in timeframes:
    config['timeframe'] = tf
    signal = strategy.generate_signals(token)
    signals.append(signal)

# Combine signals (all must agree)
if all(s['direction'] == 'BUY' for s in signals):
    execute_trade()
```

## License

The Trader XO Strategy implementation is based on [@btc_charlie's work](https://www.tradingview.com/u/btc_charlie/) and is subject to the **Mozilla Public License 2.0**.

Original Pine Script: [@btc_charlie / @TheParagonGrp](https://www.tradingview.com/)

## Credits

- **Original Strategy**: @btc_charlie / @TheParagonGrp
- **Pine Script Version**: TradingView
- **Python Implementation**: Moon Dev AI Agents
- **License**: Mozilla Public License 2.0

## Support

For issues, questions, or contributions:
1. Check the troubleshooting section above
2. Review the code comments in the strategy files
3. Consult the main project README
4. Join the Moon Dev Discord community

---

**Remember**: This is an experimental trading system. Always test thoroughly with paper trading before using real funds. Past performance does not guarantee future results. 🌙
