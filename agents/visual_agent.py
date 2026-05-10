import re
from typing import Any, Dict, List, Optional

class VisualAgent:

    GEO_KEYWORDS = [
        "country",
        "state",
        "city",
        "region",
        "province",
        "postal",
        "zip",
        "latitude",
        "longitude"
    ]

    CATEGORY_BLACKLIST = [
        "id",
        "code",
        "number",
        "postal code",
        "zip"
    ]

    def recommend(
        self,
        profile: Dict[str, Any],
        semantic_model: Dict[str, Any],
        relationships: Dict[str, Any],
        dax_measures: Dict[str, Any]
    ) -> Dict[str, Any]:

        tables = profile.get("tables", {})
        fact_tables = semantic_model.get("fact_tables", [])
        measures = [m.get("measure_name") for m in dax_measures.get("measures", []) if m.get("measure_name")]
        primary_measure = self._pick_primary_measure(measures)
        secondary_measure = self._pick_secondary_measure(measures, primary_measure)

        date_field = self._infer_date_field(profile, semantic_model)
        geo_field = self._infer_geo_field(profile)
        categories = self._infer_category_fields(profile)
        hierarchy = self._infer_hierarchy(semantic_model)
        scatter_pair = self._infer_scatter_pair(measures, primary_measure)

        report_pages = []

        report_pages.append({
            "page_name": "Executive Summary",
            "visuals": self._build_overview_visuals(primary_measure, secondary_measure, measures)
        })

        report_pages.append({
            "page_name": "Trend Analysis",
            "visuals": self._build_trend_visuals(date_field, primary_measure, secondary_measure, scatter_pair)
        })

        distribution_visuals = self._build_distribution_visuals(categories, primary_measure, geo_field, hierarchy)
        if distribution_visuals:
            report_pages.append({
                "page_name": "Category & Geo Insights",
                "visuals": distribution_visuals
            })

        has_relationships = len(relationships.get("relationships", [])) > 0
        detail_visuals = self._build_detail_visuals(categories, primary_measure, has_relationships)

        if detail_visuals:
            report_pages.append({
                "page_name": "Detailed View",
                "visuals": detail_visuals
            })

        return {
            "report_pages": report_pages
        }

    def _build_overview_visuals(
        self,
        primary_measure: Optional[str],
        secondary_measure: Optional[str],
        all_measures: List[str]
    ) -> List[Dict[str, Any]]:

        visuals = []
        card_measures = []

        if primary_measure:
            card_measures.append(primary_measure)

        if secondary_measure:
            card_measures.append(secondary_measure)

        card_measures += [m for m in all_measures if m not in card_measures][:2]

        for measure in card_measures[:3]:
            visuals.append({
                "visual_type": "KPI Card",
                "title": f"{measure} Overview",
                "x_axis": "",
                "y_axis": "",
                "measure": measure,
                "drilldown": False
            })

        return visuals

    def _build_trend_visuals(
        self,
        date_field: Optional[Dict[str, str]],
        primary_measure: Optional[str],
        secondary_measure: Optional[str],
        scatter_pair: Optional[Dict[str, str]]
    ) -> List[Dict[str, Any]]:

        visuals = []

        if date_field and primary_measure:
            visuals.append({
                "visual_type": "Line Chart",
                "title": f"{primary_measure} Trend Over Time",
                "x_axis": date_field["column_name"],
                "y_axis": primary_measure,
                "measure": primary_measure,
                "drilldown": True
            })

        if scatter_pair:
            visuals.append({
                "visual_type": "Scatter Plot",
                "title": f"{scatter_pair['x']} vs {scatter_pair['y']}",
                "x_axis": scatter_pair["x"],
                "y_axis": scatter_pair["y"],
                "measure": scatter_pair["y"],
                "drilldown": False
            })

        return visuals

    def _build_distribution_visuals(
        self,
        categories: List[Dict[str, str]],
        primary_measure: Optional[str],
        geo_field: Optional[Dict[str, str]],
        hierarchy: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:

        visuals = []

        if categories and primary_measure:
            category = categories[0]["column_name"]
            visuals.append({
                "visual_type": "Bar Chart",
                "title": f"{primary_measure} by {category}",
                "x_axis": category,
                "y_axis": primary_measure,
                "measure": primary_measure,
                "drilldown": False
            })

        if categories and primary_measure and len(categories) > 1:
            category = categories[1]["column_name"]
            visuals.append({
                "visual_type": "Column Chart",
                "title": f"{primary_measure} by {category}",
                "x_axis": category,
                "y_axis": primary_measure,
                "measure": primary_measure,
                "drilldown": False
            })

        if geo_field and primary_measure:
            visuals.append({
                "visual_type": "Map",
                "title": f"Geographic {primary_measure}",
                "x_axis": geo_field["column_name"],
                "y_axis": primary_measure,
                "measure": primary_measure,
                "drilldown": True
            })

        if hierarchy and primary_measure:
            visuals.append({
                "visual_type": "Treemap",
                "title": f"{primary_measure} by {hierarchy['hierarchy_name']}",
                "x_axis": " > ".join(hierarchy["levels"]),
                "y_axis": primary_measure,
                "measure": primary_measure,
                "drilldown": True
            })

        return visuals

    def _build_detail_visuals(
        self,
        categories: List[Dict[str, str]],
        primary_measure: Optional[str],
        has_relationships: bool
    ) -> List[Dict[str, Any]]:

        visuals = []
        if categories and primary_measure:
            x_axis = categories[0]["column_name"]
            y_axis = categories[1]["column_name"] if len(categories) > 1 else ""
            visuals.append({
                "visual_type": "Matrix",
                "title": f"Detailed {primary_measure} by {x_axis}",
                "x_axis": x_axis,
                "y_axis": y_axis,
                "measure": primary_measure,
                "drilldown": True
            })

            if has_relationships:
                visuals.append({
                    "visual_type": "Table",
                    "title": f"Related table detail for {primary_measure}",
                    "x_axis": x_axis,
                    "y_axis": primary_measure,
                    "measure": primary_measure,
                    "drilldown": True
                })

        elif primary_measure:
            visuals.append({
                "visual_type": "Table",
                "title": f"Detailed {primary_measure}",
                "x_axis": "",
                "y_axis": primary_measure,
                "measure": primary_measure,
                "drilldown": has_relationships
            })

        return visuals

    def _infer_date_field(
        self,
        profile: Dict[str, Any],
        semantic_model: Dict[str, Any]
    ) -> Optional[Dict[str, str]]:

        for fact in semantic_model.get("fact_tables", []):
            for date_column in fact.get("dates", []):
                return {
                    "column_name": date_column,
                    "table_name": fact["table_name"]
                }

        for table_name, table_data in profile.get("tables", {}).items():
            for column in table_data["columns"]:
                if column["column_type"] == "date":
                    return {
                        "column_name": column["column_name"],
                        "table_name": table_name
                    }
        return None

    def _infer_geo_field(self, profile: Dict[str, Any]) -> Optional[Dict[str, str]]:

        candidates = []
        for table_name, table_data in profile.get("tables", {}).items():
            for column in table_data["columns"]:
                lower_name = column["column_name"].lower()
                if any(keyword in lower_name for keyword in self.GEO_KEYWORDS):
                    candidates.append({
                        "column_name": column["column_name"],
                        "table_name": table_name
                    })
        return candidates[0] if candidates else None

    def _infer_category_fields(self, profile: Dict[str, Any]) -> List[Dict[str, str]]:

        categories = []
        for table_name, table_data in profile.get("tables", {}).items():
            for column in table_data["columns"]:
                lower_name = column["column_name"].lower()
                if column["column_type"] in ["dimension", "identifier"]:
                    if any(block in lower_name for block in self.CATEGORY_BLACKLIST):
                        continue
                    if column["cardinality"] > 1 and column["cardinality"] < 500:
                        categories.append({
                            "column_name": column["column_name"],
                            "table_name": table_name
                        })
        return categories

    def _infer_hierarchy(self, semantic_model: Dict[str, Any]) -> Optional[Dict[str, Any]]:

        hierarchies = semantic_model.get("hierarchies", [])
        return hierarchies[0] if hierarchies else None

    def _pick_primary_measure(self, measures: List[str]) -> Optional[str]:

        priority = [
            "Total",
            "Profit Margin",
            "Sales",
            "Revenue",
            "Amount",
            "Net",
            "Income"
        ]
        for keyword in priority:
            for measure in measures:
                if keyword.lower() in measure.lower():
                    return measure

        return measures[0] if measures else None

    def _pick_secondary_measure(self, measures: List[str], primary_measure: Optional[str]) -> Optional[str]:

        for measure in measures:
            if measure != primary_measure:
                return measure
        return None

    def _infer_scatter_pair(
        self,
        measures: List[str],
        primary_measure: Optional[str]
    ) -> Optional[Dict[str, str]]:

        numeric_pairs = [m for m in measures if m != primary_measure]
        if primary_measure and numeric_pairs:
            return {
                "x": primary_measure,
                "y": numeric_pairs[0]
            }
        return None
