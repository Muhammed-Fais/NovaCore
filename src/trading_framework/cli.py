from __future__ import annotations

import argparse
import logging

from trading_framework.brokers.mt5 import MT5Broker
from trading_framework.brokers.paper import PaperBroker
from trading_framework.config import FrameworkConfig
from trading_framework.core.engine import TradingEngine
from trading_framework.core.portfolio import PortfolioState
from trading_framework.data.csv_feed import CsvDataFeed
from trading_framework.risk.basic import BasicRiskManager
from trading_framework.strategy_loader import load_strategy


def main() -> None:
    parser = argparse.ArgumentParser(description="Run trading framework")
    parser.add_argument("--config", required=True, help="Path to JSON config")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

    cfg = FrameworkConfig.load(args.config)
    data_feed = CsvDataFeed(symbol=cfg.symbol, csv_path=cfg.data_path)
    strategy = load_strategy(cfg.strategy)
    portfolio = PortfolioState()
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
    )
    engine.run()

    logging.info("Run complete. Stats: %s", engine.stats)


if __name__ == "__main__":
    main()
