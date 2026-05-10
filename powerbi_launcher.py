from __future__ import annotations

import logging
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class PowerBILauncher:

    COMMON_LOCATIONS = [
        r"C:\Program Files\Microsoft Power BI Desktop\bin\PBIDesktop.exe",
        r"C:\Program Files\Power BI Desktop\bin\PBIDesktop.exe",
        r"C:\Program Files (x86)\Microsoft Power BI Desktop\bin\PBIDesktop.exe",
        r"C:\Program Files (x86)\Power BI Desktop\bin\PBIDesktop.exe",
    ]

    REGISTRY_PATHS = [
        r"SOFTWARE\Microsoft\Power BI Desktop",
        r"SOFTWARE\Wow6432Node\Microsoft\Power BI Desktop",
    ]

    def __init__(self, custom_path: Optional[str | Path] = None):

        self.custom_path = Path(custom_path) if custom_path else None
        self.detected_exe: Optional[Path] = None

    def detect_from_registry(self) -> Optional[Path]:

        if not sys.platform.startswith("win"):
            return None

        try:
            import winreg
        except ImportError:
            logger.debug("winreg not available")
            return None

        for reg_path in self.REGISTRY_PATHS:

            try:
                key = winreg.OpenKey(
                    winreg.HKEY_LOCAL_MACHINE,
                    reg_path
                )

                install_path = winreg.QueryValueEx(
                    key,
                    "InstallDir"
                )[0]

                exe_path = (
                    Path(install_path)
                    / "bin"
                    / "PBIDesktop.exe"
                )

                if exe_path.exists():
                    logger.info(
                        f"Found Power BI Desktop via registry: {exe_path}"
                    )
                    return exe_path

                winreg.CloseKey(key)

            except Exception:
                continue

        return None

    def detect_from_paths(self) -> Optional[Path]:

        for location in self.COMMON_LOCATIONS:

            candidate = Path(location)

            if candidate.exists():
                logger.info(
                    f"Found Power BI Desktop: {candidate}"
                )
                return candidate

        exe_path = shutil.which("PBIDesktop.exe")

        if exe_path:
            logger.info(
                f"Found Power BI Desktop in PATH: {exe_path}"
            )
            return Path(exe_path)

        return None

    def detect_powerbi_desktop(self) -> Optional[Path]:

        if self.detected_exe is not None:
            return self.detected_exe

        if self.custom_path and self.custom_path.exists():

            logger.info(
                f"Using custom Power BI path: {self.custom_path}"
            )

            self.detected_exe = self.custom_path
            return self.detected_exe

        exe = self.detect_from_registry()

        if exe:
            self.detected_exe = exe
            return exe

        exe = self.detect_from_paths()

        if exe:
            self.detected_exe = exe
            return exe

        logger.warning(
            "Power BI Desktop not found on this machine"
        )

        return None

    def validate_project_path(
        self,
        project_path: Path
    ) -> Path:

        project_path = Path(project_path)

        # Direct PBIP file or definition file
        if project_path.is_file():
            if project_path.name == "report.pbip":
                pbip_file = project_path
            elif project_path.name == "definition.pbir":
                pbip_file = project_path.parent / "report.pbip"
            else:
                logger.info(
                    f"Using Power BI file: {project_path}"
                )
                return project_path

            project_root = pbip_file.parent
            print(f"PBIP file: {pbip_file}")
            print(f"Project root: {project_root}")

            required = [
                pbip_file,
                project_root / "definition.pbir",
                project_root / "Report" / "report.json",
                project_root / "SemanticModel" / "model.tmdl",
            ]
            for required_path in required:
                if not required_path.exists():
                    raise FileNotFoundError(
                        f"Missing required PBIP artifact: {required_path}"
                    )

            logger.info(
                f"Validated PBIP project root: {project_root}"
            )
            return pbip_file

        # Folder supplied
        if project_path.is_dir():
            if project_path.name == "report.pbip":
                raise FileNotFoundError(
                    f"Expected PBIP entry file but received a directory: {project_path}"
                )
            pbip_file = project_path / "report.pbip"
            project_root = project_path
            print(f"PBIP file: {pbip_file}")
            print(f"Project root: {project_root}")

            required = [
                pbip_file,
                project_root / "definition.pbir",
                project_root / "Report" / "report.json",
                project_root / "SemanticModel" / "model.tmdl",
            ]
            for required_path in required:
                if not required_path.exists():
                    raise FileNotFoundError(
                        f"Missing required PBIP artifact: {required_path}"
                    )

            logger.info(
                f"Validated PBIP folder: {project_path}"
            )
            return pbip_file

        raise FileNotFoundError(
            f"Invalid PBIP project path: {project_path}"
        )

    def launch(
        self,
        project_path: Path
    ) -> Dict[str, str]:

        target = self.validate_project_path(
            project_path
        )

        exe = self.detect_powerbi_desktop()

        if exe is None:
            raise FileNotFoundError(
                "Power BI Desktop executable not found."
            )

        if not target.exists():
            raise FileNotFoundError(
                f"Launch target does not exist: {target}"
            )

        if not target.is_file():
            raise FileNotFoundError(
                f"Launch target is not a file: {target}"
            )

        project_root = target.parent
        final_report = project_root / "Report" / "report.json"
        final_model = project_root / "SemanticModel" / "model.tmdl"
        final_definition = project_root / "definition.pbir"

        print(f"FINAL PBIP PATH: {target}")
        print(f"Project root: {project_root}")
        print(f"REPORT EXISTS: {final_report.exists()}")
        print(f"MODEL EXISTS: {final_model.exists()}")
        print(f"DEFINITION EXISTS: {final_definition.exists()}")

        subprocess.Popen([
            str(exe),
            str(target)
        ])

        logger.info(
            f"Launched Power BI Desktop with: {target}"
        )

        return {
            "powerbi_executable": str(exe),
            "opened_target": str(target),
        }

    def get_installation_guidance(self) -> str:

        return (
            "\nPower BI Desktop not found.\n"
            "Install from:\n"
            "https://powerbi.microsoft.com/desktop/\n"
        )