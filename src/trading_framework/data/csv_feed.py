from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from trading_framework.core.models import MarketDataBar


class CsvDataFeed:
    """CSV feed with tolerant column parsing for common OHLC schemas."""

    def __init__(self, symbol: str, csv_path: str, sort_ascending: bool = True) -> None:
        self.symbol = symbol
        self.csv_path = Path(csv_path)
        self.sort_ascending = sort_ascending

    def stream(self) -> Iterable[MarketDataBar]:
        bars: list[MarketDataBar] = []
        with self.csv_path.open("r", newline="") as f:
            sample = f.read(2048)
            f.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;")
            except csv.Error:
                dialect = csv.get_dialect("excel")

            reader = csv.DictReader(f, dialect=dialect)
            for row in reader:
                normalized = {k.lower(): v for k, v in row.items() if k is not None}
                ts = self._parse_timestamp(normalized)
                bars.append(
                    MarketDataBar(
                        symbol=self.symbol,
                        timestamp=ts,
                        open=float(normalized["open"]),
                        high=float(normalized["high"]),
                        low=float(normalized["low"]),
                        close=float(normalized["close"]),
                        volume=float(normalized.get("volume", 0) or 0),
                    )
                )

        if self.sort_ascending:
            bars.sort(key=lambda bar: bar.timestamp)
        yield from bars

    @staticmethod
    def _parse_timestamp(row: dict[str, str]) -> datetime:
        # Prefer epoch field when present to avoid local-time DST ambiguity.
        if "ts_minute" in row and row["ts_minute"]:
            return datetime.fromtimestamp(int(row["ts_minute"]), tz=timezone.utc)
        if "datetime" in row and row["datetime"]:
            return datetime.fromisoformat(row["datetime"].replace("Z", "+00:00"))
        if "date" in row and row["date"]:
            # Common MT export format, e.g. 2025.01.07 22:38
            return datetime.strptime(row["date"], "%Y.%m.%d %H:%M")
        raise KeyError("No supported timestamp field found (datetime/date/ts_minute)")
