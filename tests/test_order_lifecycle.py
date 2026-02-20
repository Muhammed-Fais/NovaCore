from __future__ import annotations

from trading_framework.core.models import OrderRequest, OrderResult, OrderStatus, Side
from trading_framework.core.order_lifecycle import OrderLifecycleManager


def test_order_lifecycle_fill_transition():
    lifecycle = OrderLifecycleManager()
    request = OrderRequest(symbol="EURUSD", side=Side.BUY, quantity=0.2, strategy_id="s1")

    order_id = lifecycle.create(request)
    lifecycle.mark_submitted(order_id)
    lifecycle.apply_broker_result(
        order_id,
        OrderResult(accepted=True, broker_order_id="br-1", message="ok", filled_qty=0.2, fill_price=1.1),
    )

    record = lifecycle.get(order_id)
    assert record.status == OrderStatus.FILLED
    assert record.broker_order_id == "br-1"
    assert record.filled_qty == 0.2
    assert record.fill_price == 1.1


def test_order_lifecycle_risk_rejection_transition():
    lifecycle = OrderLifecycleManager()
    request = OrderRequest(symbol="EURUSD", side=Side.SELL, quantity=0.2, strategy_id="s1")

    order_id = lifecycle.create(request)
    lifecycle.mark_risk_rejected(order_id, "too large")

    record = lifecycle.get(order_id)
    assert record.status == OrderStatus.REJECTED_RISK
    assert "too large" in record.message
