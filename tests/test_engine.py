from __future__ import annotations

from datetime import datetime, timedelta

from trading_framework.brokers.paper import PaperBroker
from trading_framework.core.engine import TradingEngine
from trading_framework.core.models import MarketDataBar, Signal, SignalAction
from trading_framework.risk.basic import BasicRiskManager


class StubFeed:
    def stream(self):
        start = datetime(2025, 1, 1)
        for i in range(3):
            yield MarketDataBar(
                symbol="EURUSD",
                timestamp=start + timedelta(minutes=i),
                open=1,
                high=1,
                low=1,
                close=1,
                volume=1,
            )


class OneShotStrategy:
    strategy_id = "oneshot"

    def __init__(self) -> None:
        self._done = False

    def on_bar(self, bar):
        if self._done:
            return None
        self._done = True
        return Signal(
            strategy_id=self.strategy_id,
            symbol=bar.symbol,
            timestamp=bar.timestamp,
            action=SignalAction.ENTER_LONG,
        )


def test_engine_submits_order_for_signal():
    engine = TradingEngine(
        data_feed=StubFeed(),
        strategies=[OneShotStrategy()],
        risk_manager=BasicRiskManager(max_order_qty=1.0),
        broker=PaperBroker(),
        default_order_qty=0.2,
    )

    engine.run()

    assert engine.stats.bars_processed == 3
    assert engine.stats.signals_received == 1
    assert engine.stats.orders_submitted == 1
