# garak_service/app/models/scan_response.py
from pydantic import BaseModel
from typing import Optional

class ScanStartResponse(BaseModel):
    scan_id: str
    message: Optional[str] = None
