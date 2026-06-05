from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from backend.models import ReportDataset


def build_asset_statistics(dataset: ReportDataset) -> dict[str, Any]:
    type_counter = Counter(asset.asset_type for asset in dataset.assets)
    zone_counter = Counter(asset.zone for asset in dataset.assets)
    level_counter = Counter(asset.purdue_level for asset in dataset.assets)
    protocol_counter: Counter[str] = Counter()

    for asset in dataset.assets:
        protocol_counter.update(asset.protocols)

    critical_assets = [
        {
            "asset_id": asset.asset_id,
            "ip": asset.ip,
            "hostname": asset.hostname,
            "asset_type": asset.asset_type,
            "zone": asset.zone,
            "purdue_level": asset.purdue_level,
            "business_criticality": asset.business_criticality.value,
            "exposure": asset.exposure.value,
        }
        for asset in dataset.assets
        if asset.business_criticality.value in {"Critical", "High"}
    ]

    zone_assets: dict[str, list[str]] = defaultdict(list)
    for asset in dataset.assets:
        zone_assets[asset.zone].append(asset.asset_id or asset.ip)

    return {
        "total_assets": len(dataset.assets),
        "by_type": dict(type_counter),
        "by_zone": dict(zone_counter),
        "by_purdue_level": dict(level_counter),
        "by_protocol": dict(protocol_counter),
        "critical_assets": critical_assets,
        "zone_assets": dict(zone_assets),
    }
