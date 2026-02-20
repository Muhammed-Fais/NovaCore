from __future__ import annotations

from dataclasses import replace
from dataclasses import dataclass
import logging
from typing import Iterable

from trading_framework.core.interfaces import BrokerAdapter, DataFeed, RiskManager, Strategy
from trading_framework.core.models import OrderResult, Signal
from trading_framework.core.order_lifecycle import OrderLifecycleManager
from trading_framework.core.portfolio import PortfolioState
from trading_framework.core.signal_mapper import signal_to_order
from trading_framework.core.trade_ledger import TradeLedger


@dataclass
class EngineStats:
    bars_processed: int = 0
    signals_received: int = 0
    orders_created: int = 0
    orders_submitted: int = 0
    orders_rejected_risk: int = 0
    orders_rejected_broker: int = 0


class TradingEngine:
    def __init__(
        self,
        data_feed: DataFeed,
        strategies: Iterable[Strategy],
        risk_manager: RiskManager,
        broker: BrokerAdapter,
        default_order_qty: float,
        portfolio: PortfolioState | None = None,
        lifecycle: OrderLifecycleManager | None = None,
        trade_ledger: TradeLedger | None = None,
    ) -> None:
        self._data_feed = data_feed
        self._strategies = list(strategies)
        self._risk_manager = risk_manager
        self._broker = broker
        self._default_order_qty = default_order_qty
        self._portfolio = portfolio
        self._lifecycle = lifecycle
        self._trade_ledger = trade_ledger
        self._stats = EngineStats()
        self._logger = logging.getLogger(self.__class__.__name__)

    @property
    def stats(self) -> EngineStats:
        return self._stats

    def run(self) -> None:
        for bar in self._data_feed.stream():
            self._stats.bars_processed += 1
            for strategy in self._strategies:
                signal = strategy.on_bar(bar)
                if signal is None:
                    continue

                self._stats.signals_received += 1
                self._handle_signal(signal, bar.close)

    def _handle_signal(self, signal: Signal, reference_price: float | None = None) -> OrderResult | None:
        order = signal_to_order(signal, quantity=self._default_order_qty)
        if reference_price is not None:
            order = replace(order, reference_price=reference_price)
        order_id: str | None = None
        if self._lifecycle is not None:
            order_id = self._lifecycle.create(order)
            self._stats.orders_created += 1
        valid, reason = self._risk_manager.validate(order)
        if not valid:
            self._stats.orders_rejected_risk += 1
            if self._lifecycle is not None and order_id is not None:
                self._lifecycle.mark_risk_rejected(order_id, reason)
            self._logger.warning("Order rejected by risk manager: %s", reason)
            return None

        if self._lifecycle is not None and order_id is not None:
            self._lifecycle.mark_submitted(order_id)
        result = self._broker.place_order(order)
        self._stats.orders_submitted += 1
        if not result.accepted:
            self._stats.orders_rejected_broker += 1
            self._logger.error("Broker rejected order: %s", result.message)
        realized_pnl = 0.0
        if (
            result.accepted
            and self._trade_ledger is not None
            and result.fill_price is not None
            and result.filled_qty is not None
            and order_id is not None
        ):
            fill_result = self._trade_ledger.record_fill(
                strategy_id=order.strategy_id or "unknown",
                symbol=order.symbol,
                side=order.side,
                quantity=result.filled_qty,
                price=result.fill_price,
                order_id=order_id,
                timestamp=signal.timestamp,
            )
            realized_pnl = fill_result.realized_pnl
        if self._lifecycle is not None and order_id is not None:
            self._lifecycle.apply_broker_result(order_id, result, realized_pnl=realized_pnl)
        if result.accepted and self._portfolio is not None and result.fill_price is not None and result.filled_qty is not None:
            self._portfolio.apply_fill(
                strategy_id=order.strategy_id or "unknown",
                symbol=order.symbol,
                side=order.side,
                quantity=result.filled_qty,
                fill_price=result.fill_price,
            )
        return result
