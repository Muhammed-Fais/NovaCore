from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable, Protocol

from trading_framework.core.models import MarketDataBar, OrderRequest, OrderResult, Signal


class Strategy(Protocol):
    strategy_id: str

    def on_bar(self, bar: MarketDataBar) -> Signal | None:
        ...


class DataFeed(Protocol):
    def stream(self) -> Iterable[MarketDataBar]:
        ...


class BrokerAdapter(ABC):
    @abstractmethod
    def place_order(self, order: OrderRequest) -> OrderResult:
        raise NotImplementedError


class RiskManager(ABC):
    @abstractmethod
    def validate(self, order: OrderRequest) -> tuple[bool, str]:
        raise NotImplementedError
