from __future__ import annotations

from trading_framework.core.interfaces import RiskManager
from trading_framework.core.models import OrderRequest, Side
from trading_framework.core.portfolio import PortfolioState


class BasicRiskManager(RiskManager):
    def __init__(
        self,
        max_order_qty: float,
        portfolio: PortfolioState | None = None,
        max_symbol_net_qty: float | None = None,
        max_strategy_net_qty: float | None = None,
    ) -> None:
        self.max_order_qty = max_order_qty
        self.portfolio = portfolio
        self.max_symbol_net_qty = max_symbol_net_qty
        self.max_strategy_net_qty = max_strategy_net_qty

    def validate(self, order: OrderRequest) -> tuple[bool, str]:
        if order.quantity <= 0:
            return False, "quantity must be positive"
        if order.quantity > self.max_order_qty:
            return False, f"quantity {order.quantity} exceeds max {self.max_order_qty}"
        if self.portfolio is None:
            return True, "ok"

        signed_qty = order.quantity if order.side == Side.BUY else -order.quantity

        if self.max_symbol_net_qty is not None:
            symbol_projected = self.portfolio.net_qty_by_symbol(order.symbol) + signed_qty
            if abs(symbol_projected) > self.max_symbol_net_qty:
                return (
                    False,
                    f"symbol net qty {symbol_projected} exceeds max {self.max_symbol_net_qty} for {order.symbol}",
                )

        if self.max_strategy_net_qty is not None and order.strategy_id is not None:
            strategy_projected = self.portfolio.net_qty_by_strategy(order.strategy_id) + signed_qty
            if abs(strategy_projected) > self.max_strategy_net_qty:
                return (
                    False,
                    f"strategy net qty {strategy_projected} exceeds max {self.max_strategy_net_qty} for {order.strategy_id}",
                )
        return True, "ok"
