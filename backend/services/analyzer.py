from __future__ import annotations

from uuid import uuid4

from backend.models import AnalysisResult, ReportDataset
from backend.services.assets import build_asset_statistics
from backend.services.attack_paths import build_attack_graph
from backend.services.compliance import build_remediation_plan, map_compliance
from backend.services.evidence import enrich_quality_flags
from backend.services.llm import get_llm_provider
from backend.services.normalizer import normalize_dataset
from backend.services.risk import build_risk_statistics, score_findings


def analyze_dataset(dataset: ReportDataset, report_id: str | None = None) -> AnalysisResult:
    normalized = normalize_dataset(dataset)
    report_id = report_id or str(uuid4())

    ranked_findings = score_findings(normalized)
    quality_checks = enrich_quality_flags(normalized, ranked_findings)
    compliance_matrix = map_compliance(ranked_findings)
    remediation_plan = build_remediation_plan(ranked_findings)
    attack_graph = build_attack_graph(normalized, ranked_findings)
    risk_statistics = build_risk_statistics(ranked_findings)
    asset_statistics = build_asset_statistics(normalized)

    critical_count = risk_statistics["by_level"].get("Critical", 0)
    high_count = risk_statistics["by_level"].get("High", 0)
    summary = {
        "title": f"{normalized.project_info.target_name} 工控渗透测试报告",
        "executive_summary": (
            f"本次测试共识别 {asset_statistics['total_assets']} 个资产、"
            f"{risk_statistics['total_findings']} 条安全发现，其中严重 {critical_count} 条、"
            f"高危 {high_count} 条。建议优先处理可影响控制网、生产连续性和远程访问面的风险。"
        ),
        "key_risks": risk_statistics["top_risks"],
        "business_impact": "风险可能影响工业控制系统的可用性、完整性、远程维护安全和生产连续性。",
        "recommended_strategy": "按照立即缓解、短期整改、长期建设三个阶段推进，所有变更需经过测试环境验证和回退预案确认。",
    }
    llm = get_llm_provider(normalized.report_options.include_llm_enhancement)
    summary = llm.enhance_summary(summary)

    exports = {
        "pdf": f"/api/reports/{report_id}/download/pdf",
        "docx": f"/api/reports/{report_id}/download/docx",
        "xlsx": f"/api/reports/{report_id}/download/xlsx",
        "json": f"/api/reports/{report_id}/download/json",
    }

    return AnalysisResult(
        report_id=report_id,
        project_info=normalized.project_info,
        normalized_dataset=normalized,
        summary=summary,
        risk_statistics=risk_statistics,
        asset_statistics=asset_statistics,
        ranked_findings=ranked_findings,
        attack_graph=attack_graph,
        compliance_matrix=compliance_matrix,
        remediation_plan=remediation_plan,
        quality_checks=quality_checks,
        exports=exports,
    )
