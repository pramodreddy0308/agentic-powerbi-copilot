from __future__ import annotations

import json
import logging
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from report_generator import ReportGenerator
from tmdl_generator import TMDLGenerator

logger = logging.getLogger(__name__)


class PBIPBuilder:

    def __init__(
        self,
        output_path: Path | str = "outputs/pbip"
    ):
        self.output_path = Path(output_path)

    def build_project(
        self,
        semantic_model: Dict[str, Any],
        visuals: Dict[str, Any],
        dax: Dict[str, Any],
        profile: Optional[Dict[str, Any]] = None,
        project_name: str = "AgenticAnalyticsReport",
    ) -> Dict[str, Any]:

        # Prevent invalid file/folder conflicts
        if (
            self.output_path.exists()
            and self.output_path.is_file()
        ):

            if self._is_writable(
                self.output_path
            ):

                logger.debug(
                    f"Removing stale PBIP output file: "
                    f"{self.output_path}"
                )

                self.output_path.unlink()

            else:

                raise FileExistsError(
                    f"Cannot use PBIP output path "
                    f"because it exists as a locked file: "
                    f"{self.output_path}"
                )

        logger.info(
            f"Starting PBIP generation at: "
            f"{self.output_path}"
        )

        project_root = self.output_path

        project_root.mkdir(
            parents=True,
            exist_ok=True
        )

        # Correct PBIP folder structure
        report_dir = (
            project_root / "Report"
        )

        semantic_dir = (
            project_root / "SemanticModel"
        )

        metadata_dir = (
            project_root / "Metadata"
        )

        report_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        semantic_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        metadata_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        # Cleanup stale generated artifacts
        self._cleanup_generated_files(
            project_root
        )

        # Generate semantic model
        tmdl = TMDLGenerator(
            project_name=(
                f"{project_name}Model"
            )
        ).generate(
            semantic_model=semantic_model
        )

        tmdl_path = (
            semantic_dir / "model.tmdl"
        )

        self._write_json_file(
            tmdl_path,
            tmdl,
            "semantic model",
        )

        # Generate report metadata
        report_payload = ReportGenerator(
            report_name=project_name
        ).generate(
            visuals=visuals,
            semantic_model=semantic_model,
            dax=dax,
        )

        # Report definition
        report_file = (
            report_dir / "report.json"
        )

        self._write_json_file(
            report_file,
            report_payload["report"],
            "report metadata",
        )

        # Metadata artifacts
        metadata_files = {
            "layout.json": (
                report_payload["layout"]
            ),
            "theme.json": (
                report_payload["theme"]
            ),
            "storytelling.json": (
                report_payload[
                    "storytelling"
                ]
            ),
            "measures.json": (
                report_payload["measures"]
            ),
            "visuals.json": (
                report_payload["visuals"]
            ),
        }

        for filename, payload in (
            metadata_files.items()
        ):

            file_path = (
                metadata_dir / filename
            )

            self._write_json_file(
                file_path,
                payload,
                f"metadata {filename}",
            )

        # PBIR definition
        definition = (
            self._build_definition()
        )

        definition_file = (
            project_root
            / "definition.pbir"
        )

        self._write_json_file(
            definition_file,
            definition,
            "PBIR definition",
        )

        # PBIP entry file
        entry_point = (
            self._build_entry_point()
        )

        entry_file = (
            project_root / "report.pbip"
        )

        self._write_json_file(
            entry_file,
            entry_point,
            "PBIP entry point",
        )

        # Final validation
        self._validate_generated_files(
            project_root
        )

        return {
            "project_root": str(
                project_root
            ),
            "entry_file": str(
                entry_file
            ),
            "definition_file": str(
                definition_file
            ),
            "report_file": str(
                report_file
            ),
            "tmdl_file": str(
                tmdl_path
            ),
            "layout_file": str(
                metadata_dir
                / "layout.json"
            ),
            "theme_file": str(
                metadata_dir
                / "theme.json"
            ),
            "storytelling_file": str(
                metadata_dir
                / "storytelling.json"
            ),
            "measures_file": str(
                metadata_dir
                / "measures.json"
            ),
            "visuals_file": str(
                metadata_dir
                / "visuals.json"
            ),
            "created_at": (
                datetime.utcnow()
                .isoformat() + "Z"
            ),
            "project_name": (
                project_name
            ),
        }

    def _build_definition(
        self
    ) -> Dict[str, Any]:

        # Minimal valid PBIR schema
        return {
            "version": "4.0"
        }

    def _build_entry_point(
        self
    ) -> Dict[str, Any]:

        # IMPORTANT:
        # semanticModel must NOT
        # be declared explicitly.
        # Power BI auto-discovers it.

        return {
            "version": "1.0",
            "artifacts": [
                {
                    "report": {
                        "path": "./Report"
                    }
                }
            ]
        }

    def _validate_generated_files(
        self,
        project_root: Path,
    ) -> None:

        required_files = [
            (
                project_root
                / "report.pbip"
            ),
            (
                project_root
                / "definition.pbir"
            ),
            (
                project_root
                / "Report"
                / "report.json"
            ),
            (
                project_root
                / "SemanticModel"
                / "model.tmdl"
            ),
        ]

        missing = [
            str(path)
            for path in required_files
            if not path.exists()
        ]

        for path in required_files:

            logger.debug(
                f"Generated file check: "
                f"{path} -> {path.exists()}"
            )

        if missing:

            logger.error(
                f"PBIP generation failed, "
                f"missing artifacts: {missing}"
            )

            raise FileNotFoundError(
                "PBIP generation incomplete. "
                "Missing files: "
                + ", ".join(missing)
            )

    def _cleanup_generated_files(
        self,
        project_root: Path,
    ) -> None:

        generated_paths = [
            (
                project_root
                / "report.pbip"
            ),
            (
                project_root
                / "definition.pbir"
            ),
            (
                project_root
                / "Report"
                / "report.json"
            ),
            (
                project_root
                / "SemanticModel"
                / "model.tmdl"
            ),
            (
                project_root
                / "Metadata"
                / "layout.json"
            ),
            (
                project_root
                / "Metadata"
                / "theme.json"
            ),
            (
                project_root
                / "Metadata"
                / "storytelling.json"
            ),
            (
                project_root
                / "Metadata"
                / "measures.json"
            ),
            (
                project_root
                / "Metadata"
                / "visuals.json"
            ),
        ]

        for path in generated_paths:

            if path.exists():

                if path.is_dir():

                    try:

                        shutil.rmtree(path)

                        logger.debug(
                            f"Removed stale PBIP "
                            f"artifact directory: "
                            f"{path}"
                        )

                    except PermissionError:

                        logger.warning(
                            "Skipping locked PBIP "
                            "artifact directory "
                            "during cleanup: %s",
                            path,
                        )

                    except OSError as exc:

                        logger.warning(
                            "Unable to remove "
                            "stale PBIP artifact "
                            "directory %s: %s. "
                            "Skipping.",
                            path,
                            exc,
                        )

                elif self._is_writable(path):

                    try:

                        path.unlink()

                        logger.debug(
                            f"Removed stale PBIP "
                            f"artifact: {path}"
                        )

                    except Exception as exc:

                        logger.warning(
                            "Unable to delete "
                            "stale PBIP artifact "
                            "%s: %s. Skipping.",
                            path,
                            exc,
                        )

                else:

                    logger.warning(
                        "Skipping locked PBIP "
                        "artifact during cleanup: "
                        "%s",
                        path,
                    )

    def _is_writable(
        self,
        path: Path
    ) -> bool:

        try:

            path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            if path.exists():

                with path.open("r+"):
                    pass

            else:

                with path.open("a"):
                    pass

                path.unlink()

            return True

        except PermissionError:

            return False

        except OSError:

            return False

    def _write_json_file(
        self,
        output_path: Path,
        payload: Any,
        description: str,
    ) -> None:

        try:

            output_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            output_path.write_text(
                json.dumps(
                    payload,
                    indent=2,
                    default=str,
                )
            )

            logger.debug(
                f"Wrote PBIP artifact: "
                f"{output_path}"
            )

        except PermissionError:

            logger.warning(
                "PBIP artifact is locked "
                "and could not be "
                "overwritten: %s",
                output_path,
            )

        except OSError as exc:

            logger.warning(
                "Unable to write PBIP "
                "artifact %s: %s",
                output_path,
                exc,
            )