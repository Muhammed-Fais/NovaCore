from __future__ import annotations

from trading_framework.core.interfaces import BrokerAdapter
from trading_framework.core.models import BrokerOpenOrder, OrderRequest, OrderResult, Side


class MT5Broker(BrokerAdapter):
    """Thin adapter around MetaTrader5 Python package.

    This class intentionally keeps business logic outside the broker. It only maps
    framework orders into MT5 order_send requests.
    """

    def __init__(self, magic: int = 910001) -> None:
        self.magic = magic
        try:
            import MetaTrader5 as mt5  # type: ignore
        except Exception as exc:
            raise RuntimeError(
                "MetaTrader5 package is required for MT5Broker. Install with `pip install MetaTrader5`."
            ) from exc

        self._mt5 = mt5
        if not self._mt5.initialize():
            raise RuntimeError(f"MT5 initialize failed: {self._mt5.last_error()}")

    def place_order(self, order: OrderRequest) -> OrderResult:
        side_type = self._mt5.ORDER_TYPE_BUY if order.side == Side.BUY else self._mt5.ORDER_TYPE_SELL
        symbol_tick = self._mt5.symbol_info_tick(order.symbol)
        if symbol_tick is None:
            return OrderResult(False, None, f"Unknown symbol: {order.symbol}", filled_qty=0.0, fill_price=None)

        price = symbol_tick.ask if order.side == Side.BUY else symbol_tick.bid

        request = {
            "action": self._mt5.TRADE_ACTION_DEAL,
            "symbol": order.symbol,
            "volume": order.quantity,
            "type": side_type,
            "price": price,
            "deviation": 20,
            "magic": self.magic,
            "comment": order.strategy_id or "framework",
            "type_time": self._mt5.ORDER_TIME_GTC,
            "type_filling": self._mt5.ORDER_FILLING_IOC,
        }

        result = self._mt5.order_send(request)
        if result is None:
            return OrderResult(
                False, None, f"order_send returned None: {self._mt5.last_error()}", filled_qty=0.0, fill_price=None
            )
        if result.retcode != self._mt5.TRADE_RETCODE_DONE:
            return OrderResult(False, str(result.order), f"retcode={result.retcode}", filled_qty=0.0, fill_price=None)

        return OrderResult(
            True,
            str(result.order),
            "filled",
            filled_qty=float(getattr(result, "volume", order.quantity)),
            fill_price=float(getattr(result, "price", price)),
        )

    def get_open_orders(self) -> list[BrokerOpenOrder]:
        orders = self._mt5.orders_get()
        if orders is None:
            return []
        snapshots: list[BrokerOpenOrder] = []
        for item in orders:
            side = Side.BUY if int(item.type) == int(self._mt5.ORDER_TYPE_BUY) else Side.SELL
            snapshots.append(
                BrokerOpenOrder(
                    broker_order_id=str(item.ticket),
                    symbol=str(item.symbol),
                    side=side,
                    quantity=float(item.volume_current),
                )
            )
        return snapshots
