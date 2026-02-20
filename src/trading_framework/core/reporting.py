from __future__ import annotations

import csv
from dataclasses import asdict
import json
from math import sqrt
from pathlib import Path

import plotly.graph_objects as go

from trading_framework.core.models import OrderRecord
from trading_framework.core.trade_ledger import ClosedTrade


def generate_backtest_reports(
    *,
    run_id: str,
    orders: list[OrderRecord],
    closed_trades: list[ClosedTrade],
    output_dir: str,
    initial_capital: float,
) -> dict[str, str]:
    base = Path(output_dir)
    base.mkdir(parents=True, exist_ok=True)

    orders_path = base / f"{run_id}_orders.csv"
    trades_path = base / f"{run_id}_trades.csv"
    metrics_path = base / f"{run_id}_metrics.json"
    drawdown_path = base / f"{run_id}_underwater.html"

    _write_orders_csv(orders_path, orders)
    _write_trades_csv(trades_path, closed_trades)
    metrics, underwater = _compute_metrics(closed_trades, initial_capital)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    _write_underwater_plot(drawdown_path, run_id, underwater)

    return {
        "orders_csv": str(orders_path),
        "trades_csv": str(trades_path),
        "metrics_json": str(metrics_path),
        "underwater_html": str(drawdown_path),
    }


def _write_orders_csv(path: Path, orders: list[OrderRecord]) -> None:
    fieldnames = [
        "order_id",
        "strategy_id",
        "symbol",
        "side",
        "status",
        "requested_qty",
        "filled_qty",
        "fill_price",
        "realized_pnl",
        "broker_order_id",
        "message",
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for order in orders:
            writer.writerow(
                {
                    "order_id": order.order_id,
                    "strategy_id": order.strategy_id,
                    "symbol": order.symbol,
                    "side": order.side.value,
                    "status": order.status.value,
                    "requested_qty": order.requested_qty,
                    "filled_qty": order.filled_qty,
                    "fill_price": order.fill_price,
                    "realized_pnl": order.realized_pnl,
                    "broker_order_id": order.broker_order_id,
                    "message": order.message,
                }
            )


def _write_trades_csv(path: Path, trades: list[ClosedTrade]) -> None:
    fieldnames = [
        "strategy_id",
        "symbol",
        "direction",
        "quantity",
        "entry_price",
        "exit_price",
        "pnl",
        "entry_order_id",
        "exit_order_id",
        "entry_timestamp",
        "exit_timestamp",
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for trade in trades:
            row = asdict(trade)
            row["entry_timestamp"] = trade.entry_timestamp.isoformat()
            row["exit_timestamp"] = trade.exit_timestamp.isoformat()
            writer.writerow(row)


def _compute_metrics(trades: list[ClosedTrade], initial_capital: float) -> tuple[dict[str, float | int], list[dict[str, float | str]]]:
    pnls = [t.pnl for t in trades]
    total_trades = len(trades)
    gross_profit = sum(p for p in pnls if p > 0)
    gross_loss = -sum(p for p in pnls if p < 0)
    net_profit = gross_profit - gross_loss
    winners = sum(1 for p in pnls if p > 0)
    losers = sum(1 for p in pnls if p < 0)
    win_rate = (winners / total_trades) if total_trades else 0.0

    avg_win = (gross_profit / winners) if winners else 0.0
    avg_loss = (gross_loss / losers) if losers else 0.0
    profit_factor = (gross_profit / gross_loss) if gross_loss > 0 else 0.0
    expectancy = (net_profit / total_trades) if total_trades else 0.0

    equity = initial_capital
    peak = initial_capital
    max_drawdown_abs = 0.0
    max_drawdown_pct = 0.0
    underwater: list[dict[str, float | str]] = []

    returns: list[float] = []
    for trade in trades:
        equity += trade.pnl
        peak = max(peak, equity)
        drawdown_abs = peak - equity
        drawdown_pct = (drawdown_abs / peak) if peak > 0 else 0.0
        max_drawdown_abs = max(max_drawdown_abs, drawdown_abs)
        max_drawdown_pct = max(max_drawdown_pct, drawdown_pct)
        underwater.append({"timestamp": trade.exit_timestamp.isoformat(), "drawdown_pct": -drawdown_pct * 100})
        returns.append(trade.pnl / initial_capital if initial_capital > 0 else 0.0)

    sharpe = _annualized_sharpe(returns)
    sortino = _annualized_sortino(returns)

    metrics: dict[str, float | int] = {
        "total_trades": total_trades,
        "winners": winners,
        "losers": losers,
        "win_rate": win_rate,
        "gross_profit": gross_profit,
        "gross_loss": gross_loss,
        "net_profit": net_profit,
        "profit_factor": profit_factor,
        "expectancy_per_trade": expectancy,
        "avg_win": avg_win,
        "avg_loss": avg_loss,
        "ending_equity": equity,
        "return_pct": ((equity - initial_capital) / initial_capital * 100) if initial_capital > 0 else 0.0,
        "max_drawdown_abs": max_drawdown_abs,
        "max_drawdown_pct": max_drawdown_pct * 100,
        "sharpe_like": sharpe,
        "sortino_like": sortino,
    }
    return metrics, underwater


def _annualized_sharpe(returns: list[float]) -> float:
    if len(returns) < 2:
        return 0.0
    mean = sum(returns) / len(returns)
    variance = sum((r - mean) ** 2 for r in returns) / (len(returns) - 1)
    std = variance**0.5
    if std == 0:
        return 0.0
    return (mean / std) * sqrt(len(returns))


def _annualized_sortino(returns: list[float]) -> float:
    if len(returns) < 2:
        return 0.0
    mean = sum(returns) / len(returns)
    downside = [r for r in returns if r < 0]
    if not downside:
        return 0.0
    downside_var = sum(r * r for r in downside) / len(downside)
    downside_std = downside_var**0.5
    if downside_std == 0:
        return 0.0
    return (mean / downside_std) * sqrt(len(returns))


def _write_underwater_plot(path: Path, run_id: str, underwater: list[dict[str, float | str]]) -> None:
    x = [item["timestamp"] for item in underwater]
    y = [item["drawdown_pct"] for item in underwater]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines",
            name="Underwater",
            line={"width": 2},
            fill="tozeroy",
        )
    )
    fig.update_layout(
        title=f"Underwater Drawdown - {run_id}",
        xaxis_title="Exit Timestamp",
        yaxis_title="Drawdown (%)",
        template="plotly_white",
    )
    fig.write_html(str(path), include_plotlyjs="cdn", full_html=True)
