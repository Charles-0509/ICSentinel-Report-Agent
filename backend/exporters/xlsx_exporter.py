from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from backend.models import AnalysisResult


HEADER_FILL = PatternFill("solid", fgColor="17324D")
HEADER_FONT = Font(color="FFFFFF", bold=True)


def export_xlsx(result: AnalysisResult, path: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "整改计划"
    _write_sheet(
        ws,
        ["发现编号", "标题", "优先级", "责任角色", "整改窗口", "立即缓解", "短期整改", "长期建设"],
        [
            [
                item.finding_id,
                item.title,
                item.priority,
                item.owner_role,
                item.window,
                item.immediate_action,
                item.short_term_action,
                item.long_term_action,
            ]
            for item in result.remediation_plan
        ],
    )

    findings_ws = wb.create_sheet("风险发现")
    _write_sheet(
        findings_ws,
        ["编号", "标题", "风险分", "等级", "影响资产", "CVE", "CWE", "风险原因", "建议"],
        [
            [
                item.finding_id,
                item.title,
                item.risk_score,
                item.risk_level,
                "、".join(item.affected_asset_names),
                "、".join(item.cve),
                "、".join(item.cwe),
                item.risk_reason,
                item.recommendation,
            ]
            for item in result.ranked_findings
        ],
    )

    compliance_ws = wb.create_sheet("合规矩阵")
    _write_sheet(
        compliance_ws,
        ["发现编号", "发现标题", "标准", "条款/主题", "控制要求", "状态"],
        [
            [item.finding_id, item.finding_title, item.standard, item.clause, item.control, item.status]
            for item in result.compliance_matrix
        ],
    )

    assets_ws = wb.create_sheet("资产统计")
    _write_sheet(
        assets_ws,
        ["统计项", "值"],
        [
            ["资产总数", result.asset_statistics["total_assets"]],
            ["资产类型分布", str(result.asset_statistics["by_type"])],
            ["区域分布", str(result.asset_statistics["by_zone"])],
            ["Purdue 层级分布", str(result.asset_statistics["by_purdue_level"])],
            ["协议分布", str(result.asset_statistics["by_protocol"])],
        ],
    )

    wb.save(path)


def _write_sheet(ws, headers: list[str], rows: list[list[object]]) -> None:
    ws.append(headers)
    for row in rows:
        ws.append(row)
    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center")
    for column in ws.columns:
        max_length = max(len(str(cell.value or "")) for cell in column)
        ws.column_dimensions[column[0].column_letter].width = min(max(max_length + 3, 12), 48)
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
