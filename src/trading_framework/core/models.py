from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Mapping


class Side(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class SignalAction(str, Enum):
    ENTER_LONG = "ENTER_LONG"
    ENTER_SHORT = "ENTER_SHORT"
    EXIT_LONG = "EXIT_LONG"
    EXIT_SHORT = "EXIT_SHORT"


class OrderStatus(str, Enum):
    CREATED = "CREATED"
    SUBMITTED = "SUBMITTED"
    REJECTED_RISK = "REJECTED_RISK"
    REJECTED_BROKER = "REJECTED_BROKER"
    FILLED = "FILLED"


@dataclass(frozen=True)
class MarketDataBar:
    symbol: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass(frozen=True)
class Signal:
    strategy_id: str
    symbol: str
    timestamp: datetime
    action: SignalAction
    confidence: float = 1.0
    metadata: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class OrderRequest:
    symbol: str
    side: Side
    quantity: float
    reference_price: float | None = None
    order_type: str = "MARKET"
    limit_price: float | None = None
    stop_price: float | None = None
    strategy_id: str | None = None


@dataclass(frozen=True)
class OrderResult:
    accepted: bool
    broker_order_id: str | None
    message: str
    filled_qty: float | None = None
    fill_price: float | None = None


@dataclass(frozen=True)
class Position:
    symbol: str
    quantity: float
    avg_price: float


@dataclass(frozen=True)
class OrderRecord:
    order_id: str
    strategy_id: str
    symbol: str
    side: Side
    requested_qty: float
    status: OrderStatus
    broker_order_id: str | None = None
    filled_qty: float = 0.0
    fill_price: float | None = None
    realized_pnl: float = 0.0
    message: str = ""


@dataclass(frozen=True)
class BrokerOpenOrder:
    broker_order_id: str
    symbol: str
    side: Side
    quantity: float
