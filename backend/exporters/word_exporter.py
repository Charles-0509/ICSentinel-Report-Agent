from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

from backend.models import AnalysisResult


def export_docx(result: AnalysisResult, path: Path) -> None:
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Microsoft YaHei"
    normal.font.size = Pt(10.5)

    title = doc.add_heading(result.summary["title"], level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_heading("一、管理层摘要", level=1)
    doc.add_paragraph(result.summary["executive_summary"])
    doc.add_paragraph(result.summary["business_impact"])
    doc.add_paragraph(result.summary["recommended_strategy"])

    doc.add_heading("二、风险统计", level=1)
    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    table.rows[0].cells[0].text = "风险等级"
    table.rows[0].cells[1].text = "数量"
    for level, count in result.risk_statistics["by_level"].items():
        row = table.add_row().cells
        row[0].text = level
        row[1].text = str(count)

    doc.add_heading("三、技术发现", level=1)
    for finding in result.ranked_findings:
        doc.add_heading(f"{finding.finding_id} {finding.title}", level=2)
        doc.add_paragraph(f"风险等级：{finding.risk_level}，ICS-Risk Score：{finding.risk_score}")
        doc.add_paragraph(f"影响资产：{'、'.join(finding.affected_asset_names) or '未关联资产'}")
        doc.add_paragraph(f"风险原因：{finding.risk_reason}")
        doc.add_paragraph(f"描述：{finding.description}")
        doc.add_paragraph(f"整改建议：{finding.recommendation}")
        if finding.evidence:
            doc.add_paragraph("证据：")
            for evidence in finding.evidence:
                doc.add_paragraph(f"- [{evidence.type}] {evidence.summary}", style=None)

    doc.add_heading("四、关键攻击路径", level=1)
    for path_item in result.attack_graph.paths:
        doc.add_paragraph(
            f"{path_item.get('path_id')}: {' -> '.join(path_item.get('steps') or [])}；"
            f"最终影响：{path_item.get('final_impact')}"
        )

    doc.add_heading("五、合规映射", level=1)
    compliance = doc.add_table(rows=1, cols=4)
    compliance.style = "Table Grid"
    headers = ["发现编号", "标准", "条款/主题", "控制要求"]
    for index, header in enumerate(headers):
        compliance.rows[0].cells[index].text = header
    for item in result.compliance_matrix:
        row = compliance.add_row().cells
        row[0].text = item.finding_id
        row[1].text = item.standard
        row[2].text = item.clause
        row[3].text = item.control

    doc.add_heading("六、整改计划", level=1)
    remediation = doc.add_table(rows=1, cols=6)
    remediation.style = "Table Grid"
    headers = ["发现编号", "优先级", "责任角色", "整改窗口", "立即缓解", "长期建设"]
    for index, header in enumerate(headers):
        remediation.rows[0].cells[index].text = header
    for item in result.remediation_plan:
        row = remediation.add_row().cells
        row[0].text = item.finding_id
        row[1].text = item.priority
        row[2].text = item.owner_role
        row[3].text = item.window
        row[4].text = item.immediate_action
        row[5].text = item.long_term_action

    doc.add_heading("七、报告质量检查", level=1)
    if result.quality_checks:
        for check in result.quality_checks:
            doc.add_paragraph(f"[{check.severity}] {check.target_id}: {check.message}")
    else:
        doc.add_paragraph("未发现明显报告质量问题。")

    doc.save(path)
