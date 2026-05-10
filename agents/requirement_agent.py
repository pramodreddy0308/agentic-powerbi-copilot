from typing import Dict

class RequirementAgent:
    def extract_requirements(self, business_problem: str, kpis: str, dimensions: str, data_source: str) -> Dict:
        return {
            "business_problem": business_problem,
            "kpis": [kpi.strip() for kpi in kpis.split(",") if kpi.strip()],
            "dimensions": [dim.strip() for dim in dimensions.split(",") if dim.strip()],
            "data_source": data_source,
        }
