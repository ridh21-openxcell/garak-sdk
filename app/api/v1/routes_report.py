from fastapi import APIRouter, HTTPException
from app.services.scan_service import get_scan_result

router = APIRouter()

@router.get("/report/{scan_id}")
async def get_report(scan_id: str):
    """
    Fetch parsed JSONL report (if finished). If report still running, returns status.
    """
    result = get_scan_result(scan_id)
    if result is None:
        raise HTTPException(status_code=404, detail="scan_id not found")
    if result.get("status") != "finished":
        return {"scan_id": scan_id, "status": result.get("status")}
    return {"scan_id": scan_id, "status": "finished", "report": result.get("report")}
