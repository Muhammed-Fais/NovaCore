from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class FrameworkConfig:
    mode: str
    symbol: str
    data_path: str
    order_qty: float
    max_order_qty: float
    max_symbol_net_qty: float | None
    max_strategy_net_qty: float | None
    strategy: str


    @staticmethod
    def load(path: str | Path) -> "FrameworkConfig":
        raw = json.loads(Path(path).read_text())
        return FrameworkConfig(
            mode=raw["mode"],
            symbol=raw["symbol"],
            data_path=raw["data_path"],
            order_qty=float(raw["order_qty"]),
            max_order_qty=float(raw["max_order_qty"]),
            max_symbol_net_qty=(
                float(raw["max_symbol_net_qty"]) if raw.get("max_symbol_net_qty") is not None else None
            ),
            max_strategy_net_qty=(
                float(raw["max_strategy_net_qty"]) if raw.get("max_strategy_net_qty") is not None else None
            ),
            strategy=raw["strategy"],
        )
