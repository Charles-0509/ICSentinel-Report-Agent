from __future__ import annotations

from pathlib import Path

from backend.exporters.manager import EXPORT_FILENAMES, export_all
from backend.models import AnalysisResult


OUTPUT_ROOT = Path("outputs")
_REPORTS: dict[str, AnalysisResult] = {}


def save_result(result: AnalysisResult) -> AnalysisResult:
    export_all(result, OUTPUT_ROOT)
    _REPORTS[result.report_id] = result
    return result


def get_result(report_id: str) -> AnalysisResult | None:
    return _REPORTS.get(report_id)


def get_export_path(report_id: str, file_format: str) -> Path | None:
    filename = EXPORT_FILENAMES.get(file_format)
    if not filename:
        return None
    path = OUTPUT_ROOT / report_id / filename
    if not path.exists():
        return None
    return path
