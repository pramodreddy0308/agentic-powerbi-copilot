import json
import traceback
from pathlib import Path
from typing import List, Union

from orchestrator import AgentOrchestrator
from pbip_exporter import PBIPExporter
from powerbi_launcher import PowerBILauncher


def main(input_sources: Union[str, List[str]] = None):

    print("\n================================")
    print("AGENTIC ANALYTICS ENGINE")
    print("================================")

    input_sources = input_sources or ["data/Retail_Analysis.csv"]

    if isinstance(input_sources, str):
        input_sources = [input_sources]

    # Validate inputs
    for source in input_sources:

        if not Path(source).exists():

            raise FileNotFoundError(
                f"Input source not found: {source}"
            )

    orchestrator = AgentOrchestrator()

    try:

        results = orchestrator.execute(
            input_sources
        )

    except Exception:

        print(
            "\n========== ORCHESTRATOR FULL TRACEBACK =========="
        )

        traceback.print_exc()

        raise

    print("\n================================")
    print("FINAL OUTPUT")
    print("================================")

    print(
        json.dumps(
            results,
            indent=2,
            default=str
        )
    )

    # Save execution summary
    summary_path = (
        Path("outputs/logs")
        / "final_execution_summary.json"
    )

    summary_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    summary_path.write_text(
        json.dumps(
            results,
            indent=2,
            default=str
        )
    )

    print(
        f"\nExecution summary saved to: {summary_path}"
    )

    # Extract PBIP path
    pbip_path = None

    if isinstance(results, dict):

        pbip_path = (
            results
            .get("execution_summary", {})
            .get("pbip_project_path")
        )

    if pbip_path:

        # IMPORTANT:
        # PBIP path should ALREADY point
        # directly to report.pbip FILE
        pbip_project_path = Path(pbip_path)

        print(
            f"\nFINAL PBIP PATH: {pbip_project_path}"
        )

        # Validate PBIP file
        if not pbip_project_path.exists():

            raise FileNotFoundError(
                f"Expected PBIP entry file not found: "
                f"{pbip_project_path}"
            )

        # Validate project structure
        project_root = pbip_project_path.parent

        report_json = (
            project_root
            / "Report"
            / "report.json"
        )

        model_tmdl = (
            project_root
            / "SemanticModel"
            / "model.tmdl"
        )

        definition_file = (
            project_root
            / "definition.pbir"
        )

        print(
            f"REPORT EXISTS: {report_json.exists()}"
        )

        print(
            f"MODEL EXISTS: {model_tmdl.exists()}"
        )

        print(
            f"DEFINITION EXISTS: "
            f"{definition_file.exists()}"
        )

        if not report_json.exists():

            raise FileNotFoundError(
                f"Missing report artifact: "
                f"{report_json}"
            )

        if not model_tmdl.exists():

            raise FileNotFoundError(
                f"Missing semantic model artifact: "
                f"{model_tmdl}"
            )

        if not definition_file.exists():

            raise FileNotFoundError(
                f"Missing PBIR definition: "
                f"{definition_file}"
            )

        # Export ZIP archive
        exporter = PBIPExporter()

        try:

            archive_info = exporter.export_as_zip(
                project_root,
                project_name="generated_report"
            )

            print(
                f"PBIP archive created: "
                f"{archive_info['archive_path']}"
            )

        except Exception as exc:

            print(
                f"Warning: unable to create "
                f"PBIP archive: {exc}"
            )

        # Launch Power BI
        launcher = PowerBILauncher()

        pbi_exe = (
            launcher.detect_powerbi_desktop()
        )

        if pbi_exe:

            print(
                f"Power BI Desktop detected at: "
                f"{pbi_exe}"
            )

            try:

                launch_info = launcher.launch(
                    pbip_project_path
                )

                print(
                    f"Launched Power BI Desktop "
                    f"with project: "
                    f"{launch_info['opened_target']}"
                )

            except Exception as exc:

                print(
                    f"Error launching "
                    f"Power BI Desktop: {exc}"
                )

        else:

            print(
                launcher.get_installation_guidance()
            )

    else:

        print(
            "No PBIP project path was generated "
            "by the orchestrator."
        )


if __name__ == "__main__":

    main()