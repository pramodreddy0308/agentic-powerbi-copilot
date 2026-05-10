from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class SharedState:
    def __init__(
        self,
        run_id: str,
        data_context: Optional[Dict[str, Any]] = None,
        memory_context: Optional[Dict[str, Any]] = None,
    ):
        self.run_id = run_id
        self.data_context = data_context or {}
        self.schemas: Dict[str, Dict[str, Any]] = {}
        self.memory: Dict[str, Any] = memory_context or {}
        self.artifacts: Dict[str, Any] = {}
        self.agent_history: List[Dict[str, Any]] = []
        self.execution_context: Dict[str, Any] = {
            "started_at": datetime.utcnow().isoformat() + "Z",
            "ended_at": None,
            "status": "PENDING",
            "current_agent": None,
            "errors": [],
            "warnings": [],
        }

    def set_agent_status(
        self,
        agent_name: str,
        status: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        entry = {
            "agent_name": agent_name,
            "status": status,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "details": details or {},
        }
        self.agent_history.append(entry)
        self.execution_context["current_agent"] = agent_name

    def add_artifact(self, name: str, value: Any):
        self.artifacts[name] = value

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)

    def update_schema(self, table_name: str, schema: Dict[str, Any]):
        self.schemas.setdefault(table_name, {})
        existing = self.schemas[table_name]
        if existing != schema:
            self.schemas[table_name] = schema
            self.execution_context.setdefault("schema_evolution", []).append(
                {
                    "table_name": table_name,
                    "changed_at": datetime.utcnow().isoformat() + "Z",
                    "schema": schema,
                }
            )

    def add_memory_pattern(self, category: str, pattern: Any):
        self.memory.setdefault(category, [])
        if pattern not in self.memory[category]:
            self.memory[category].append(pattern)

    def append_error(self, message: str, agent_name: Optional[str] = None):
        self.execution_context.setdefault("errors", []).append(
            {
                "message": message,
                "agent_name": agent_name,
                "timestamp": datetime.utcnow().isoformat() + "Z",
            }
        )

    def append_warning(self, message: str, agent_name: Optional[str] = None):
        self.execution_context.setdefault("warnings", []).append(
            {
                "message": message,
                "agent_name": agent_name,
                "timestamp": datetime.utcnow().isoformat() + "Z",
            }
        )

    def finalize(self, status: str):
        self.execution_context["status"] = status
        self.execution_context["ended_at"] = datetime.utcnow().isoformat() + "Z"
        self.execution_context["current_agent"] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "run_id": self.run_id,
            "data_context_keys": list(self.data_context.keys()),
            "schemas": self.schemas,
            "memory": self.memory,
            "artifacts": self.artifacts,
            "agent_history": self.agent_history,
            "execution_context": self.execution_context,
        }

    def save(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2, default=str))
