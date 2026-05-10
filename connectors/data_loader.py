import os
from typing import Any, Dict
import pandas as pd

class DataLoader:
    def load(self, data_source: str) -> Dict[str, Any]:
        if not data_source:
            raise ValueError("Data source path or connection string is required.")

        source_lower = data_source.lower()
        if source_lower.endswith(".csv"):
            return {os.path.basename(data_source): pd.read_csv(data_source)}
        if source_lower.endswith(".xlsx") or source_lower.endswith(".xls"):
            xls = pd.read_excel(data_source, sheet_name=None)
            return xls
        raise ValueError("Unsupported data source. Provide a CSV or Excel path for now.")
