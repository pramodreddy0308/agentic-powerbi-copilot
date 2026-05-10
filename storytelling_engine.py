from __future__ import annotations

from typing import Any, Dict, List, Optional


class StorytellingEngine:
    def __init__(self, branding: Optional[Dict[str, Any]] = None):
        self.branding = branding or {}

    def create_storyboard(
        self,
        raw_pages: List[Dict[str, Any]],
        semantic_model: Dict[str, Any],
        dax: Dict[str, Any],
    ) -> Dict[str, Any]:
        visuals = [visual for page in raw_pages for visual in page.get("visuals", [])]
        kpis = [v for v in visuals if v.get("visual_type") == "KPI Card"]
        trend_visuals = [v for v in visuals if v.get("visual_type") in {"Line Chart", "Scatter Plot", "Area Chart"}]
        geo_visuals = [v for v in visuals if v.get("visual_type") in {"Map", "Treemap", "Filled Map"}]
        category_visuals = [v for v in visuals if v.get("visual_type") in {"Bar Chart", "Column Chart", "Stacked Bar Chart"}]
        detail_visuals = [v for v in visuals if v.get("visual_type") in {"Matrix", "Table"}]

        story_pages: List[Dict[str, Any]] = []
        if kpis:
            story_pages.append(self._build_page(
                "Executive Summary",
                "A concise top-level view of the business with prioritized KPIs and executive insights.",
                kpis,
            ))

        if trend_visuals:
            story_pages.append(self._build_page(
                "Trends Analysis",
                "Trend analysis surfaces momentum, seasonality, and leading indicators.",
                trend_visuals,
            ))

        if geo_visuals:
            story_pages.append(self._build_page(
                "Geographic Analysis",
                "Geographic insights reveal regional performance and market distribution.",
                geo_visuals,
            ))

        if category_visuals:
            story_pages.append(self._build_page(
                "Product/Category Analysis",
                "Product and category views prioritize revenue drivers and customer segments.",
                category_visuals,
            ))

        if detail_visuals:
            story_pages.append(self._build_page(
                "Operational Detail",
                "Operational detail supports drill-down analysis and cross-filtering workflows.",
                detail_visuals,
            ))

        if not story_pages:
            story_pages.append(self._build_page(
                "Insights Overview",
                "A structured overview of the available analytics visuals.",
                visuals,
            ))

        navigation = [
            {
                "page_name": page["page_name"],
                "anchor": self._build_anchor(page["page_name"]),
                "summary": page["page_description"],
                "priority": self._page_priority(page["page_name"]),
            }
            for page in story_pages
        ]

        return {
            "storytelling_pages": story_pages,
            "story_navigation": sorted(navigation, key=lambda item: item["priority"]),
        }

    def _build_page(self, name: str, description: str, visuals: List[Dict[str, Any]]) -> Dict[str, Any]:
        page_visuals = []
        for visual in visuals:
            page_visuals.append({
                **visual,
                "priority": self._priority_for_visual(visual),
                "story_section": self._section_for_visual(visual),
            })

        sections = self._build_sections(page_visuals)
        return {
            "page_name": name,
            "page_description": description,
            "sections": sections,
            "visuals": page_visuals,
        }

    def _build_sections(self, visuals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not visuals:
            return []

        section_map: Dict[str, List[Dict[str, Any]]] = {}
        for visual in visuals:
            section = visual.get("story_section", "Key Insights")
            section_map.setdefault(section, []).append(visual)

        return [
            {
                "section_title": section_title,
                "section_description": self._section_description(section_title),
                "visual_count": len(section_visuals),
                "visuals": section_visuals,
            }
            for section_title, section_visuals in section_map.items()
        ]

    def _section_for_visual(self, visual: Dict[str, Any]) -> str:
        vtype = visual.get("visual_type", "").lower()
        if vtype == "kpi card":
            return "Executive KPIs"
        if vtype in {"line chart", "scatter plot", "area chart"}:
            return "Trend Signals"
        if vtype in {"map", "treemap", "filled map"}:
            return "Geographic Story"
        if vtype in {"bar chart", "column chart", "stacked bar chart"}:
            return "Category Performance"
        if vtype in {"matrix", "table"}:
            return "Operational Details"
        return "Additional Insights"

    def _section_description(self, section_title: str) -> str:
        descriptions = {
            "Executive KPIs": "Top-level metrics that inform business direction and performance.",
            "Trend Signals": "Key trends and momentum drivers over time.",
            "Geographic Story": "Regional and location-based analysis for strategic planning.",
            "Category Performance": "Product and segment performance summaries.",
            "Operational Details": "Detailed operational tables and drill-down analytics.",
            "Additional Insights": "Supplementary visuals that support deeper analysis.",
        }
        return descriptions.get(section_title, "A relevant section for data storytelling.")

    def _priority_for_visual(self, visual: Dict[str, Any]) -> int:
        return {
            "KPI Card": 0,
            "Line Chart": 1,
            "Scatter Plot": 2,
            "Map": 3,
            "Treemap": 4,
            "Bar Chart": 5,
            "Column Chart": 6,
            "Matrix": 7,
            "Table": 8,
        }.get(visual.get("visual_type"), 9)

    def _build_anchor(self, page_name: str) -> str:
        return page_name.lower().replace(" ", "-")

    def _page_priority(self, page_name: str) -> int:
        priorities = {
            "Executive Summary": 0,
            "Trends Analysis": 1,
            "Geographic Analysis": 2,
            "Product/Category Analysis": 3,
            "Operational Detail": 4,
            "Insights Overview": 5,
        }
        return priorities.get(page_name, 9)
