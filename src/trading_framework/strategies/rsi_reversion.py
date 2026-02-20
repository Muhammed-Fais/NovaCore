from __future__ import annotations

from collections import deque

from trading_framework.core.models import MarketDataBar, Signal, SignalAction


class RsiReversionStrategy:
    strategy_id = "rsi_reversion"

    def __init__(self, period: int = 14, oversold: float = 30.0, overbought: float = 70.0) -> None:
        if period < 2:
            raise ValueError("period must be >= 2")
        if not 0 < oversold < overbought < 100:
            raise ValueError("Expected 0 < oversold < overbought < 100")
        self.period = period
        self.oversold = oversold
        self.overbought = overbought
        self._closes = deque(maxlen=period + 1)
        self._in_long = False

    def on_bar(self, bar: MarketDataBar) -> Signal | None:
        self._closes.append(bar.close)
        if len(self._closes) < self.period + 1:
            return None

        rsi = self._compute_rsi()
        if not self._in_long and rsi <= self.oversold:
            self._in_long = True
            return Signal(
                strategy_id=self.strategy_id,
                symbol=bar.symbol,
                timestamp=bar.timestamp,
                action=SignalAction.ENTER_LONG,
                metadata={"rsi": rsi, "period": self.period},
            )

        if self._in_long and rsi >= self.overbought:
            self._in_long = False
            return Signal(
                strategy_id=self.strategy_id,
                symbol=bar.symbol,
                timestamp=bar.timestamp,
                action=SignalAction.EXIT_LONG,
                metadata={"rsi": rsi, "period": self.period},
            )

        return None

    def _compute_rsi(self) -> float:
        gains = 0.0
        losses = 0.0
        closes = list(self._closes)
        for idx in range(1, len(closes)):
            change = closes[idx] - closes[idx - 1]
            if change > 0:
                gains += change
            else:
                losses -= change

        avg_gain = gains / self.period
        avg_loss = losses / self.period
        if avg_loss == 0:
            return 100.0
        rs = avg_gain / avg_loss
        return 100.0 - (100.0 / (1.0 + rs))
