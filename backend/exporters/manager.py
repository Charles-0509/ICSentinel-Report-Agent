from __future__ import annotations

import json
from pathlib import Path

from backend.exporters.pdf_exporter import export_pdf
from backend.exporters.word_exporter import export_docx
from backend.exporters.xlsx_exporter import export_xlsx
from backend.models import AnalysisResult


EXPORT_FILENAMES = {
    "pdf": "report.pdf",
    "docx": "report.docx",
    "xlsx": "remediation.xlsx",
    "json": "normalized_report.json",
}


def export_all(result: AnalysisResult, output_root: Path) -> dict[str, Path]:
    report_dir = output_root / result.report_id
    report_dir.mkdir(parents=True, exist_ok=True)

    paths = {
        "pdf": report_dir / EXPORT_FILENAMES["pdf"],
        "docx": report_dir / EXPORT_FILENAMES["docx"],
        "xlsx": report_dir / EXPORT_FILENAMES["xlsx"],
        "json": report_dir / EXPORT_FILENAMES["json"],
    }
    export_pdf(result, paths["pdf"])
    export_docx(result, paths["docx"])
    export_xlsx(result, paths["xlsx"])
    paths["json"].write_text(
        json.dumps(result.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return paths


def export_cli(result: AnalysisResult, output_dir: Path) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "pdf": output_dir / EXPORT_FILENAMES["pdf"],
        "docx": output_dir / EXPORT_FILENAMES["docx"],
        "xlsx": output_dir / EXPORT_FILENAMES["xlsx"],
        "json": output_dir / EXPORT_FILENAMES["json"],
    }
    export_pdf(result, paths["pdf"])
    export_docx(result, paths["docx"])
    export_xlsx(result, paths["xlsx"])
    paths["json"].write_text(
        json.dumps(result.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return paths
