from __future__ import annotations

import json
import time
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class ExecutionLogger:
    def __init__(self, base_path: Path | str = "outputs/logs"):
        self.base_path = Path(base_path)
        self.entries: List[Dict[str, Any]] = []
        self.metrics: Dict[str, Any] = {
            "agents": [],
            "start_time": None,
            "end_time": None,
            "duration_seconds": 0,
            "status": "PENDING",
        }
        self.base_path.mkdir(parents=True, exist_ok=True)

    def start_pipeline(self):
        self.metrics["start_time"] = datetime.utcnow().isoformat() + "Z"
        self.metrics["start_timestamp"] = time.time()

    def end_pipeline(self, status: str):
        self.metrics["end_time"] = datetime.utcnow().isoformat() + "Z"
        self.metrics["duration_seconds"] = round(
            time.time() - self.metrics.get("start_timestamp", time.time()), 3
        )
        self.metrics["status"] = status

    def _start_timestamp(self) -> float:
        if self.metrics.get("start_timestamp") is None:
            self.metrics["start_timestamp"] = time.time()
        return self.metrics["start_timestamp"]

    def log_agent(
        self,
        agent_name: str,
        status: str,
        duration: float,
        attempt: int,
        input_keys: Optional[List[str]] = None,
        output_keys: Optional[List[str]] = None,
        error: Optional[str] = None,
    ):
        entry = {
            "agent_name": agent_name,
            "status": status,
            "attempt": attempt,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "duration_seconds": round(duration, 3),
            "input_keys": input_keys or [],
            "output_keys": output_keys or [],
            "error": error,
        }
        self.entries.append(entry)
        if status == "FAILURE":
            self.metrics.setdefault("errors", []).append(entry)

    def log_event(self, event_type: str, message: str, context: Optional[Dict[str, Any]] = None):
        self.entries.append(
            {
                "event_type": event_type,
                "message": message,
                "context": context or {},
                "timestamp": datetime.utcnow().isoformat() + "Z",
            }
        )

    def save(self, filename: str = "execution_log.json") -> Path:
        filepath = self.base_path / filename
        payload = {
            "metrics": self.metrics,
            "entries": self.entries,
        }
        filepath.write_text(json.dumps(payload, indent=2, default=str))
        return filepath

    def summary(self) -> Dict[str, Any]:
        return {
            "pipeline_status": self.metrics.get("status", "UNKNOWN"),
            "agents_executed": [
                {
                    "agent_name": entry["agent_name"],
                    "status": entry["status"],
                    "duration_seconds": entry["duration_seconds"],
                    "attempt": entry["attempt"],
                }
                for entry in self.entries
                if entry.get("agent_name")
            ],
            "execution_time_seconds": self.metrics.get("duration_seconds", 0),
            "errors": [e for e in self.metrics.get("errors", [])],
        }

    def save_summary(self, filename: str = "pipeline_summary.json") -> Path:
        filepath = self.base_path / filename
        filepath.write_text(json.dumps(self.summary(), indent=2, default=str))
        return filepath
