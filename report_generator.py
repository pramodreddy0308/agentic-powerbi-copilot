from __future__ import annotations

import json
import math
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from layout_engine import LayoutEngine
from storytelling_engine import StorytellingEngine
from theme_engine import ThemeEngine


class ReportGenerator:
    def __init__(self, report_name: str = "Agentic Analytics Report"):
        self.report_name = report_name

    def generate(
        self,
        visuals: Dict[str, Any],
        semantic_model: Dict[str, Any],
        dax: Dict[str, Any],
        theme_mode: str = "light",
        branding: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        storytelling = StorytellingEngine(branding=branding).create_storyboard(
            raw_pages=visuals.get("report_pages", []),
            semantic_model=semantic_model,
            dax=dax,
        )
        theme_definition = ThemeEngine().generate(
            theme_mode=theme_mode,
            branding=branding,
            measures=[measure.get("measure_name") for measure in dax.get("measures", []) if measure.get("measure_name")],
        )
        layout_definition = LayoutEngine().generate_layout(storytelling["storytelling_pages"])
        report_definition = self._build_report_definition(
            layout_definition,
            semantic_model,
            dax,
            theme_definition,
            storytelling,
        )
        measures_definition = self._build_measures_definition(dax)
        visuals_definition = self._build_visuals_definition(report_definition)

        return {
            "report": report_definition,
            "layout": layout_definition,
            "theme": theme_definition,
            "storytelling": storytelling,
            "measures": measures_definition,
            "visuals": visuals_definition,
        }

    def save(self, output_dir: Path, report_payload: Dict[str, Any]) -> Dict[str, Path]:
        output_dir.mkdir(parents=True, exist_ok=True)
        file_map = {}

        report_file = output_dir / "report.json"
        report_file.write_text(json.dumps(report_payload["report"], indent=2, default=str))
        file_map["report"] = report_file

        layout_dir = output_dir / "Metadata"
        layout_dir.mkdir(parents=True, exist_ok=True)

        layout_file = layout_dir / "layout.json"
        layout_file.write_text(json.dumps(report_payload["layout"], indent=2, default=str))
        file_map["layout"] = layout_file

        measures_file = layout_dir / "measures.json"
        measures_file.write_text(json.dumps(report_payload["measures"], indent=2, default=str))
        file_map["measures"] = measures_file

        visuals_file = layout_dir / "visuals.json"
        visuals_file.write_text(json.dumps(report_payload["visuals"], indent=2, default=str))
        file_map["visuals"] = visuals_file

        theme_file = layout_dir / "theme.json"
        theme_file.write_text(json.dumps(report_payload["theme"], indent=2, default=str))
        file_map["theme"] = theme_file

        storytelling_file = layout_dir / "storytelling.json"
        storytelling_file.write_text(json.dumps(report_payload["storytelling"], indent=2, default=str))
        file_map["storytelling"] = storytelling_file

        return file_map

    def _build_report_definition(
        self,
        layout_definition: Dict[str, Any],
        semantic_model: Dict[str, Any],
        dax: Dict[str, Any],
        theme: Dict[str, Any],
        storytelling: Dict[str, Any],
    ) -> Dict[str, Any]:
        return {
            "report_name": self.report_name,
            "created_at": datetime.utcnow().isoformat() + "Z",
            "theme": theme,
            "storytelling": storytelling,
            "pages": layout_definition.get("pages", []),
            "page_navigation": storytelling.get("story_navigation", []),
            "data_source": self._build_data_source_summary(semantic_model),
            "visual_summary": {
                "page_count": len(layout_definition.get("pages", [])),
                "visual_count": sum(len(page.get("visuals", [])) for page in layout_definition.get("pages", [])),
                "kpi_count": sum(
                    1
                    for page in layout_definition.get("pages", [])
                    for visual in page.get("visuals", [])
                    if visual.get("visual_type") == "KPI Card"
                ),
            },
        }

    def _build_layout_definition(self, report_definition: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "report_name": report_definition.get("report_name"),
            "layout_version": report_definition.get("layout_version", "2.0"),
            "pages": [
                {
                    "page_name": page.get("page_name"),
                    "page_index": page.get("page_index"),
                    "page_description": page.get("page_description"),
                    "sections": page.get("sections", []),
                    "visual_positions": [visual.get("position") for visual in page.get("visuals", [])],
                    "page_layout": page.get("page_layout", {}),
                }
                for page in report_definition.get("pages", [])
            ],
        }

    def _build_measures_definition(self, dax: Dict[str, Any]) -> List[Dict[str, Any]]:
        measures = []
        for measure in dax.get("measures", []):
            measures.append(
                {
                    "name": measure.get("measure_name", "Unknown Measure"),
                    "expression": measure.get("dax_expression", ""),
                    "description": measure.get("description", "Auto-generated DAX measure"),
                    "format": measure.get("formatString", "#,0.00"),
                }
            )
        return measures

    def _build_visuals_definition(self, report_definition: Dict[str, Any]) -> Dict[str, Any]:
        visuals = []
        for page in report_definition.get("pages", []):
            for visual in page.get("visuals", []):
                visuals.append(
                    {
                        "visual_id": visual.get("visual_id"),
                        "page_name": page.get("page_name"),
                        "visual_type": visual.get("visual_type"),
                        "measure": visual.get("measure"),
                        "x_axis": visual.get("x_axis"),
                        "y_axis": visual.get("y_axis"),
                        "position": visual.get("position"),
                        "drilldown": visual.get("drilldown"),
                    }
                )
        return {"visuals": visuals}

    def _build_data_fields(self, visual: Dict[str, Any]) -> List[Dict[str, str]]:
        fields = []
        if visual.get("x_axis"):
            fields.append({"field_name": visual["x_axis"], "role": "x"})
        if visual.get("y_axis"):
            fields.append({"field_name": visual["y_axis"], "role": "y"})
        if visual.get("measure"):
            fields.append({"field_name": visual["measure"], "role": "measure"})
        return fields

    def _build_drilldown_metadata(self, visual: Dict[str, Any], semantic_model: Dict[str, Any]) -> Dict[str, Any]:
        if not visual.get("drilldown"):
            return {}
        hierarchy = self._find_hierarchy_for_visual(visual, semantic_model)
        return {
            "enabled": True,
            "hierarchy": hierarchy.get("levels") if hierarchy else [],
            "detail_fields": visual.get("x_axis"),
        }

    def _find_hierarchy_for_visual(self, visual: Dict[str, Any], semantic_model: Dict[str, Any]) -> Dict[str, Any]:
        for candidate in semantic_model.get("hierarchies", []):
            levels = candidate.get("levels", [])
            if visual.get("x_axis") in levels or visual.get("y_axis") in levels:
                return candidate
        return {}

    def _build_data_source_summary(self, semantic_model: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "tables": [table.get("table_name") for table in semantic_model.get("fact_tables", []) + semantic_model.get("dimension_tables", [])],
            "relationships": len(semantic_model.get("relationships", [])),
            "hierarchies": len(semantic_model.get("hierarchies", [])),
        }

    def _layout_position(self, page_index: int, visual_index: int) -> Dict[str, int]:
        width = 600
        height = 320
        column = visual_index % 2
        row = visual_index // 2
        return {
            "x": column * width,
            "y": row * height,
            "width": width,
            "height": height,
        }
