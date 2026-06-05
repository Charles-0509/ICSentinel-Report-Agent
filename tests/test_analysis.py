from __future__ import annotations

import json
from pathlib import Path

from backend.exporters.manager import export_cli
from backend.models import ReportDataset
from backend.services.analyzer import analyze_dataset
from backend.services.risk import risk_level


SAMPLE = Path("backend/data/sample_input.json")


def load_sample() -> ReportDataset:
    return ReportDataset.model_validate(json.loads(SAMPLE.read_text(encoding="utf-8")))


def test_schema_accepts_sample_input() -> None:
    dataset = load_sample()

    assert dataset.project_info.target_name == "某水处理厂工控测试环境"
    assert len(dataset.assets) == 5
    assert len(dataset.findings) == 4


def test_ics_risk_scoring_ranks_plc_risk_first() -> None:
    result = analyze_dataset(load_sample(), report_id="test")

    assert result.ranked_findings[0].finding_id == "F-003"
    assert result.ranked_findings[0].risk_level == "Critical"
    assert result.risk_statistics["by_level"]["Critical"] >= 1
    assert "生产影响" in result.ranked_findings[0].risk_reason


def test_risk_level_boundaries() -> None:
    assert risk_level(9.0) == "Critical"
    assert risk_level(7.0) == "High"
    assert risk_level(4.0) == "Medium"
    assert risk_level(0.1) == "Low"
    assert risk_level(0) == "Info"


def test_compliance_and_remediation_are_generated() -> None:
    result = analyze_dataset(load_sample(), report_id="test")

    assert result.compliance_matrix
    assert result.remediation_plan
    assert any("MITRE ATT&CK for ICS" in item.standard for item in result.compliance_matrix)
    assert all(item.immediate_action for item in result.remediation_plan)


def test_export_files_are_created(tmp_path: Path) -> None:
    result = analyze_dataset(load_sample(), report_id="test")
    paths = export_cli(result, tmp_path)

    for path in paths.values():
        assert path.exists()
        assert path.stat().st_size > 0
