from __future__ import annotations

from pathlib import Path

from trading_framework.data.csv_feed import CsvDataFeed


def test_csv_feed_prefers_ts_minute_for_timestamp(tmp_path: Path):
    path = tmp_path / "test.csv"
    path.write_text(
        "Date;Open;High;Low;Close;symbol;ts_minute\n"
        "2025.06.01 12:00;1.1;1.2;1.0;1.15;EURUSD;1748779200\n"
    )

    bar = next(iter(CsvDataFeed(symbol="EURUSD", csv_path=str(path)).stream()))
    assert bar.timestamp.tzinfo is not None
    assert bar.timestamp.isoformat() == "2025-06-01T12:00:00+00:00"


def test_csv_feed_returns_bars_in_ascending_time(tmp_path: Path):
    path = tmp_path / "test_desc.csv"
    path.write_text(
        "Date;Open;High;Low;Close;symbol;ts_minute\n"
        "2025.06.01 12:01;1.1;1.2;1.0;1.15;EURUSD;1748779260\n"
        "2025.06.01 12:00;1.1;1.2;1.0;1.14;EURUSD;1748779200\n"
    )

    bars = list(CsvDataFeed(symbol="EURUSD", csv_path=str(path)).stream())
    assert bars[0].timestamp.isoformat() == "2025-06-01T12:00:00+00:00"
    assert bars[1].timestamp.isoformat() == "2025-06-01T12:01:00+00:00"
