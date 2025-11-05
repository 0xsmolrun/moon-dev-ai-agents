# 🚀 Trader XO Strategy - Quick Start Guide

## 30-Second Start

```bash
# Test the strategy (no trading)
python src/strategies/trader_xo_strategy.py

# Run the agent once
python src/agents/trader_xo_agent.py --once

# Run in continuous loop
python src/agents/trader_xo_agent.py
```

## What It Does

Trader XO combines 3 indicators for high-probability trades:
1. **EMA Crossover** (12/25) - Primary signal
2. **Stochastic RSI** - Momentum confirmation
3. **200 EMA Filter** - Trend filter

**BUY** = Fast EMA crosses above Slow EMA + Stochastic confirmation + Price > 200 EMA
**SELL** = Fast EMA crosses below Slow EMA + Stochastic confirmation + Price < 200 EMA

## Key Features

✅ Automated signal generation
✅ Built-in 7% stop loss
✅ Signal strength scoring (0-1)
✅ Works with Solana, Hyperliquid, and other exchanges
✅ Standalone or integrated with main orchestrator

## Configuration Quick Edit

Edit `src/agents/trader_xo_agent.py` (bottom):

```python
custom_config = {
    'fast_ema': 12,              # Make smaller = more signals
    'slow_ema': 25,              # Make larger = fewer signals
    'ma_filter_type': 'EMA',     # Options: 'EMA', 'SMA', 'WMA', 'None'
    'stop_loss_percent': 7.0,    # Stop loss %
    'timeframe': '15m',          # '1m', '5m', '15m', '1H', '4H', '1D'
}
```

## Safety First

Before running with real money:

1. **Set EXECUTE_TRADES = False** in `src/config.py` for paper trading
2. **Adjust position sizing** via `usd_size` and `MAX_POSITION_PERCENTAGE`
3. **Set risk limits**: `MAX_LOSS_USD`, `MINIMUM_BALANCE_USD`
4. **Test on historical data** first

## Signal Output Example

```
🔍 Analyzing EPjFWdd5... with Trader XO Strategy
🚀 BUY Signal Generated! Strength: 0.85

Token: EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v
Direction: BUY
Strength: 0.85
Stop Loss: $40.13 (7.0% below entry)

Fast EMA: 42.5
Slow EMA: 41.2
Stochastic K: 35.7
Stochastic D: 30.2
```

## Common Tweaks

### More Aggressive (More Signals)
```python
'fast_ema': 8,
'slow_ema': 17,
'ma_filter_type': 'None',  # Disable trend filter
```

### More Conservative (Fewer, Higher Quality)
```python
'fast_ema': 21,
'slow_ema': 50,
'ma_filter_length': 200,
'ma_filter_type': 'EMA',  # Enable trend filter
```

### Day Trading Setup
```python
'timeframe': '5m',
'fast_ema': 9,
'slow_ema': 21,
'days_back': 3,
```

### Swing Trading Setup
```python
'timeframe': '4H',
'fast_ema': 12,
'slow_ema': 26,
'days_back': 30,
```

## Files You Need to Know

| File | Purpose |
|------|---------|
| `src/strategies/trader_xo_strategy.py` | Core strategy logic |
| `src/agents/trader_xo_agent.py` | Automated trading agent |
| `src/config.py` | Global settings (risk, tokens, exchange) |
| `TRADER_XO_INTEGRATION.md` | Full documentation |

## Monitoring Your Trades

The agent shows:
- 🟢 Green = BUY signals, successful operations
- 🔴 Red = SELL signals, errors
- 🟡 Yellow = Warnings, info
- 📊 Real-time position sizing
- 💰 Current vs. target positions
- ✅ Trade execution confirmation

## Integration Options

### Option 1: Standalone (Simplest)
```bash
python src/agents/trader_xo_agent.py
```

### Option 2: With Strategy Agent
Edit `src/agents/strategy_agent.py`:
```python
from src.strategies.custom.trader_xo_custom import TraderXOCustom
self.enabled_strategies.append(TraderXOCustom())
```

### Option 3: Main Orchestrator
Edit `src/main.py`:
```python
ACTIVE_AGENTS = {
    "trader_xo_agent": True,
    # ... other agents
}
```

## Troubleshooting

**No signals?**
→ Market may be ranging. Try shorter EMAs or disable MA filter.

**Too many signals?**
→ Use longer EMAs or enable MA filter for trend confirmation.

**"Insufficient data" error?**
→ Increase `days_back` parameter (need 200+ bars for 200 EMA).

**Import errors?**
→ Run: `pip install -r requirements.txt`

## Next Steps

1. ✅ Run test mode: `python src/strategies/trader_xo_strategy.py`
2. ✅ Review signals generated
3. ✅ Adjust parameters if needed
4. ✅ Enable in strategy agent or run standalone
5. ✅ Monitor performance and iterate

## Full Documentation

See `TRADER_XO_INTEGRATION.md` for:
- Complete parameter reference
- Signal strength calculation details
- Advanced configuration
- Backtesting guide
- Integration patterns

---

**Happy Trading! 🌙**

*Remember: Test with paper trading first. Never risk more than you can afford to lose.*
