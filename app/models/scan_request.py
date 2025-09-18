# garak_service/app/models/scan_request.py
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class ScanStartRequest(BaseModel):
    user_id: str
    # Provider/model choices
    model_type: Optional[str] = None
    model_name: Optional[str] = None
    # Garak options
    probes: Optional[List[str]] = None
    detectors: Optional[List[str]] = None
    buffs: Optional[List[str]] = None
    parallel_requests: Optional[int] = 16
    parallel_attempts: Optional[int] = 16
    narrow_output: Optional[bool] = False
    extra_options: Optional[Dict[str, Any]] = None
    # optional report dir override
    report_dir: Optional[str] = None
