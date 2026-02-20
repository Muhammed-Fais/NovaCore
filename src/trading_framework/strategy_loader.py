from __future__ import annotations

from trading_framework.strategies.sma_cross import SmaCrossStrategy


def load_strategy(name: str):
    if name == "sma_cross":
        return SmaCrossStrategy()
    raise ValueError(f"Unknown strategy: {name}")
