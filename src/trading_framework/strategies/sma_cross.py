from __future__ import annotations

from collections import deque

from trading_framework.core.models import MarketDataBar, Signal, SignalAction


class SmaCrossStrategy:
    strategy_id = "sma_cross"

    def __init__(self, fast: int = 5, slow: int = 20) -> None:
        if fast >= slow:
            raise ValueError("fast must be less than slow")
        self.fast = fast
        self.slow = slow
        self._window = deque(maxlen=slow)
        self._in_long = False

    def on_bar(self, bar: MarketDataBar) -> Signal | None:
        self._window.append(bar.close)
        if len(self._window) < self.slow:
            return None

        fast_sma = sum(list(self._window)[-self.fast :]) / self.fast
        slow_sma = sum(self._window) / self.slow

        if fast_sma > slow_sma and not self._in_long:
            self._in_long = True
            return Signal(
                strategy_id=self.strategy_id,
                symbol=bar.symbol,
                timestamp=bar.timestamp,
                action=SignalAction.ENTER_LONG,
                metadata={"fast_sma": fast_sma, "slow_sma": slow_sma},
            )

        if fast_sma < slow_sma and self._in_long:
            self._in_long = False
            return Signal(
                strategy_id=self.strategy_id,
                symbol=bar.symbol,
                timestamp=bar.timestamp,
                action=SignalAction.EXIT_LONG,
                metadata={"fast_sma": fast_sma, "slow_sma": slow_sma},
            )

        return None
