from __future__ import annotations

from typing import Any

from trading_framework.strategies.rsi_reversion import RsiReversionStrategy
from trading_framework.strategies.sma_cross import SmaCrossStrategy


def load_strategy(name: str, params: dict[str, Any] | None = None):
    params = params or {}
    if name == "sma_cross":
        return SmaCrossStrategy(**params)
    if name == "rsi_reversion":
        return RsiReversionStrategy(**params)
    raise ValueError(f"Unknown strategy: {name}")
