from __future__ import annotations

import argparse
from datetime import datetime, timezone
import logging

from trading_framework.brokers.mt5 import MT5Broker
from trading_framework.brokers.paper import PaperBroker
from trading_framework.config import FrameworkConfig
from trading_framework.core.audit import JsonlAuditStore
from trading_framework.core.engine import TradingEngine
from trading_framework.core.order_lifecycle import OrderLifecycleManager
from trading_framework.core.portfolio import PortfolioState
from trading_framework.core.reconciliation import Reconciler
from trading_framework.core.reporting import generate_backtest_reports
from trading_framework.core.trade_ledger import TradeLedger
from trading_framework.data.csv_feed import CsvDataFeed
from trading_framework.risk.basic import BasicRiskManager
from trading_framework.strategy_loader import load_strategy


def main() -> None:
    parser = argparse.ArgumentParser(description="Run trading framework")
    parser.add_argument("--config", required=True, help="Path to JSON config")
    parser.add_argument("--run-id", default=None, help="Optional run id for audit event store")
    parser.add_argument("--audit-dir", default="runs", help="Directory for run audit JSONL files")
    parser.add_argument("--reports-dir", default="reports", help="Directory for backtest reports")
    parser.add_argument("--initial-capital", type=float, default=10000.0, help="Initial equity for metrics")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

    cfg = FrameworkConfig.load(args.config)
    run_id = args.run_id or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    data_feed = CsvDataFeed(symbol=cfg.symbol, csv_path=cfg.data_path)
    strategy = load_strategy(cfg.strategy, cfg.strategy_params)
    portfolio = PortfolioState()
    audit_store = JsonlAuditStore(run_id=run_id, directory=args.audit_dir)
    lifecycle = OrderLifecycleManager(audit_store=audit_store)
    trade_ledger = TradeLedger()
    audit_store.append("run_started", {"run_id": run_id, "mode": cfg.mode, "symbol": cfg.symbol})
    risk = BasicRiskManager(
        max_order_qty=cfg.max_order_qty,
        portfolio=portfolio,
        max_symbol_net_qty=cfg.max_symbol_net_qty,
        max_strategy_net_qty=cfg.max_strategy_net_qty,
    )

    broker = PaperBroker() if cfg.mode == "paper" else MT5Broker()

    engine = TradingEngine(
        data_feed=data_feed,
        strategies=[strategy],
        risk_manager=risk,
        broker=broker,
        default_order_qty=cfg.order_qty,
        portfolio=portfolio,
        lifecycle=lifecycle,
        trade_ledger=trade_ledger,
    )
    engine.run()
    report = Reconciler(lifecycle).reconcile_open_orders(broker.get_open_orders())
    backtest_reports = generate_backtest_reports(
        run_id=run_id,
        orders=lifecycle.all_orders(),
        closed_trades=trade_ledger.closed_trades(),
        output_dir=args.reports_dir,
        initial_capital=args.initial_capital,
    )
    audit_store.append(
        "run_finished",
        {"stats": engine.stats, "reconciliation": report, "reports": backtest_reports},
    )

    logging.info("Run complete. run_id=%s stats=%s", run_id, engine.stats)
    logging.info("Reconciliation report: %s", report)
    logging.info("Portfolio snapshot: %s", portfolio.snapshot())
    logging.info("Audit log: %s", audit_store.path)
    logging.info("Reports: %s", backtest_reports)


if __name__ == "__main__":
    main()
