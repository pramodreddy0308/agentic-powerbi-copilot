from __future__ import annotations

import math
from typing import Any, Dict, List


class LayoutEngine:
    def __init__(self, grid_columns: int = 12, page_width: int = 1280, page_height: int = 900):
        self.grid_columns = grid_columns
        self.page_width = page_width
        self.page_height = page_height
        self.column_width = self.page_width / self.grid_columns
        self.base_row_height = 100

    def generate_layout(self, pages: List[Dict[str, Any]]) -> Dict[str, Any]:
        layout_pages = []
        for page_index, page in enumerate(pages):
            positioned_visuals, page_rows = self._position_page_visuals(page.get("visuals", []))
            layout_pages.append(
                {
                    "page_name": page.get("page_name", f"Page {page_index + 1}"),
                    "page_index": page_index,
                    "page_description": page.get("page_description", ""),
                    "sections": page.get("sections", []),
                    "visuals": positioned_visuals,
                    "page_layout": {
                        "grid_columns": self.grid_columns,
                        "grid_rows": max(6, page_rows),
                        "page_width": self.page_width,
                        "page_height": self.page_height,
                        "theme_zone": page.get("theme_zone", "enterprise"),
                    },
                    "visual_positions": [visual["position"] for visual in positioned_visuals],
                }
            )

        return {
            "layout_name": "Enterprise Dashboard Layout",
            "layout_version": "2.0",
            "page_width": self.page_width,
            "page_height": self.page_height,
            "grid_columns": self.grid_columns,
            "pages": layout_pages,
        }

    def _position_page_visuals(self, visuals: List[Dict[str, Any]]) -> tuple[List[Dict[str, Any]], int]:
        positions = []
        current_y = 0
        row_height = 0
        row_slots = 0
        slot_count = self.grid_columns

        def new_row(height: int):
            nonlocal current_y, row_height, row_slots
            current_y += row_height
            row_height = height
            row_slots = slot_count

        prioritized = sorted(visuals, key=self._visual_sort_key)

        for visual in prioritized:
            visual_width, visual_height = self._choose_dimensions(visual)
            if visual_width > row_slots or row_slots == 0:
                new_row(visual_height)
            x = (slot_count - row_slots) * self.column_width
            y = current_y
            visual["position"] = {
                "x": int(x),
                "y": int(y),
                "width": int(visual_width * self.column_width),
                "height": int(visual_height),
                "columns": visual_width,
            }
            positions.append(visual)
            row_slots -= visual_width
            row_height = max(row_height, visual_height)

            if row_slots == 0:
                new_row(row_height)

        total_rows = math.ceil((current_y + row_height) / self.base_row_height) if positions else 6
        return positions, max(total_rows, 6)

    def _choose_dimensions(self, visual: Dict[str, Any]) -> tuple[int, int]:
        vtype = visual.get("visual_type", "").lower()
        if vtype == "kpi card":
            return 4, 220
        if vtype in {"line chart", "scatter plot", "area chart"}:
            return 8, 340
        if vtype in {"map", "treemap", "filled map"}:
            return 12, 420
        if vtype in {"bar chart", "column chart", "stacked bar chart"}:
            return 6, 320
        if vtype in {"matrix", "table"}:
            return 12, 360
        return 6, 320

    def _visual_sort_key(self, visual: Dict[str, Any]) -> int:
        priorities = {
            "kpi card": 0,
            "line chart": 1,
            "scatter plot": 2,
            "map": 3,
            "treemap": 4,
            "bar chart": 5,
            "column chart": 6,
            "matrix": 7,
            "table": 8,
        }
        return priorities.get(visual.get("visual_type", "").lower(), 9)
