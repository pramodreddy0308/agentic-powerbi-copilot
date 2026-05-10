from typing import Any, Dict
from connectors.data_loader import DataLoader

class DataSourceAgent:
    def __init__(self):
        self.loader = DataLoader()

    def ingest(self, data_source: str) -> Dict[str, Any]:
        return self.loader.load(data_source)
