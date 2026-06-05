from __future__ import annotations

from backend.models import ComplianceItem, RemediationItem, RiskFinding


def map_compliance(findings: list[RiskFinding]) -> list[ComplianceItem]:
    matrix: list[ComplianceItem] = []
    for finding in findings:
        title = finding.title.lower()
        protocols = " ".join(finding.protocols).lower()
        refs = [
            ("工信部工业控制系统网络安全防护指南", "资产和配置管理", "识别关键资产并落实配置加固"),
            ("GB/T 37980-2019", "安全检查-脆弱性管理", "对发现的脆弱性进行验证、记录和整改"),
            ("NIST SP 800-82 Rev.3", "Risk Management", "结合 OT 可用性和安全生产影响评估风险"),
        ]

        if "弱口令" in title or "password" in title or "口令" in title:
            refs.extend(
                [
                    ("工信部工业控制系统网络安全防护指南", "身份鉴别", "强化账号口令和远程访问认证"),
                    ("MITRE ATT&CK for ICS", "Valid Accounts", "使用有效账号访问工控系统"),
                ]
            )
            finding.attack_techniques.append("MITRE ATT&CK for ICS: Valid Accounts")
        if "modbus" in protocols or "s7" in protocols or "opc" in protocols or "工业协议" in title:
            refs.extend(
                [
                    ("工信部工业控制系统网络安全防护指南", "边界防护", "限制工业协议跨区域访问"),
                    ("MITRE ATT&CK for ICS", "Control Device Identification", "识别和访问控制设备"),
                ]
            )
            finding.attack_techniques.append("MITRE ATT&CK for ICS: Control Device Identification")
        if finding.known_exploited or finding.cve:
            refs.extend(
                [
                    ("CISA KEV/CVE", "漏洞优先处置", "优先修复存在公开利用或在野利用的漏洞"),
                    ("GB/T 37980-2019", "补丁和漏洞管理", "建立补丁评估、测试、部署和回退流程"),
                ]
            )
        if "远程" in title or "remote" in title:
            refs.append(("工信部工业控制系统网络安全防护指南", "远程访问安全", "远程维护应经过认证、审计和最小授权"))

        unique_refs = []
        seen = set()
        for ref in refs:
            if ref not in seen:
                seen.add(ref)
                unique_refs.append(ref)

        finding.compliance_refs = [f"{standard}/{clause}" for standard, clause, _ in unique_refs]
        for standard, clause, control in unique_refs:
            matrix.append(
                ComplianceItem(
                    finding_id=finding.finding_id,
                    finding_title=finding.title,
                    standard=standard,
                    clause=clause,
                    control=control,
                )
            )
    return matrix


def build_remediation_plan(findings: list[RiskFinding]) -> list[RemediationItem]:
    plan: list[RemediationItem] = []
    for finding in findings:
        priority = finding.risk_level
        if priority == "Critical":
            window = "24 小时内完成临时缓解，最近停机窗口完成根治"
        elif priority == "High":
            window = "3-7 天内完成缓解，30 天内完成整改"
        elif priority == "Medium":
            window = "30-60 天内纳入维护计划"
        else:
            window = "下一个常规维护周期处理"

        owner = "工控安全负责人"
        title = finding.title.lower()
        if "弱口令" in title or "账号" in title:
            owner = "系统管理员"
            immediate = "禁用默认账号和弱口令账号，限制异常登录来源。"
            short = "启用强口令策略、多因素认证和最小权限授权。"
            long = "建设统一账号治理、定期审计和远程维护审批流程。"
        elif finding.cve or finding.known_exploited:
            owner = "运维与设备厂商"
            immediate = "限制受影响服务访问范围，增加访问控制和监测规则。"
            short = "在测试环境验证补丁或升级包，制定回退方案后窗口期部署。"
            long = "建立工控漏洞情报订阅、补丁评估和资产版本基线机制。"
        elif finding.protocols:
            owner = "网络管理员"
            immediate = "使用 ACL 或工业防火墙限制非必要工业协议访问。"
            short = "按区域梳理协议白名单，关闭非业务必需端口。"
            long = "推进控制网分区分域、纵深防御和工业协议审计。"
        else:
            immediate = "对受影响资产采取访问限制并保留现场证据。"
            short = finding.recommendation
            long = "纳入工控安全基线、巡检和应急演练流程。"

        plan.append(
            RemediationItem(
                finding_id=finding.finding_id,
                title=finding.title,
                priority=priority,
                owner_role=owner,
                window=window,
                immediate_action=immediate,
                short_term_action=short,
                long_term_action=long,
            )
        )
    return plan
