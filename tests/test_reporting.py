from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from trading_framework.core.models import OrderRecord, OrderStatus, Side
from trading_framework.core.reporting import generate_backtest_reports
from trading_framework.core.trade_ledger import ClosedTrade


def test_generate_backtest_reports_outputs_files(tmp_path: Path):
    orders = [
        OrderRecord(
            order_id="o1",
            strategy_id="s1",
            symbol="EURUSD",
            side=Side.BUY,
            requested_qty=1.0,
            status=OrderStatus.FILLED,
            filled_qty=1.0,
            fill_price=100.0,
            realized_pnl=0.0,
        ),
        OrderRecord(
            order_id="o2",
            strategy_id="s1",
            symbol="EURUSD",
            side=Side.SELL,
            requested_qty=1.0,
            status=OrderStatus.FILLED,
            filled_qty=1.0,
            fill_price=110.0,
            realized_pnl=10.0,
        ),
    ]
    trades = [
        ClosedTrade(
            strategy_id="s1",
            symbol="EURUSD",
            direction="LONG",
            quantity=1.0,
            entry_price=100.0,
            exit_price=110.0,
            pnl=10.0,
            entry_order_id="o1",
            exit_order_id="o2",
            entry_timestamp=datetime(2025, 1, 1, tzinfo=timezone.utc),
            exit_timestamp=datetime(2025, 1, 2, tzinfo=timezone.utc),
        )
    ]

    outputs = generate_backtest_reports(
        run_id="test-run",
        orders=orders,
        closed_trades=trades,
        output_dir=str(tmp_path),
        initial_capital=1000.0,
    )

    metrics = json.loads(Path(outputs["metrics_json"]).read_text())
    assert metrics["total_trades"] == 1
    assert metrics["net_profit"] == 10.0
    assert metrics["return_pct"] == 1.0
    assert Path(outputs["orders_csv"]).exists()
    assert Path(outputs["trades_csv"]).exists()
    assert Path(outputs["underwater_html"]).exists()
