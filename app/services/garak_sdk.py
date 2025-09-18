# garak_service/app/services/garak_sdk.py
import subprocess
import json
from pathlib import Path
from typing import List, Optional, Dict, Any
from app.core.config import settings

class GarakSDK:
    """
    Generic Garak CLI wrapper. Build command from provided options, run subprocess,
    and parse JSONL reports.
    """

    def __init__(self, model_type: Optional[str] = None, model_name: Optional[str] = None, report_dir: Optional[str] = None):
        self.model_type = model_type or settings.GARAK_DEFAULT_MODEL_TYPE
        self.model_name = model_name or settings.GARAK_DEFAULT_MODEL_NAME
        self.report_dir = Path(report_dir or settings.GARAK_REPORT_DIR)
        self.report_dir.mkdir(parents=True, exist_ok=True)

    def run_scan(
        self,
        report: Optional[str] = None,
        parallel_requests: int = 16,
        parallel_attempts: int = 16,
        probes: Optional[List[str]] = None,
        detectors: Optional[List[str]] = None,
        buffs: Optional[List[str]] = None,
        narrow_output: bool = False,
        extra_options: Optional[Dict[str, Any]] = None,
    ):
        report_file = Path(report) if report else self.report_dir / "garak_report.jsonl"

        # build CLI command
        cmd = []
        # If user provided GARAK_CLI_CMD like "python -m garak", split it
        cmd += settings.GARAK_CLI_CMD.split()
        cmd += [
            "--model_type", str(self.model_type),
            "--model_name", str(self.model_name),
            "--parallel_requests", str(parallel_requests),
            "--parallel_attempts", str(parallel_attempts),
            "--report", str(report_file),
            "--report_format", "jsonl",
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

        # execute
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"Garak CLI failed (code {result.returncode}): {result.stderr.strip()}")

        # parse jsonl
        if report_file.exists() and report_file.suffix == ".jsonl":
            records = []
            with open(report_file, "r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        records.append(json.loads(line))
                    except json.JSONDecodeError:
                        # skip malformed line but include raw
                        records.append({"_raw": line})
            return records
        # fallback: return stdout
        return [{"stdout": result.stdout}]
