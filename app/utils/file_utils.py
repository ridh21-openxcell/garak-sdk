# garak_service/app/utils/file_utils.py
from pathlib import Path

def make_report_path(scan_id: str, base_dir: Path):
    """
    Produce a safe report path for a scan id. Use .jsonl suffix.
    """
    base_dir.mkdir(parents=True, exist_ok=True)
    filename = f"garak_report_{scan_id}.jsonl"
    return base_dir / filename
