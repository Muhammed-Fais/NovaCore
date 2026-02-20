from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from trading_framework.core.models import Side


@dataclass(frozen=True)
class ClosedTrade:
    strategy_id: str
    symbol: str
    direction: str
    quantity: float
    entry_price: float
    exit_price: float
    pnl: float
    entry_order_id: str
    exit_order_id: str
    entry_timestamp: datetime
    exit_timestamp: datetime


@dataclass
class _Lot:
    qty: float
    price: float
    order_id: str
    timestamp: datetime


@dataclass(frozen=True)
class FillResult:
    realized_pnl: float
    closed_trades: list[ClosedTrade]


class TradeLedger:
    """FIFO lot accounting to attribute realized PnL per fill and closed trade."""

    def __init__(self) -> None:
        self._lots: dict[tuple[str, str], list[_Lot]] = {}
        self._closed_trades: list[ClosedTrade] = []

    def record_fill(
        self,
        *,
        strategy_id: str,
        symbol: str,
        side: Side,
        quantity: float,
        price: float,
        order_id: str,
        timestamp: datetime,
    ) -> FillResult:
        key = (strategy_id, symbol)
        lots = self._lots.setdefault(key, [])
        signed_qty = quantity if side == Side.BUY else -quantity
        remaining = signed_qty
        realized_pnl = 0.0
        closed: list[ClosedTrade] = []

        while lots and remaining != 0 and lots[0].qty * remaining < 0:
            lot = lots[0]
            matched_qty = min(abs(lot.qty), abs(remaining))

            if lot.qty > 0:
                pnl = (price - lot.price) * matched_qty
                direction = "LONG"
            else:
                pnl = (lot.price - price) * matched_qty
                direction = "SHORT"

            realized_pnl += pnl
            closed_trade = ClosedTrade(
                strategy_id=strategy_id,
                symbol=symbol,
                direction=direction,
                quantity=matched_qty,
                entry_price=lot.price,
                exit_price=price,
                pnl=pnl,
                entry_order_id=lot.order_id,
                exit_order_id=order_id,
                entry_timestamp=lot.timestamp,
                exit_timestamp=timestamp,
            )
            closed.append(closed_trade)
            self._closed_trades.append(closed_trade)

            if abs(lot.qty) == matched_qty:
                lots.pop(0)
            else:
                lot.qty += matched_qty if lot.qty < 0 else -matched_qty

            remaining += matched_qty if remaining < 0 else -matched_qty

        if remaining != 0:
            lots.append(_Lot(qty=remaining, price=price, order_id=order_id, timestamp=timestamp))

        return FillResult(realized_pnl=realized_pnl, closed_trades=closed)

    def closed_trades(self) -> list[ClosedTrade]:
        return list(self._closed_trades)
