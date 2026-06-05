from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "课程论文.docx"


def set_east_asian_font(run, font_name: str) -> None:
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)


def set_paragraph_spacing(paragraph, before=0, after=6, line=1.15) -> None:
    fmt = paragraph.paragraph_format
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing = line


def set_cell_text(cell, text: str, bold: bool = False) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if len(text) < 12 else WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    set_east_asian_font(run, "宋体")
    run.font.size = Pt(10)
    run.bold = bold


def shade_cell(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def style_table(table) -> None:
    table.style = "Table Grid"
    header_tr_pr = table.rows[0]._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    header_tr_pr.append(tbl_header)
    for row_index, row in enumerate(table.rows):
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                set_paragraph_spacing(paragraph, after=2, line=1.1)
            if row_index == 0:
                shade_cell(cell, "E8EEF5")
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.bold = True


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    paragraph = doc.add_heading(level=level)
    run = paragraph.add_run(text)
    set_east_asian_font(run, "黑体")
    run.font.color.rgb = RGBColor(31, 77, 120) if level > 1 else RGBColor(46, 116, 181)
    run.font.size = Pt(16 if level == 1 else 13)
    run.bold = True
    set_paragraph_spacing(paragraph, before=14 if level == 1 else 10, after=6, line=1.15)


def add_body(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.first_line_indent = Pt(21)
    set_paragraph_spacing(paragraph, after=6, line=1.25)
    run = paragraph.add_run(text)
    set_east_asian_font(run, "宋体")
    run.font.size = Pt(10.5)


def add_bullet(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph(style="List Bullet")
    set_paragraph_spacing(paragraph, after=4, line=1.15)
    run = paragraph.add_run(text)
    set_east_asian_font(run, "宋体")
    run.font.size = Pt(10.5)


def add_code(doc: Document, code: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Inches(0.25)
    set_paragraph_spacing(paragraph, before=2, after=8, line=1.0)
    run = paragraph.add_run(code)
    run.font.name = "Consolas"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(31, 41, 55)


def add_reference(doc: Document, index: int, text: str) -> None:
    paragraph = doc.add_paragraph()
    set_paragraph_spacing(paragraph, after=3, line=1.1)
    run = paragraph.add_run(f"[{index}] {text}")
    set_east_asian_font(run, "宋体")
    run.font.size = Pt(10)


def build() -> None:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.49)
    section.footer_distance = Inches(0.49)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(10.5)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(120)
    title.paragraph_format.space_after = Pt(24)
    run = title.add_run("面向工业控制网络渗透测试的智能报告 Agent 设计与实现")
    set_east_asian_font(run, "黑体")
    run.font.size = Pt(22)
    run.bold = True

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("《渗透与测试技术》课程设计论文")
    set_east_asian_font(run, "宋体")
    run.font.size = Pt(14)
    run.bold = True

    meta = doc.add_table(rows=4, cols=2)
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rows = [("课程名称", "渗透与测试技术"), ("设计题目", "报告 Agent 设计与开发"), ("系统形态", "FastAPI + React + 多格式报告导出"), ("完成日期", "2026 年 5 月")]
    for row, (label, value) in zip(meta.rows, rows):
        set_cell_text(row.cells[0], label, True)
        set_cell_text(row.cells[1], value)
    style_table(meta)

    doc.add_page_break()

    add_heading(doc, "1. 摘要（中文摘要）", 1)
    add_body(
        doc,
        "本文围绕《渗透与测试技术》课程设计要求，设计并实现了一个面向工业控制网络渗透测试场景的智能报告 Agent。该 Agent 不参与扫描、利用等攻击性操作，而是接收前序 Agent 输出的资产、漏洞、证据、攻击路径等结构化数据，完成数据标准化、工控风险评分、攻击路径分析、合规映射、整改建议生成以及多格式报告导出。系统采用 FastAPI 作为后端框架，React、Vite 与 TypeScript 构建前端可视化看板，使用 Pydantic 进行输入校验，使用 reportlab、python-docx 和 openpyxl 生成 PDF、Word 和 Excel 文件。测试结果表明，该 Agent 能够稳定完成从 JSON 输入到可视化展示和报告导出的完整流程，适合作为工控渗透测试流程中的报告生成与风险解释组件。",
    )

    add_heading(doc, "2. 引言（研究背景、意义、相关技术发展）", 1)
    add_body(
        doc,
        "工业控制系统广泛应用于电力、水处理、石化、制造等关键行业。与传统 IT 网络相比，工控网络更加重视可用性、连续性和安全生产，渗透测试报告不能只停留在“漏洞名称加风险等级”的简单描述，而应说明漏洞对生产过程、控制指令、现场设备和运维流程的影响。NIST SP 800-82 Rev.3 将 OT 安全与传统信息安全区别开来，强调工业环境中的可靠性、安全性和业务连续性。MITRE ATT&CK for ICS 也为工控攻击行为提供了较系统的战术技术分类。",
    )
    add_body(
        doc,
        "本课程设计中的五类 Agent 分别负责侦察、扫描、利用、分析和报告。本小组选择报告 Agent，因此重点不在于发现漏洞，而在于把前序 Agent 的输出转化为可理解、可追溯、可整改的报告结果。实际渗透测试中，报告质量直接影响管理层决策和运维整改效率。若报告缺少证据链、资产背景和整改优先级，即使技术发现准确，也难以指导后续安全建设。因此，本系统将报告 Agent 定位为工控渗透测试结果的结构化解释与交付组件。",
    )

    add_heading(doc, "3. 系统需求分析（功能需求 + 非功能需求）", 1)
    add_body(
        doc,
        "功能需求主要包括：第一，接收上游 Agent 传入的 JSON 数据，字段包括项目信息、资产清单、网络拓扑、漏洞发现、攻击路径和报告选项；第二，对输入数据进行校验和标准化，自动补齐缺失的资产编号、漏洞编号等信息；第三，结合 CVSS、资产关键性、生产影响、安全影响、暴露程度、利用难度和补丁难度计算工控风险评分；第四，生成风险统计、资产统计、攻击路径图、合规矩阵和整改计划；第五，支持 Web 页面展示和 PDF、Word、Excel、JSON 多格式导出；第六，提供 CLI 调用方式，便于与其他 Agent 集成。",
    )
    add_body(
        doc,
        "非功能需求包括：系统应具备较好的稳定性，不依赖外部大模型即可运行；输入字段错误时应返回清晰提示；报告内容应以中文为主，并保留 CVE、CWE、CVSS、MITRE ATT&CK for ICS 等专业缩写；前端页面应适合课程答辩演示，能直观展示风险态势；后端模块应保持清晰边界，便于后续扩展新的标准映射或评分规则。",
    )

    add_heading(doc, "4. 系统总体设计（架构设计、模块划分、技术选型）", 1)
    add_body(
        doc,
        "系统采用前后端分离架构。后端提供 REST API 和 CLI，前端通过 HTTP 调用后端接口，并展示分析结果。整体流程为：上传或读取上游 JSON 数据；Pydantic 模型校验输入字段；标准化资产、漏洞和攻击路径编号；执行资产画像、风险评分、证据检查、攻击路径分析、合规映射和整改建议生成；生成统一的 AnalysisResult；最后导出 PDF、Word、Excel 和 JSON，并在 Dashboard 中展示。",
    )
    add_body(
        doc,
        "系统划分为七个模块：输入接入与标准化模块、资产与拓扑画像模块、漏洞与证据管理模块、工控风险评分模块、攻击路径与影响分析模块、合规映射与整改建议模块、多角色报告与导出模块。后端核心代码位于 backend/services，其中 normalizer.py 负责标准化，risk.py 负责评分，compliance.py 负责合规与整改，attack_paths.py 负责攻击图谱构造，analyzer.py 负责统一编排。前端位于 frontend/src，包含风险总览、漏洞详情、攻击路径、合规矩阵、整改计划和报告下载等视图。",
    )
    add_body(
        doc,
        "技术选型方面，FastAPI 支持类型注解、接口文档生成和高效 Web 服务，适合快速构建 Agent API。Pydantic 用于结构化数据校验。React 适合构建组件化前端，Recharts 用于风险图表展示，lucide-react 用于界面图标。报告导出分别采用 reportlab、python-docx 和 openpyxl，对应 PDF、Word 和 Excel 文件。",
    )

    add_heading(doc, "5. 关键技术与实现", 1)
    add_heading(doc, "5.1 Agent 核心逻辑设计", 2)
    add_body(
        doc,
        "本系统的核心思想是把上游 Agent 的输出转化为统一的数据对象，再由规则引擎生成报告结果。输入模型 ReportDataset 包含 project_info、assets、topology、findings、attack_paths 和 report_options。输出模型 AnalysisResult 包含 summary、risk_statistics、asset_statistics、ranked_findings、attack_graph、compliance_matrix、remediation_plan 和 exports。",
    )
    add_body(
        doc,
        "在实现上，analyze_dataset() 是整个 Agent 的调度入口。它依次调用标准化、风险评分、质量检查、合规映射、整改计划、攻击图谱和统计汇总模块，最后形成完整报告对象。这种设计使每个模块职责明确，也便于单独测试和后续维护。",
    )
    add_code(
        doc,
        "normalized = normalize_dataset(dataset)\nranked_findings = score_findings(normalized)\nquality_checks = enrich_quality_flags(normalized, ranked_findings)\ncompliance_matrix = map_compliance(ranked_findings)\nremediation_plan = build_remediation_plan(ranked_findings)\nattack_graph = build_attack_graph(normalized, ranked_findings)",
    )
    add_heading(doc, "5.2 使用的框架/模型", 2)
    add_body(
        doc,
        "本系统没有将大语言模型作为必需依赖，而是采用“规则模板 + 可选 LLM 增强”的方式。默认情况下使用 TemplateProvider 生成摘要和整改建议，若环境变量中配置 OPENAI_API_KEY，可切换到 OpenAIProvider 进行摘要润色。这样既保证课堂演示时系统稳定运行，也保留了智能化扩展空间。",
    )
    add_heading(doc, "5.3 关键算法或流程", 2)
    add_body(
        doc,
        "工控风险评分是系统的关键部分。普通 CVSS 分数难以完全表达工控场景中的生产影响，因此本系统设计了 ICS-Risk Score。其基本思路是：风险分等于基础分加上资产关键性、暴露面、利用可行性、安全影响、生产影响、补丁难度和在野利用等修正项。基础分优先采用上游传入的 cvss_score，若不存在则根据严重等级估算。PLC、DCS、RTU 等直接控制设备会获得额外权重，因为这些资产一旦被影响，后果通常比普通服务器更严重。最终分数限制在 0 到 10，并转换为 Critical、High、Medium、Low、Info 五类风险等级。",
    )
    add_body(
        doc,
        "流程图说明：输入 JSON -> Schema 校验 -> 数据标准化 -> 资产画像 -> 风险评分 -> 证据质量检查 -> 攻击路径分析 -> 合规映射 -> 整改建议 -> 报告导出与看板展示。",
    )

    add_heading(doc, "6. 系统实现（可结合代码说明实现细节）", 1)
    add_body(
        doc,
        "后端 API 在 backend/main.py 中实现，主要包括 POST /api/reports/analyze、POST /api/reports/upload、GET /api/reports/{report_id}、GET /api/reports/{report_id}/download/{format}、GET /api/schema/sample 和 GET /api/health。其中 /api/reports/analyze 接收 JSON 请求体，调用分析服务后保存结果并生成导出文件。",
    )
    add_body(
        doc,
        "数据模型在 backend/models.py 中定义。例如 Asset 模型描述资产 IP、主机名、资产类型、厂商、Purdue 层级、协议、端口、业务关键性和暴露程度；Finding 模型描述漏洞标题、影响资产、CVSS、CVE、CWE、证据和整改建议。这种强类型设计可以减少上游数据格式不一致带来的错误。",
    )
    add_body(
        doc,
        "报告导出由 backend/exporters 实现。PDF 报告突出管理层摘要和高优先级风险，Word 报告更适合提交课程设计文档或正式交付，Excel 文件主要保存整改计划、风险发现和合规矩阵，方便后续跟踪。CLI 命令为：python -m backend analyze backend/data/sample_input.json --out outputs/demo。",
    )
    add_body(
        doc,
        "前端通过 frontend/src/lib/api.ts 调用后端接口。页面打开后可以上传 JSON，也可以点击“加载示例”。看板中展示资产总数、发现总数、严重/高危数量、平均风险分，并提供风险分布图、资产类型图、漏洞详情表、攻击路径图、合规矩阵、整改计划和下载入口。",
    )

    add_heading(doc, "7. 系统测试（测试方法、测试结果分析）", 1)
    add_body(
        doc,
        "系统测试分为单元测试、集成测试、导出测试和前端构建测试。后端使用 pytest 编写测试用例，主要验证示例输入能否通过 Schema 校验、PLC 相关高风险是否能正确排序、风险等级边界是否正确、合规矩阵和整改计划是否生成，以及 PDF、Word、Excel、JSON 文件是否成功导出。",
    )
    table = doc.add_table(rows=1, cols=4)
    headers = ["测试类别", "测试内容", "结果", "说明"]
    for i, header in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], header, True)
    tests = [
        ("单元测试", "Schema、风险评分、合规映射", "通过", "pytest 共 9 项测试通过"),
        ("CLI 测试", "生成 PDF、Word、Excel、JSON", "通过", "outputs/demo 下生成四类报告"),
        ("前端构建", "TypeScript 与 Vite 构建", "通过", "npm run build 成功"),
        ("浏览器测试", "加载示例、切换页签、下载入口", "通过", "控制台未发现错误"),
    ]
    for row_data in tests:
        row = table.add_row().cells
        for i, value in enumerate(row_data):
            set_cell_text(row[i], value)
    style_table(table)
    add_body(
        doc,
        "实际测试结果表明，后端核心功能通过测试，CLI 可以成功生成 report.pdf、report.docx、remediation.xlsx 和 normalized_report.json。前端执行 npm run build 通过，说明 TypeScript 类型检查和 Vite 构建均正常。浏览器实测中，点击“加载示例”后可以正常渲染报告标题、风险指标、PLC 高风险项、攻击路径、合规矩阵和下载页面，控制台未发现错误。测试过程中曾发现 Recharts 饼图初次截图时可能处于动画状态，因此关闭图表动画以提高演示稳定性。",
    )

    add_heading(doc, "8. 总结与展望（优点、不足、未来改进方向）", 1)
    add_body(
        doc,
        "本文设计并实现了一个面向工控网络渗透测试的智能报告 Agent。系统的优点主要体现在三个方面：一是接口清晰，能够接收上游 Agent 的结构化输入；二是体现工控特色，风险评分考虑了生产影响、安全影响和控制设备关键性；三是交付形式完整，支持 Web 看板和多格式报告导出。与普通报告模板相比，本系统更重视风险解释、证据链、攻击路径和整改优先级。",
    )
    add_body(
        doc,
        "不足之处在于，目前合规映射仍以规则匹配为主，复杂语义理解能力有限；攻击路径生成在缺少上游路径时只能生成简化链路；LLM 增强模块目前只是预留接口，尚未实现完整的提示词控制、结果审查和事实一致性校验。未来可以从三方面改进：第一，引入更细粒度的工控资产知识库和标准条款库；第二，将攻击路径建模扩展为图数据库或规则推理；第三，完善 LLM 增强能力，使其在不改变事实依据的前提下优化报告表达和整改建议。",
    )

    add_heading(doc, "9. 参考文献", 1)
    references = [
        "NIST. SP 800-82 Rev. 3: Guide to Operational Technology (OT) Security. https://csrc.nist.gov/pubs/sp/800/82/r3/final.",
        "MITRE. ATT&CK for ICS. https://attack.mitre.org/techniques/ics/.",
        "FIRST. Common Vulnerability Scoring System v4.0 Specification Document. https://www.first.org/cvss/v4.0/specification-document.",
        "工业和信息化部. 工业控制系统网络安全防护指南. https://www.miit.gov.cn/.",
        "国家标准全文公开系统. GB/T 37980-2019 信息安全技术 工业控制系统安全检查指南. https://openstd.samr.gov.cn/.",
        "FastAPI. FastAPI Official Documentation. https://fastapi.tiangolo.com/.",
        "Pydantic. Pydantic Documentation. https://docs.pydantic.dev/.",
        "React. React Documentation. https://react.dev/.",
        "Recharts. Recharts Documentation. https://recharts.github.io/.",
    ]
    for index, ref in enumerate(references, start=1):
        add_reference(doc, index, ref)

    footer = doc.sections[0].footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("面向工业控制网络渗透测试的智能报告 Agent 设计与实现")
    set_east_asian_font(run, "宋体")
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(100, 116, 139)

    doc.save(OUT)


if __name__ == "__main__":
    build()
