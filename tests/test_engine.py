from __future__ import annotations

from datetime import datetime, timedelta

from trading_framework.brokers.paper import PaperBroker
from trading_framework.core.engine import TradingEngine
from trading_framework.core.order_lifecycle import OrderLifecycleManager
from trading_framework.core.models import MarketDataBar, Signal, SignalAction
from trading_framework.core.portfolio import PortfolioState
from trading_framework.risk.basic import BasicRiskManager
from trading_framework.core.trade_ledger import TradeLedger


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
                close=1 + (i * 0.01),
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
    portfolio = PortfolioState()
    engine = TradingEngine(
        data_feed=StubFeed(),
        strategies=[OneShotStrategy()],
        risk_manager=BasicRiskManager(max_order_qty=1.0, portfolio=portfolio),
        broker=PaperBroker(),
        default_order_qty=0.2,
        portfolio=portfolio,
    )

    engine.run()

    assert engine.stats.bars_processed == 3
    assert engine.stats.signals_received == 1
    assert engine.stats.orders_submitted == 1
    pos = portfolio.get_position("oneshot", "EURUSD")
    assert pos.quantity == 0.2


class TwoShotStrategy:
    strategy_id = "twoshot"

    def __init__(self) -> None:
        self._count = 0

    def on_bar(self, bar):
        self._count += 1
        if self._count == 1:
            return Signal(
                strategy_id=self.strategy_id,
                symbol=bar.symbol,
                timestamp=bar.timestamp,
                action=SignalAction.ENTER_LONG,
            )
        if self._count == 2:
            return Signal(
                strategy_id=self.strategy_id,
                symbol=bar.symbol,
                timestamp=bar.timestamp,
                action=SignalAction.EXIT_LONG,
            )
        return None


def test_engine_tracks_per_order_realized_pnl():
    portfolio = PortfolioState()
    lifecycle = OrderLifecycleManager()
    ledger = TradeLedger()
    engine = TradingEngine(
        data_feed=StubFeed(),
        strategies=[TwoShotStrategy()],
        risk_manager=BasicRiskManager(max_order_qty=1.0, portfolio=portfolio),
        broker=PaperBroker(),
        default_order_qty=0.2,
        portfolio=portfolio,
        lifecycle=lifecycle,
        trade_ledger=ledger,
    )

    engine.run()

    orders = lifecycle.all_orders()
    assert len(orders) == 2
    assert orders[0].realized_pnl == 0.0
    assert orders[1].realized_pnl != 0.0
