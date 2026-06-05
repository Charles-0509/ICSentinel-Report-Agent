from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from backend.models import AnalysisResult


def _register_fonts() -> str:
    font_name = "STSong-Light"
    try:
        pdfmetrics.registerFont(UnicodeCIDFont(font_name))
    except Exception:
        pass
    return font_name


def _para(text: object, style: ParagraphStyle) -> Paragraph:
    value = "" if text is None else str(text)
    return Paragraph(value.replace("\n", "<br/>"), style)


def export_pdf(result: AnalysisResult, path: Path) -> None:
    font = _register_fonts()
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("CNTitle", parent=styles["Title"], fontName=font, fontSize=20, leading=26)
    heading_style = ParagraphStyle("CNHeading", parent=styles["Heading2"], fontName=font, fontSize=14, leading=20)
    body_style = ParagraphStyle("CNBody", parent=styles["BodyText"], fontName=font, fontSize=9, leading=14)

    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm)
    story = [
        _para(result.summary["title"], title_style),
        Spacer(1, 8),
        _para(result.summary["executive_summary"], body_style),
        Spacer(1, 12),
        _para("风险概览", heading_style),
    ]

    risk_rows = [["风险等级", "数量"]] + [
        [level, count] for level, count in result.risk_statistics["by_level"].items()
    ]
    story.append(Table(risk_rows, colWidths=[70 * mm, 40 * mm], style=_table_style(font)))
    story.extend([Spacer(1, 12), _para("高优先级发现", heading_style)])

    finding_rows = [["编号", "标题", "分数", "等级", "影响资产"]]
    for item in result.ranked_findings[:8]:
        finding_rows.append(
            [
                item.finding_id,
                _para(item.title, body_style),
                item.risk_score,
                item.risk_level,
                _para("、".join(item.affected_asset_names), body_style),
            ]
        )
    story.append(Table(finding_rows, colWidths=[22 * mm, 55 * mm, 20 * mm, 24 * mm, 54 * mm], style=_table_style(font)))
    story.extend([Spacer(1, 12), _para("整改计划", heading_style)])

    remediation_rows = [["发现", "优先级", "责任角色", "整改窗口", "立即措施"]]
    for item in result.remediation_plan[:8]:
        remediation_rows.append(
            [
                item.finding_id,
                item.priority,
                item.owner_role,
                _para(item.window, body_style),
                _para(item.immediate_action, body_style),
            ]
        )
    story.append(Table(remediation_rows, colWidths=[18 * mm, 20 * mm, 28 * mm, 48 * mm, 61 * mm], style=_table_style(font)))
    doc.build(story)


def _table_style(font: str) -> TableStyle:
    return TableStyle(
        [
            ("FONTNAME", (0, 0), (-1, -1), font),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17324d")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#b9c4d0")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f7fa")]),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]
    )
