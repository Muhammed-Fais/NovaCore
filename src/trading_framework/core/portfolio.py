from __future__ import annotations

from dataclasses import dataclass

from trading_framework.core.models import Side


@dataclass
class PositionState:
    quantity: float = 0.0
    avg_price: float = 0.0
    realized_pnl: float = 0.0


class PortfolioState:
    """Tracks positions and realized PnL per (strategy_id, symbol)."""

    def __init__(self) -> None:
        self._positions: dict[tuple[str, str], PositionState] = {}

    def get_position(self, strategy_id: str, symbol: str) -> PositionState:
        key = (strategy_id, symbol)
        if key not in self._positions:
            self._positions[key] = PositionState()
        return self._positions[key]

    def apply_fill(
        self,
        strategy_id: str,
        symbol: str,
        side: Side,
        quantity: float,
        fill_price: float,
    ) -> None:
        position = self.get_position(strategy_id, symbol)
        signed_qty = quantity if side == Side.BUY else -quantity
        current_qty = position.quantity

        if current_qty == 0 or (current_qty > 0 and signed_qty > 0) or (current_qty < 0 and signed_qty < 0):
            new_qty = current_qty + signed_qty
            if abs(new_qty) > 0:
                position.avg_price = (
                    abs(current_qty) * position.avg_price + abs(signed_qty) * fill_price
                ) / abs(new_qty)
            position.quantity = new_qty
            return

        close_qty = min(abs(current_qty), abs(signed_qty))
        if current_qty > 0:
            position.realized_pnl += (fill_price - position.avg_price) * close_qty
        else:
            position.realized_pnl += (position.avg_price - fill_price) * close_qty

        new_qty = current_qty + signed_qty
        if new_qty == 0:
            position.quantity = 0.0
            position.avg_price = 0.0
            return

        if abs(signed_qty) > abs(current_qty):
            # Position flip: remaining quantity opens in the new direction at fill price.
            position.quantity = new_qty
            position.avg_price = fill_price
            return

        position.quantity = new_qty

    def net_qty_by_symbol(self, symbol: str) -> float:
        return sum(pos.quantity for (strategy, sym), pos in self._positions.items() if sym == symbol)

    def net_qty_by_strategy(self, strategy_id: str) -> float:
        return sum(pos.quantity for (strategy, _sym), pos in self._positions.items() if strategy == strategy_id)

    def snapshot(self) -> dict[tuple[str, str], PositionState]:
        return dict(self._positions)
