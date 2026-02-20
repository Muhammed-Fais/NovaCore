from __future__ import annotations

import json

from trading_framework.core.audit import JsonlAuditStore


def test_audit_store_writes_jsonl(tmp_path):
    store = JsonlAuditStore(run_id="run-1", directory=str(tmp_path))
    store.append("event", {"foo": "bar"})

    lines = store.path.read_text().strip().splitlines()
    assert len(lines) == 1
    record = json.loads(lines[0])
    assert record["run_id"] == "run-1"
    assert record["event_type"] == "event"
    assert record["payload"]["foo"] == "bar"
