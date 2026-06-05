from __future__ import annotations

from statistics import mean

from backend.models import Level, ReportDataset, RiskFinding


LEVEL_BASE = {
    Level.critical: 9.5,
    Level.high: 8.0,
    Level.medium: 5.5,
    Level.low: 3.0,
    Level.info: 1.0,
    Level.unknown: 4.0,
}

LEVEL_FACTOR = {
    "Critical": 1.35,
    "High": 1.2,
    "Medium": 1.0,
    "Low": 0.85,
    "Info": 0.75,
    "Unknown": 1.0,
}

EXPOSURE_FACTOR = {
    "Internet": 1.3,
    "Enterprise": 1.2,
    "DMZ": 1.15,
    "Internal": 1.0,
    "Isolated": 0.85,
    "Unknown": 1.0,
}

PATCH_FACTOR = {
    "Critical": 1.2,
    "High": 1.15,
    "Medium": 1.0,
    "Low": 0.9,
    "Info": 0.85,
    "Unknown": 1.0,
}


def risk_level(score: float) -> str:
    if score >= 9.0:
        return "Critical"
    if score >= 7.0:
        return "High"
    if score >= 4.0:
        return "Medium"
    if score > 0:
        return "Low"
    return "Info"


def score_findings(dataset: ReportDataset) -> list[RiskFinding]:
    asset_map = {asset.asset_id: asset for asset in dataset.assets}
    scored: list[tuple[float, RiskFinding]] = []

    for finding in dataset.findings:
        related_assets = [asset_map[asset_id] for asset_id in finding.affected_assets if asset_id in asset_map]
        asset_factor = mean(
            [LEVEL_FACTOR.get(asset.business_criticality.value, 1.0) for asset in related_assets] or [1.0]
        )
        exposure_factor = max(
            [EXPOSURE_FACTOR.get(asset.exposure.value, 1.0) for asset in related_assets] or [1.0]
        )
        base = finding.cvss_score if finding.cvss_score is not None else LEVEL_BASE.get(finding.severity, 4.0)
        exploit_factor = LEVEL_FACTOR.get(finding.exploitability.value, 1.0)
        safety_factor = LEVEL_FACTOR.get(finding.safety_impact.value, 1.0)
        production_factor = LEVEL_FACTOR.get(finding.production_impact.value, 1.0)
        patch_factor = PATCH_FACTOR.get(finding.patch_difficulty.value, 1.0)
        raw_score = base
        raw_score += (asset_factor - 1.0) * 1.4
        raw_score += (exposure_factor - 1.0) * 1.2
        raw_score += (exploit_factor - 1.0) * 1.0
        raw_score += (safety_factor - 1.0) * 1.4
        raw_score += (production_factor - 1.0) * 1.8
        raw_score += (patch_factor - 1.0) * 0.8
        raw_score += 0.8 if finding.known_exploited else 0
        if any((asset.asset_type or "").upper() in {"PLC", "DCS", "RTU", "IED"} for asset in related_assets):
            raw_score += 0.5
        score = round(min(raw_score, 10.0), 1)

        asset_names = [
            f"{asset.hostname or asset.ip}({asset.asset_type})"
            for asset in related_assets
        ]
        reasons = [
            f"基础分 {base:.1f}",
            f"资产关键性系数 {asset_factor:.2f}",
            f"暴露面系数 {exposure_factor:.2f}",
            f"利用可行性 {finding.exploitability.value}",
            f"生产影响 {finding.production_impact.value}",
            f"安全影响 {finding.safety_impact.value}",
        ]
        if finding.known_exploited:
            reasons.append("存在已知在野利用")

        scored.append(
            (
                raw_score,
                RiskFinding(
                    finding_id=finding.finding_id or "",
                    title=finding.title,
                    description=finding.description,
                    affected_assets=finding.affected_assets,
                    affected_asset_names=asset_names,
                    severity=finding.severity.value,
                    cvss_score=finding.cvss_score,
                    risk_score=score,
                    risk_level=risk_level(score),
                    risk_reason="；".join(reasons),
                    cve=finding.cve,
                    cwe=finding.cwe,
                    ports=finding.ports,
                    protocols=finding.protocols,
                    exploitability=finding.exploitability.value,
                    known_exploited=finding.known_exploited,
                    safety_impact=finding.safety_impact.value,
                    production_impact=finding.production_impact.value,
                    patch_difficulty=finding.patch_difficulty.value,
                    evidence=finding.evidence,
                    recommendation=finding.recommendation or "请结合停机窗口进行验证修复，并保留回退方案。",
                ),
            )
        )

    return [item for _, item in sorted(scored, key=lambda pair: pair[0], reverse=True)]


def build_risk_statistics(findings: list[RiskFinding]) -> dict[str, object]:
    levels = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0, "Info": 0}
    for finding in findings:
        levels[finding.risk_level] = levels.get(finding.risk_level, 0) + 1

    return {
        "total_findings": len(findings),
        "by_level": levels,
        "average_score": round(mean([item.risk_score for item in findings] or [0]), 1),
        "top_risks": [
            {
                "finding_id": item.finding_id,
                "title": item.title,
                "risk_score": item.risk_score,
                "risk_level": item.risk_level,
            }
            for item in findings[:5]
        ],
    }
