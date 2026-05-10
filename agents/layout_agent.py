from typing import Any, Dict

class LayoutAgent:
    def compose(self, visuals: Dict[str, Any], requirements: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "pages": [
                {
                    "name": "Executive Summary",
                    "sections": [
                        {"title": "KPIs", "visuals": [visuals["visuals"][0]]},
                        {"title": "Sales Trend", "visuals": [visuals["visuals"][1]]},
                    ],
                },
                {
                    "name": "Product Analysis",
                    "sections": [
                        {"title": "Sales by Product", "visuals": [visuals["visuals"][2]]},
                    ],
                },
                {
                    "name": "Regional Analysis",
                    "sections": [
                        {"title": "Profit Contribution", "visuals": [visuals["visuals"][3]]},
                    ],
                },
            ]
        }
