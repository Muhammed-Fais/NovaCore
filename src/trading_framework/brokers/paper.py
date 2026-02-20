from __future__ import annotations

from dataclasses import dataclass, field
from typing import List
from uuid import uuid4

from trading_framework.core.interfaces import BrokerAdapter
from trading_framework.core.models import OrderRequest, OrderResult


@dataclass
class PaperBroker(BrokerAdapter):
    submitted_orders: List[OrderRequest] = field(default_factory=list)

    def place_order(self, order: OrderRequest) -> OrderResult:
        self.submitted_orders.append(order)
        fill_price = order.reference_price if order.reference_price is not None else 0.0
        return OrderResult(
            accepted=True,
            broker_order_id=str(uuid4()),
            message="paper fill",
            filled_qty=order.quantity,
            fill_price=fill_price,
        )
