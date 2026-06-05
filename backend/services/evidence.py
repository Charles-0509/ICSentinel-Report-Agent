from __future__ import annotations

from collections import Counter

from backend.models import QualityCheck, ReportDataset, RiskFinding


def enrich_quality_flags(dataset: ReportDataset, findings: list[RiskFinding]) -> list[QualityCheck]:
    checks: list[QualityCheck] = []
    title_counter = Counter((item.title, tuple(item.affected_assets)) for item in findings)

    for finding in findings:
        if not finding.evidence:
            finding.quality_flags.append("缺少证据")
            checks.append(
                QualityCheck(
                    target_id=finding.finding_id,
                    target_type="finding",
                    severity="warning",
                    message=f"{finding.title} 缺少证据，建议补充截图、日志或命令输出摘要。",
                )
            )
        if not finding.recommendation:
            finding.quality_flags.append("缺少整改建议")
            checks.append(
                QualityCheck(
                    target_id=finding.finding_id,
                    target_type="finding",
                    severity="warning",
                    message=f"{finding.title} 缺少整改建议。",
                )
            )
        if title_counter[(finding.title, tuple(finding.affected_assets))] > 1:
            finding.quality_flags.append("疑似重复发现")
            checks.append(
                QualityCheck(
                    target_id=finding.finding_id,
                    target_type="finding",
                    severity="info",
                    message=f"{finding.title} 与其他发现项标题和影响资产相同，建议合并。",
                )
            )

    if not dataset.assets:
        checks.append(
            QualityCheck(
                target_id="assets",
                target_type="report",
                severity="error",
                message="输入数据未包含资产清单，报告无法呈现资产影响面。",
            )
        )

    if not dataset.attack_paths:
        checks.append(
            QualityCheck(
                target_id="attack_paths",
                target_type="report",
                severity="info",
                message="上游未提供攻击路径，系统已根据高风险发现生成简化路径。",
            )
        )

    return checks
