# Trading Framework

Algorithm-agnostic trading framework focused on production-grade separation of concerns:

- Strategies generate `Signal` objects only.
- The framework maps signals to `OrderRequest`.
- Risk manager validates orders.
- Broker adapter executes orders (`PaperBroker` or `MT5Broker`).

## Architecture

- `core/models.py`: domain models.
- `core/interfaces.py`: contracts for strategy/data/broker/risk.
- `core/engine.py`: orchestration loop.
- `core/order_lifecycle.py`: order state transitions.
- `core/reconciliation.py`: framework-vs-broker open-order reconciliation.
- `core/audit.py`: JSONL run event store.
- `strategies/`: independent strategy modules.
- `brokers/`: execution adapters.
- `risk/`: risk controls.
- `data/`: feed adapters.

## Quick Start

1. Create and sync environment with `uv`:

```bash
uv sync --extra dev --no-editable
```

2. Create config:

```json
{
  "mode": "paper",
  "symbol": "EURUSD",
  "data_path": "data/EURUSD.csv",
  "order_qty": 0.1,
  "max_order_qty": 1.0,
  "strategy": "sma_cross",
  "strategy_params": { "fast": 5, "slow": 20 }
}
```

3. Run:

```bash
uv run --no-editable trade-runner --config config.json
```

4. Run tests:

```bash
uv run --no-editable pytest
```

5. Run with explicit run id/audit directory (optional):

```bash
uv run --no-editable trade-runner --config config.json --run-id run-001 --audit-dir runs --reports-dir reports --initial-capital 10000
```

6. Backtest outputs are generated automatically under `reports/`:
- `<run_id>_orders.csv` (includes per-order realized PnL)
- `<run_id>_trades.csv`
- `<run_id>_metrics.json`
- `<run_id>_underwater.html` (interactive drawdown plot)

## Available Strategies

- `sma_cross` with params: `fast`, `slow`
- `rsi_reversion` with params: `period`, `oversold`, `overbought`

## Dependency Management (uv)

- Add runtime dependency: `uv add <package>`
- Add dev dependency: `uv add --dev <package>`
- Add optional MT5 dependency: `uv add --optional mt5 MetaTrader5`
- Update lockfile: `uv lock`

## Engineering Notes

- Keep strategies stateless from broker concerns.
- Keep broker adapter free of strategy logic.
- Add tests for each strategy and risk rule before live deployment.
- For MT5 live trading, install `MetaTrader5` and validate symbol settings at runtime.
