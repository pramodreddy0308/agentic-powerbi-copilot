from __future__ import annotations

import logging
import shutil
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class PBIPExporter:
    def __init__(self, archive_path: Path | str = "outputs/archives"):
        self.archive_path = Path(archive_path)
        self.archive_path.mkdir(parents=True, exist_ok=True)

    def export_as_zip(
        self,
        project_path: Path | str,
        project_name: str = "generated_report",
        archive_suffix: Optional[str] = None,
    ) -> Dict[str, str]:
        project_path = Path(project_path)
        if not project_path.exists():
            raise FileNotFoundError(f"Project path not found: {project_path}")

        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        archive_name = f"{project_name}_{timestamp}"
        if archive_suffix:
            archive_name = f"{archive_name}_{archive_suffix}"

        archive_file = self.archive_path / f"{archive_name}.zip"

        logger.info(f"Creating PBIP archive: {archive_file}")

        with zipfile.ZipFile(archive_file, "w", zipfile.ZIP_DEFLATED) as zf:
            for file_path in project_path.rglob("*"):
                if file_path.is_file():
                    arcname = file_path.relative_to(project_path.parent)
                    zf.write(file_path, arcname=arcname)
                    logger.debug(f"  Added to archive: {arcname}")

        logger.info(f"PBIP archive created: {archive_file} ({archive_file.stat().st_size} bytes)")

        return {
            "archive_path": str(archive_file),
            "archive_name": archive_name,
            "project_name": project_name,
            "timestamp": timestamp,
            "file_size_bytes": archive_file.stat().st_size,
            "created_at": datetime.utcnow().isoformat() + "Z",
        }

    def export_as_pbip_copy(
        self,
        project_path: Path | str,
        destination_name: str = "AgenticAnalyticsReport",
    ) -> Dict[str, str]:
        project_path = Path(project_path)
        if not project_path.exists():
            raise FileNotFoundError(f"Project path not found: {project_path}")

        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        dest_dir = self.archive_path / f"{destination_name}_{timestamp}.pbip"

        logger.info(f"Copying PBIP project to: {dest_dir}")
        shutil.copytree(project_path, dest_dir, dirs_exist_ok=True)
        logger.info(f"PBIP project copied: {dest_dir}")

        return {
            "project_copy_path": str(dest_dir),
            "destination_name": destination_name,
            "timestamp": timestamp,
            "created_at": datetime.utcnow().isoformat() + "Z",
        }

    def get_latest_archive(self) -> Optional[Path]:
        archives = sorted(self.archive_path.glob("*.zip"), key=lambda p: p.stat().st_mtime, reverse=True)
        return archives[0] if archives else None
