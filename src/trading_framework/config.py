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
            strategy=raw["strategy"],
        )
