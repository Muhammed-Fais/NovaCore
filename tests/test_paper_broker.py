from __future__ import annotations

from trading_framework.brokers.paper import PaperBroker
from trading_framework.core.models import OrderRequest, Side


def test_paper_broker_records_orders():
    broker = PaperBroker()
    result = broker.place_order(OrderRequest(symbol="EURUSD", side=Side.BUY, quantity=0.1, reference_price=1.2))

    assert result.accepted
    assert result.filled_qty == 0.1
    assert result.fill_price == 1.2
    assert len(broker.submitted_orders) == 1
