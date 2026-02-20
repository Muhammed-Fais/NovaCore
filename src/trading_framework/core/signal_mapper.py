from __future__ import annotations

from trading_framework.core.models import OrderRequest, Side, Signal, SignalAction


def signal_to_order(signal: Signal, quantity: float) -> OrderRequest:
    if signal.action in {SignalAction.ENTER_LONG, SignalAction.EXIT_SHORT}:
        side = Side.BUY
    elif signal.action in {SignalAction.ENTER_SHORT, SignalAction.EXIT_LONG}:
        side = Side.SELL
    else:
        raise ValueError(f"Unsupported signal action: {signal.action}")

    return OrderRequest(
        symbol=signal.symbol,
        side=side,
        quantity=quantity,
        strategy_id=signal.strategy_id,
    )
