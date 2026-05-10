from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional


class MemoryStore:
    def __init__(self, store_path: Path | str = "outputs/memory"):
        self.store_path = Path(store_path)
        self.store_path.mkdir(parents=True, exist_ok=True)
        self.memory_file = self.store_path / "memory.json"

    def load_memory(self) -> Dict[str, Any]:
        if not self.memory_file.exists():
            return {
                "semantic_context": [],
                "schema_patterns": [],
                "dax_patterns": [],
                "visual_recommendations": [],
                "business_logic": [],
            }
        try:
            return json.loads(self.memory_file.read_text())
        except json.JSONDecodeError:
            return {
                "semantic_context": [],
                "schema_patterns": [],
                "dax_patterns": [],
                "visual_recommendations": [],
                "business_logic": [],
            }

    def save_memory(self, memory: Dict[str, Any]):
        self.memory_file.write_text(json.dumps(memory, indent=2, default=str))

    def append(self, category: str, entry: Any):
        memory = self.load_memory()
        memory.setdefault(category, [])
        if entry not in memory[category]:
            memory[category].append(entry)
            self.save_memory(memory)

    def get(self, category: str, default: Optional[Any] = None):
        memory = self.load_memory()
        return memory.get(category, default if default is not None else [])

    def upsert(self, category: str, entries: Any):
        memory = self.load_memory()
        memory[category] = entries
        self.save_memory(memory)
