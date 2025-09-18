# garak_service/tests/test_sdk.py
import pytest
import json
from pathlib import Path
from app.services.garak_sdk import GarakSDK

def test_build_command_and_parse(tmp_path, monkeypatch):
    # Create a fake jsonl report
    report_file = tmp_path / "test_report.jsonl"
    report_file.write_text(json.dumps({"foo": "bar"}) + "\n")

    # Monkeypatch subprocess.run to not actually call garak
    class DummyRes:
        returncode = 0
        stdout = "ok"
        stderr = ""

    def fake_run(cmd, capture_output, text):
        return DummyRes()

    monkeypatch.setattr("subprocess.run", fake_run)

    sdk = GarakSDK(model_type="test", model_name="test.Blank", report_dir=str(tmp_path))
    # ensure run_scan returns parsed json when file exists
    # write the file at expected path
    report_path = tmp_path / "garak_report.jsonl"
    report_path.write_text(json.dumps({"a": 1}) + "\n")
    records = sdk.run_scan(report=str(report_path))
    assert isinstance(records, list)
    assert records[0].get("a") == 1
