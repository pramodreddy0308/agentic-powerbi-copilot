from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class TMDLGenerator:
    def __init__(self, project_name: str = "AgenticAnalyticsModel"):
        self.project_name = project_name

    def generate(
        self,
        semantic_model: Dict[str, Any],
        profile: Optional[Dict[str, Any]] = None,
        dax: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        tables = self._build_tables(semantic_model, profile)
        relationships = semantic_model.get("relationships", [])
        hierarchies = semantic_model.get("hierarchies", [])
        measures = self._build_measures(dax)

        return {
            "model": {
                "name": self.project_name,
                "created_at": datetime.utcnow().isoformat() + "Z",
                "tables": tables,
                "relationships": relationships,
                "hierarchies": hierarchies,
                "measures": measures,
            }
        }

    def save(self, tmdl: Dict[str, Any], output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(tmdl, indent=2, default=str))
        return output_path

    def _build_tables(self, semantic_model: Dict[str, Any], profile: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        tables: List[Dict[str, Any]] = []

        for fact in semantic_model.get("fact_tables", []):
            table_name = fact.get("table_name", "FactTable")
            columns = []
            schema_columns = self._lookup_schema_columns(profile, table_name)

            for column_name in fact.get("measures", []):
                columns.append(self._build_column(column_name, schema_columns, column_type_hint="measure"))
            for column_name in fact.get("dimensions", []):
                columns.append(self._build_column(column_name, schema_columns, column_type_hint="dimension"))
            for column_name in fact.get("dates", []):
                columns.append(self._build_column(column_name, schema_columns, column_type_hint="date"))
            for column_name in fact.get("identifiers", []):
                columns.append(self._build_column(column_name, schema_columns, column_type_hint="identifier"))

            if not columns and schema_columns:
                columns = [self._build_column(col["column_name"], schema_columns) for col in schema_columns]

            tables.append(
                {
                    "table_name": table_name,
                    "table_type": "fact",
                    "columns": columns,
                }
            )

        for dimension in semantic_model.get("dimension_tables", []):
            table_name = dimension.get("table_name", "DimensionTable")
            source_column = dimension.get("source_column")
            attributes = dimension.get("attributes", [])
            columns = []

            if source_column:
                columns.append(self._build_column(source_column, None, column_type_hint="identifier", is_key=True))

            for attribute in attributes:
                if attribute != source_column:
                    columns.append(self._build_column(attribute, None, column_type_hint="dimension"))

            if not columns:
                columns.append(self._build_column(source_column or "Attribute", None, column_type_hint="dimension"))

            tables.append(
                {
                    "table_name": table_name,
                    "table_type": "dimension",
                    "columns": columns,
                }
            )

        return tables

    def _lookup_schema_columns(self, profile: Optional[Dict[str, Any]], table_name: str) -> List[Dict[str, Any]]:
        if not profile:
            return []
        table_info = profile.get("tables", {}).get(table_name, {})
        return table_info.get("columns", [])

    def _build_column(
        self,
        column_name: str,
        schema_columns: Optional[List[Dict[str, Any]]],
        column_type_hint: Optional[str] = None,
        is_key: bool = False,
    ) -> Dict[str, Any]:
        schema_column = None
        if schema_columns:
            for col in schema_columns:
                if col.get("column_name") == column_name:
                    schema_column = col
                    break

        dtype = self._infer_data_type(column_name, schema_column, column_type_hint)

        return {
            "column_name": column_name,
            "data_type": dtype,
            "is_key": is_key or column_name.lower().endswith("id"),
            "is_hidden": False,
            "description": self._build_column_description(column_name, column_type_hint),
        }

    def _infer_data_type(
        self,
        column_name: str,
        schema_column: Optional[Dict[str, Any]],
        column_type_hint: Optional[str] = None,
    ) -> str:
        if schema_column:
            dtype = schema_column.get("data_type") or schema_column.get("dtype", "string")
            if "int" in dtype:
                return "int64"
            if "float" in dtype or "double" in dtype:
                return "decimal"
            if "datetime" in dtype or "date" in dtype:
                return "datetime"
            return "string"

        column_name_lower = column_name.lower()
        if "date" in column_name_lower:
            return "datetime"
        if "amount" in column_name_lower or "sales" in column_name_lower or "price" in column_name_lower:
            return "decimal"
        if column_name_lower.endswith("id") or column_name_lower.endswith("code"):
            return "string"
        return "string"

    def _build_column_description(self, column_name: str, column_type_hint: Optional[str]) -> str:
        if column_type_hint == "measure":
            return f"Measure column {column_name}"
        if column_type_hint == "date":
            return f"Date column {column_name}"
        if column_type_hint == "identifier":
            return f"Identifier column {column_name}"
        return f"Semantic column {column_name}"

    def _build_measures(self, dax: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not dax:
            return []
        return [
            {
                "name": measure.get("measure_name", f"Measure{index + 1}"),
                "expression": measure.get("dax_expression", ""),
                "description": measure.get("description", "Generated DAX measure"),
                "format_string": measure.get("formatString", "#,0.00"),
            }
            for index, measure in enumerate(dax.get("measures", []))
        ]
