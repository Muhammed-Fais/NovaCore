from __future__ import annotations

from trading_framework.core.models import BrokerOpenOrder, OrderRequest, Side
from trading_framework.core.order_lifecycle import OrderLifecycleManager
from trading_framework.core.reconciliation import Reconciler


def test_reconciliation_detects_missing_and_unknown_orders():
    lifecycle = OrderLifecycleManager()
    order_id = lifecycle.create(OrderRequest(symbol="EURUSD", side=Side.BUY, quantity=0.1, strategy_id="s1"))
    lifecycle.mark_submitted(order_id, broker_order_id="br-expected")

    report = Reconciler(lifecycle).reconcile_open_orders(
        [
            BrokerOpenOrder(broker_order_id="br-unknown", symbol="EURUSD", side=Side.BUY, quantity=0.1),
        ]
    )

    assert report.missing_in_broker == ["br-expected"]
    assert report.unknown_in_framework == ["br-unknown"]
