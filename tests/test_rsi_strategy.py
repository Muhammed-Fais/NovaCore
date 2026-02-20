from __future__ import annotations

from datetime import datetime, timezone

from trading_framework.core.models import MarketDataBar, SignalAction
from trading_framework.strategies.rsi_reversion import RsiReversionStrategy


def _bar(idx: int, close: float) -> MarketDataBar:
    return MarketDataBar(
        symbol="EURUSD",
        timestamp=datetime(2025, 1, 1, 0, idx, tzinfo=timezone.utc),
        open=close,
        high=close,
        low=close,
        close=close,
        volume=1.0,
    )


def test_rsi_reversion_generates_entry_and_exit():
    strategy = RsiReversionStrategy(period=3, oversold=25, overbought=75)

    closes = [100, 99, 98, 97, 98, 99, 100, 101]
    signals = [strategy.on_bar(_bar(i, c)) for i, c in enumerate(closes)]
    actions = [s.action for s in signals if s is not None]

    assert SignalAction.ENTER_LONG in actions
    assert SignalAction.EXIT_LONG in actions
