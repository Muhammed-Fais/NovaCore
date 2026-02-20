from __future__ import annotations

from dataclasses import dataclass

from trading_framework.core.models import BrokerOpenOrder
from trading_framework.core.order_lifecycle import OrderLifecycleManager


@dataclass(frozen=True)
class ReconciliationReport:
    missing_in_broker: list[str]
    unknown_in_framework: list[str]


class Reconciler:
    def __init__(self, lifecycle: OrderLifecycleManager) -> None:
        self._lifecycle = lifecycle

    def reconcile_open_orders(self, broker_open_orders: list[BrokerOpenOrder]) -> ReconciliationReport:
        broker_ids = {order.broker_order_id for order in broker_open_orders}
        framework_ids = self._lifecycle.open_broker_order_ids()

        missing_in_broker = sorted(framework_ids - broker_ids)
        unknown_in_framework = sorted(broker_ids - framework_ids)
        return ReconciliationReport(
            missing_in_broker=missing_in_broker,
            unknown_in_framework=unknown_in_framework,
        )
