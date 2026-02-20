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
  "strategy": "sma_cross"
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
