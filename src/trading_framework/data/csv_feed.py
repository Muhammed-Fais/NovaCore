from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import Iterable

from trading_framework.core.models import MarketDataBar


class CsvDataFeed:
    """CSV feed expecting columns: datetime,open,high,low,close,volume."""

    def __init__(self, symbol: str, csv_path: str) -> None:
        self.symbol = symbol
        self.csv_path = Path(csv_path)

    def stream(self) -> Iterable[MarketDataBar]:
        with self.csv_path.open("r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                ts = datetime.fromisoformat(row["datetime"].replace("Z", "+00:00"))
                yield MarketDataBar(
                    symbol=self.symbol,
                    timestamp=ts,
                    open=float(row["open"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    close=float(row["close"]),
                    volume=float(row.get("volume", 0) or 0),
                )
