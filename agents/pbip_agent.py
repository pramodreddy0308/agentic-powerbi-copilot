from pathlib import Path

from pbip_builder import PBIPBuilder


class PBIPAgent:

    def __init__(self, output_path: Path | str = "outputs/pbip"):
        self.builder = PBIPBuilder(output_path=output_path)

    def generate(
        self,
        semantic_model,
        visuals,
        dax,
        profile=None,
    ):

        return self.builder.build_project(
            semantic_model=semantic_model,
            visuals=visuals,
            dax=dax,
            profile=profile,
            project_name="AgenticAnalyticsReport",
        )
