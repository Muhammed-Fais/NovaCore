from __future__ import annotations

from trading_framework.core.interfaces import RiskManager
from trading_framework.core.models import OrderRequest


class BasicRiskManager(RiskManager):
    def __init__(self, max_order_qty: float) -> None:
        self.max_order_qty = max_order_qty

    def validate(self, order: OrderRequest) -> tuple[bool, str]:
        if order.quantity <= 0:
            return False, "quantity must be positive"
        if order.quantity > self.max_order_qty:
            return False, f"quantity {order.quantity} exceeds max {self.max_order_qty}"
        return True, "ok"
