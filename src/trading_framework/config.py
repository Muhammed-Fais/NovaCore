from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any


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
    strategy_params: dict[str, Any] = field(default_factory=dict)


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
            strategy_params=dict(raw.get("strategy_params", {})),
        )
