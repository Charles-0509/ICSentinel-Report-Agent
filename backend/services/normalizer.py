from __future__ import annotations

from copy import deepcopy

from backend.models import ReportDataset


def normalize_dataset(dataset: ReportDataset) -> ReportDataset:
    """Fill stable identifiers and normalize references without changing meaning."""
    data = deepcopy(dataset)

    for index, asset in enumerate(data.assets, start=1):
        if not asset.asset_id:
            asset.asset_id = f"A-{index:03d}"
        asset.protocols = sorted(set(asset.protocols))
        asset.ports = sorted(set(asset.ports))

    asset_ids = {asset.asset_id for asset in data.assets if asset.asset_id}
    for index, finding in enumerate(data.findings, start=1):
        if not finding.finding_id:
            finding.finding_id = f"F-{index:03d}"
        finding.cve = sorted(set(item.upper() for item in finding.cve))
        finding.cwe = sorted(set(item.upper() for item in finding.cwe))
        finding.protocols = sorted(set(finding.protocols))
        finding.ports = sorted(set(finding.ports))
        finding.affected_assets = [asset_id for asset_id in finding.affected_assets if asset_id in asset_ids]

    for index, path in enumerate(data.attack_paths, start=1):
        if not path.path_id:
            path.path_id = f"P-{index:03d}"

    return data
