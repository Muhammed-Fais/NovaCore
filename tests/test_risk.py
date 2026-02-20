from __future__ import annotations

from trading_framework.core.models import OrderRequest, Side
from trading_framework.core.portfolio import PortfolioState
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


def test_risk_rejects_symbol_exposure_breach():
    portfolio = PortfolioState()
    portfolio.apply_fill("s1", "EURUSD", Side.BUY, quantity=0.7, fill_price=1.0)
    risk = BasicRiskManager(
        max_order_qty=1.0,
        portfolio=portfolio,
        max_symbol_net_qty=1.0,
    )

    ok, reason = risk.validate(OrderRequest(symbol="EURUSD", side=Side.BUY, quantity=0.4, strategy_id="s1"))
    assert not ok
    assert "symbol net qty" in reason


def test_risk_rejects_strategy_exposure_breach():
    portfolio = PortfolioState()
    portfolio.apply_fill("s1", "EURUSD", Side.BUY, quantity=0.8, fill_price=1.0)
    risk = BasicRiskManager(
        max_order_qty=1.0,
        portfolio=portfolio,
        max_strategy_net_qty=1.0,
    )

    ok, reason = risk.validate(OrderRequest(symbol="GBPUSD", side=Side.BUY, quantity=0.3, strategy_id="s1"))
    assert not ok
    assert "strategy net qty" in reason
