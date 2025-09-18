# garak_service/app/services/scan_service.py
import uuid
import asyncio
from typing import Dict, Any
from fastapi import BackgroundTasks
from app.services.garak_sdk import GarakSDK
from app.utils.file_utils import make_report_path

# In-memory store for scan metadata & results. Replace with DB in production.
_SCANS: Dict[str, Dict[str, Any]] = {}


def start_scan(request, background_tasks: BackgroundTasks) -> str:
    """
    Kick off a Garak scan in background and return scan_id.
    request is a pydantic model with attributes: model_type, model_name, probes, parallel_requests, parallel_attempts, extra_options
    """
    scan_id = str(uuid.uuid4())
    _SCANS[scan_id] = {"status": "queued", "request": request.dict(), "report_path": None, "report": None}

    # background task uses run_scan_task
    background_tasks.add_task(run_scan_task, scan_id, request.dict())
    return scan_id


def get_scan_status(scan_id: str):
    return _SCANS.get(scan_id)


def get_scan_result(scan_id: str):
    return _SCANS.get(scan_id)


def run_scan_task(scan_id: str, request_dict: Dict):
    """
    Synchronous worker executed by FastAPI BackgroundTasks.
    We run Garak synchronously (it's heavy) and store parsed JSONL in memory.
    """
    _SCANS[scan_id]["status"] = "running"
    try:
        sdk = GarakSDK(
            model_type=request_dict.get("model_type"),
            model_name=request_dict.get("model_name"),
            report_dir=request_dict.get("report_dir")
        )
        report_path = make_report_path(scan_id, sdk.report_dir)
        # run scan
        records = sdk.run_scan(
            report=str(report_path),
            parallel_requests=request_dict.get("parallel_requests", 16),
            parallel_attempts=request_dict.get("parallel_attempts", 16),
            probes=request_dict.get("probes"),
            detectors=request_dict.get("detectors"),
            buffs=request_dict.get("buffs"),
            narrow_output=request_dict.get("narrow_output", False),
            extra_options=request_dict.get("extra_options"),
        )
        _SCANS[scan_id]["status"] = "finished"
        _SCANS[scan_id]["report_path"] = str(report_path)
        _SCANS[scan_id]["report"] = records
    except Exception as e:
        _SCANS[scan_id]["status"] = "failed"
        _SCANS[scan_id]["error"] = str(e)
