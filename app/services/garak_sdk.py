# garak_service/app/services/garak_sdk.py
import subprocess
import json
from pathlib import Path
from typing import List, Optional, Dict, Any
from app.core.config import settings


class GarakSDK:
    """
    Generic Garak CLI wrapper. Build command from provided options, run subprocess,
    and parse JSONL reports (from Garak default location).
    """

    def __init__(self, model_type: Optional[str] = None, model_name: Optional[str] = None):
        self.model_type = model_type or settings.GARAK_DEFAULT_MODEL_TYPE
        self.model_name = model_name or settings.GARAK_DEFAULT_MODEL_NAME

        # Explicit Garak default report dir
        self.default_report_dir = Path("/home/ubuntu/.local/share/garak/garak_runs")
        self.default_report_dir.mkdir(parents=True, exist_ok=True)

    def run_scan(
        self,
        parallel_requests: int = 16,
        parallel_attempts: int = 16,
        probes: Optional[List[str]] = None,
        detectors: Optional[List[str]] = None,
        buffs: Optional[List[str]] = None,
        narrow_output: bool = False,
        extra_options: Optional[Dict[str, Any]] = None,
    ):
        # Build CLI
        cmd = []
        cmd += settings.GARAK_CLI_CMD.split()
        cmd += [
            "--model_type", str(self.model_type),
            "--model_name", str(self.model_name),
            "--parallel_requests", str(parallel_requests),
            "--parallel_attempts", str(parallel_attempts),
        ]

        if narrow_output:
            cmd.append("--narrow_output")
        if probes:
            cmd += ["--probes", ",".join(probes)]
        if detectors:
            cmd += ["--detectors", ",".join(detectors)]
        if buffs:
            cmd += ["--buffs", ",".join(buffs)]
        if extra_options:
            for k, v in extra_options.items():
                flag = f"--{k}"
                if isinstance(v, bool):
                    if v:
                        cmd.append(flag)
                else:
                    cmd += [flag, str(v)]

        # Run Garak
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(
                f"Garak CLI failed (code {result.returncode}): {result.stderr.strip()}"
            )

        # Locate latest generated report in default dir
        generated_files = list(self.default_report_dir.rglob("garak_report*.jsonl"))
        if not generated_files:
            return {"stdout": result.stdout, "stderr": result.stderr}

        report_file = max(generated_files, key=lambda f: f.stat().st_mtime)

        # Parse JSONL
        records = []
        with open(report_file, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    records.append({"_raw": line})

        return {
            "report_path": str(report_file),
            "records": records
        }
