from __future__ import annotations

from trading_framework.core.models import OrderRequest, Side
from trading_framework.risk.basic import BasicRiskManager


def test_risk_rejects_oversized_order():
    risk = BasicRiskManager(max_order_qty=1.0)
    ok, reason = risk.validate(OrderRequest(symbol="EURUSD", side=Side.BUY, quantity=2.0))
    assert not ok
    assert "exceeds" in reason


def test_risk_accepts_valid_order():
    risk = BasicRiskManager(max_order_qty=1.0)
    ok, _ = risk.validate(OrderRequest(symbol="EURUSD", side=Side.SELL, quantity=0.5))
    assert ok
