from __future__ import annotations

import pytest

from trading_framework.core.models import Side
from trading_framework.core.portfolio import PortfolioState


def test_portfolio_tracks_position_and_realized_pnl_on_partial_close():
    portfolio = PortfolioState()

    portfolio.apply_fill("s1", "EURUSD", Side.BUY, quantity=2.0, fill_price=100.0)
    portfolio.apply_fill("s1", "EURUSD", Side.SELL, quantity=1.0, fill_price=110.0)

    pos = portfolio.get_position("s1", "EURUSD")
    assert pos.quantity == 1.0
    assert pos.avg_price == 100.0
    assert pos.realized_pnl == pytest.approx(10.0)


def test_portfolio_handles_position_flip():
    portfolio = PortfolioState()

    portfolio.apply_fill("s1", "EURUSD", Side.BUY, quantity=1.0, fill_price=100.0)
    portfolio.apply_fill("s1", "EURUSD", Side.SELL, quantity=2.0, fill_price=90.0)

    pos = portfolio.get_position("s1", "EURUSD")
    assert pos.quantity == -1.0
    assert pos.avg_price == 90.0
    assert pos.realized_pnl == pytest.approx(-10.0)
