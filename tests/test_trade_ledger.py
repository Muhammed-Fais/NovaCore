from __future__ import annotations

from datetime import datetime, timezone

import pytest

from trading_framework.core.models import Side
from trading_framework.core.trade_ledger import TradeLedger


def test_trade_ledger_assigns_realized_pnl_to_closing_order():
    ledger = TradeLedger()
    t1 = datetime(2025, 1, 1, tzinfo=timezone.utc)
    t2 = datetime(2025, 1, 2, tzinfo=timezone.utc)

    open_fill = ledger.record_fill(
        strategy_id="s1",
        symbol="EURUSD",
        side=Side.BUY,
        quantity=1.0,
        price=100.0,
        order_id="o1",
        timestamp=t1,
    )
    close_fill = ledger.record_fill(
        strategy_id="s1",
        symbol="EURUSD",
        side=Side.SELL,
        quantity=1.0,
        price=110.0,
        order_id="o2",
        timestamp=t2,
    )

    assert open_fill.realized_pnl == 0.0
    assert close_fill.realized_pnl == pytest.approx(10.0)
    trades = ledger.closed_trades()
    assert len(trades) == 1
    assert trades[0].entry_order_id == "o1"
    assert trades[0].exit_order_id == "o2"
    assert trades[0].pnl == pytest.approx(10.0)
