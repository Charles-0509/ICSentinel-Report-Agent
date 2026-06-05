from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import ValidationError

from backend.models import AnalysisResult, ReportDataset
from backend.services.analyzer import analyze_dataset
from backend.storage import get_export_path, get_result, save_result

app = FastAPI(title="ICS Penetration Test Reporting Agent", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ics-report-agent"}


@app.get("/api/schema/sample")
def sample_schema() -> dict:
    sample_path = Path(__file__).parent / "data" / "sample_input.json"
    return json.loads(sample_path.read_text(encoding="utf-8"))


@app.post("/api/reports/analyze", response_model=AnalysisResult)
def analyze_report(dataset: ReportDataset) -> AnalysisResult:
    result = analyze_dataset(dataset)
    return save_result(result)


@app.post("/api/reports/upload", response_model=AnalysisResult)
async def upload_report(file: UploadFile = File(...)) -> AnalysisResult:
    if not file.filename or not file.filename.lower().endswith(".json"):
        raise HTTPException(status_code=400, detail="请上传 JSON 文件")

    try:
        raw = await file.read()
        payload = json.loads(raw.decode("utf-8"))
        dataset = ReportDataset.model_validate(payload)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail=f"JSON 格式错误: {exc}") from exc
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors()) from exc

    result = analyze_dataset(dataset)
    return save_result(result)


@app.get("/api/reports/{report_id}", response_model=AnalysisResult)
def read_report(report_id: str) -> AnalysisResult:
    result = get_result(report_id)
    if result is None:
        raise HTTPException(status_code=404, detail="报告不存在或服务已重启，请重新分析输入数据")
    return result


@app.get("/api/reports/{report_id}/download/{file_format}")
def download_report(report_id: str, file_format: str) -> FileResponse:
    path = get_export_path(report_id, file_format)
    if path is None:
        raise HTTPException(status_code=404, detail="导出文件不存在")
    media_types = {
        "pdf": "application/pdf",
        "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "json": "application/json",
    }
    return FileResponse(path, media_type=media_types.get(file_format, "application/octet-stream"), filename=path.name)
