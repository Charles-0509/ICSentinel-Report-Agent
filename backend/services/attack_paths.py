from __future__ import annotations

from backend.models import AttackGraph, ReportDataset, RiskFinding


def build_attack_graph(dataset: ReportDataset, findings: list[RiskFinding]) -> AttackGraph:
    nodes: list[dict[str, object]] = []
    edges: list[dict[str, object]] = []

    asset_map = {asset.asset_id: asset for asset in dataset.assets}
    for asset in dataset.assets:
        nodes.append(
            {
                "id": asset.asset_id,
                "label": asset.hostname or asset.ip,
                "type": "asset",
                "asset_type": asset.asset_type,
                "zone": asset.zone,
                "risk": asset.business_criticality.value,
            }
        )

    for finding in findings:
        nodes.append(
            {
                "id": finding.finding_id,
                "label": finding.title,
                "type": "finding",
                "risk": finding.risk_level,
                "score": finding.risk_score,
            }
        )
        for asset_id in finding.affected_assets:
            if asset_id in asset_map:
                edges.append(
                    {
                        "source": asset_id,
                        "target": finding.finding_id,
                        "label": "affected_by",
                    }
                )

    for edge in dataset.topology:
        edges.append(
            {
                "source": edge.source_asset_id,
                "target": edge.target_asset_id,
                "label": edge.protocol or edge.relation,
            }
        )

    paths = []
    if dataset.attack_paths:
        for path in dataset.attack_paths:
            paths.append(
                {
                    "path_id": path.path_id,
                    "steps": path.steps,
                    "entry_asset_id": path.entry_asset_id,
                    "target_asset_id": path.target_asset_id,
                    "final_impact": path.final_impact,
                }
            )
            for first, second in zip(path.steps, path.steps[1:]):
                edges.append({"source": first, "target": second, "label": "attack_step"})
    else:
        high_risks = [item for item in findings if item.risk_level in {"Critical", "High"}][:3]
        if high_risks:
            paths.append(
                {
                    "path_id": "P-AUTO-001",
                    "steps": [item.finding_id for item in high_risks],
                    "entry_asset_id": high_risks[0].affected_assets[0] if high_risks[0].affected_assets else None,
                    "target_asset_id": high_risks[-1].affected_assets[0] if high_risks[-1].affected_assets else None,
                    "final_impact": "由高风险发现串联形成的潜在控制网影响路径。",
                }
            )

    return AttackGraph(nodes=nodes, edges=edges, paths=paths)
