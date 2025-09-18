# garak_service/app/api/v1/routes_scan.py
from fastapi import APIRouter, BackgroundTasks, HTTPException, Depends
from typing import Any
from app.models.scan_request import ScanStartRequest
from app.models.scan_response import ScanStartResponse
from app.services.scan_service import start_scan, get_scan_status
from app.core.config import settings

router = APIRouter()

@router.post("/scan", response_model=ScanStartResponse)
async def start_scan_endpoint(req: ScanStartRequest, background_tasks: BackgroundTasks):
    """
    Start a Garak scan. This returns immediately with a scan_id.
    Long-running scan runs in background and results can be fetched via /report/{scan_id}
    """
    try:
        scan_id = start_scan(req, background_tasks)
        return ScanStartResponse(scan_id=scan_id, message="Scan started")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/scan/{scan_id}/status")
async def scan_status(scan_id: str):
    status = get_scan_status(scan_id)
    if status is None:
        raise HTTPException(status_code=404, detail="scan_id not found")
    return status
