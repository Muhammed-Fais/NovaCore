from __future__ import annotations

from dataclasses import replace
from uuid import uuid4

from trading_framework.core.audit import JsonlAuditStore
from trading_framework.core.models import OrderRecord, OrderRequest, OrderResult, OrderStatus


class OrderLifecycleManager:
    def __init__(self, audit_store: JsonlAuditStore | None = None) -> None:
        self._audit_store = audit_store
        self._orders: dict[str, OrderRecord] = {}

    def create(self, order: OrderRequest) -> str:
        order_id = str(uuid4())
        strategy_id = order.strategy_id or "unknown"
        record = OrderRecord(
            order_id=order_id,
            strategy_id=strategy_id,
            symbol=order.symbol,
            side=order.side,
            requested_qty=order.quantity,
            status=OrderStatus.CREATED,
        )
        self._orders[order_id] = record
        self._emit("order_created", {"order": record})
        return order_id

    def mark_submitted(self, order_id: str, broker_order_id: str | None = None) -> None:
        record = self._orders[order_id]
        self._orders[order_id] = replace(record, status=OrderStatus.SUBMITTED, broker_order_id=broker_order_id)
        self._emit("order_submitted", {"order": self._orders[order_id]})

    def mark_risk_rejected(self, order_id: str, reason: str) -> None:
        record = self._orders[order_id]
        self._orders[order_id] = replace(record, status=OrderStatus.REJECTED_RISK, message=reason)
        self._emit("order_rejected_risk", {"order": self._orders[order_id]})

    def apply_broker_result(self, order_id: str, result: OrderResult, realized_pnl: float = 0.0) -> None:
        record = self._orders[order_id]
        filled_qty = float(result.filled_qty or 0.0)
        if result.accepted and filled_qty > 0:
            status = OrderStatus.FILLED
        elif result.accepted:
            status = OrderStatus.SUBMITTED
        else:
            status = OrderStatus.REJECTED_BROKER
        self._orders[order_id] = replace(
            record,
            status=status,
            broker_order_id=result.broker_order_id,
            filled_qty=filled_qty,
            fill_price=result.fill_price,
            realized_pnl=realized_pnl,
            message=result.message,
        )
        self._emit("order_broker_result", {"order": self._orders[order_id]})

    def get(self, order_id: str) -> OrderRecord:
        return self._orders[order_id]

    def all_orders(self) -> list[OrderRecord]:
        return list(self._orders.values())

    def open_broker_order_ids(self) -> set[str]:
        return {
            order.broker_order_id
            for order in self._orders.values()
            if order.status in {OrderStatus.SUBMITTED} and order.broker_order_id is not None
        }

    def _emit(self, event_type: str, payload: dict) -> None:
        if self._audit_store is not None:
            self._audit_store.append(event_type, payload)
