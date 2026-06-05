from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)
SAMPLE = json.loads(Path("backend/data/sample_input.json").read_text(encoding="utf-8"))


def test_health() -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_sample_schema_endpoint() -> None:
    response = client.get("/api/schema/sample")

    assert response.status_code == 200
    assert response.json()["project_info"]["target_name"] == "某水处理厂工控测试环境"


def test_analyze_endpoint_returns_report_and_exports() -> None:
    response = client.post("/api/reports/analyze", json=SAMPLE)

    assert response.status_code == 200
    body = response.json()
    assert body["report_id"]
    assert body["ranked_findings"]
    assert body["exports"]["pdf"].endswith("/download/pdf")


def test_download_after_analysis() -> None:
    response = client.post("/api/reports/analyze", json=SAMPLE)
    report_id = response.json()["report_id"]
    download = client.get(f"/api/reports/{report_id}/download/json")

    assert download.status_code == 200
    assert "application/json" in download.headers["content-type"]
