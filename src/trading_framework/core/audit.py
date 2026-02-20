from __future__ import annotations

from dataclasses import asdict, is_dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any


class JsonlAuditStore:
    def __init__(self, run_id: str, directory: str = "runs") -> None:
        self.run_id = run_id
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.path = self.directory / f"{run_id}.jsonl"

    def append(self, event_type: str, payload: dict[str, Any]) -> None:
        record = {
            "run_id": self.run_id,
            "ts": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "payload": _serialize(payload),
        }
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, separators=(",", ":")) + "\n")


def _serialize(value: Any) -> Any:
    if is_dataclass(value):
        return _serialize(asdict(value))
    if isinstance(value, dict):
        return {key: _serialize(val) for key, val in value.items()}
    if isinstance(value, list):
        return [_serialize(item) for item in value]
    if hasattr(value, "value"):
        return value.value
    return value
