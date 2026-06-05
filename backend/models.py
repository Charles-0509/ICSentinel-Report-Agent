from __future__ import annotations

from datetime import date
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator


class Level(str, Enum):
    critical = "Critical"
    high = "High"
    medium = "Medium"
    low = "Low"
    info = "Info"
    unknown = "Unknown"


class Exposure(str, Enum):
    internet = "Internet"
    enterprise = "Enterprise"
    dmz = "DMZ"
    internal = "Internal"
    isolated = "Isolated"
    unknown = "Unknown"


class ProjectInfo(BaseModel):
    project_name: str = "工控网络渗透测试"
    target_name: str = "未命名测试目标"
    test_time: str = Field(default_factory=lambda: date.today().isoformat())
    tester: str = "测试小组"
    scope: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class Asset(BaseModel):
    asset_id: str | None = None
    ip: str
    hostname: str | None = None
    asset_type: str = "Unknown"
    vendor: str | None = None
    model: str | None = None
    os: str | None = None
    purdue_level: str = "Unknown"
    zone: str = "unknown"
    protocols: list[str] = Field(default_factory=list)
    ports: list[int] = Field(default_factory=list)
    business_criticality: Level = Level.medium
    exposure: Exposure = Exposure.internal

    @model_validator(mode="after")
    def ensure_hostname(self) -> "Asset":
        if not self.hostname:
            self.hostname = self.ip
        return self


class TopologyEdge(BaseModel):
    source_asset_id: str
    target_asset_id: str
    relation: str = "can_access"
    protocol: str | None = None


class Evidence(BaseModel):
    type: Literal["text", "screenshot", "log", "file", "command"] = "text"
    summary: str
    path_or_hash: str | None = None


class Finding(BaseModel):
    finding_id: str | None = None
    title: str
    description: str = ""
    affected_assets: list[str] = Field(default_factory=list)
    severity: Level = Level.medium
    cvss_score: float | None = Field(default=None, ge=0, le=10)
    cvss_vector: str | None = None
    cve: list[str] = Field(default_factory=list)
    cwe: list[str] = Field(default_factory=list)
    ports: list[int] = Field(default_factory=list)
    protocols: list[str] = Field(default_factory=list)
    exploitability: Level = Level.medium
    known_exploited: bool = False
    safety_impact: Level = Level.medium
    production_impact: Level = Level.medium
    patch_difficulty: Level = Level.medium
    evidence: list[Evidence] = Field(default_factory=list)
    recommendation: str | None = None


class AttackPath(BaseModel):
    path_id: str | None = None
    steps: list[str] = Field(default_factory=list)
    entry_asset_id: str | None = None
    target_asset_id: str | None = None
    final_impact: str = "可能影响工控网络关键业务"


class ReportOptions(BaseModel):
    language: str = "zh-CN"
    include_llm_enhancement: bool = False
    mask_sensitive_data: bool = True


class ReportDataset(BaseModel):
    project_info: ProjectInfo = Field(default_factory=ProjectInfo)
    assets: list[Asset] = Field(default_factory=list)
    topology: list[TopologyEdge] = Field(default_factory=list)
    findings: list[Finding] = Field(default_factory=list)
    attack_paths: list[AttackPath] = Field(default_factory=list)
    report_options: ReportOptions = Field(default_factory=ReportOptions)

    @field_validator("findings")
    @classmethod
    def require_findings(cls, value: list[Finding]) -> list[Finding]:
        if not value:
            raise ValueError("至少需要 1 条发现项 findings")
        return value


class RiskFinding(BaseModel):
    finding_id: str
    title: str
    description: str
    affected_assets: list[str]
    affected_asset_names: list[str]
    severity: str
    cvss_score: float | None
    risk_score: float
    risk_level: str
    risk_reason: str
    cve: list[str]
    cwe: list[str]
    ports: list[int]
    protocols: list[str]
    exploitability: str
    known_exploited: bool
    safety_impact: str
    production_impact: str
    patch_difficulty: str
    evidence: list[Evidence]
    recommendation: str
    quality_flags: list[str] = Field(default_factory=list)
    compliance_refs: list[str] = Field(default_factory=list)
    attack_techniques: list[str] = Field(default_factory=list)


class ComplianceItem(BaseModel):
    finding_id: str
    finding_title: str
    standard: str
    clause: str
    control: str
    status: str = "存在差距"


class RemediationItem(BaseModel):
    finding_id: str
    title: str
    priority: str
    owner_role: str
    window: str
    immediate_action: str
    short_term_action: str
    long_term_action: str


class QualityCheck(BaseModel):
    target_id: str
    target_type: Literal["finding", "asset", "report"]
    severity: Literal["error", "warning", "info"]
    message: str


class AttackGraph(BaseModel):
    nodes: list[dict[str, Any]]
    edges: list[dict[str, Any]]
    paths: list[dict[str, Any]]


class AnalysisResult(BaseModel):
    report_id: str
    project_info: ProjectInfo
    normalized_dataset: ReportDataset
    summary: dict[str, Any]
    risk_statistics: dict[str, Any]
    asset_statistics: dict[str, Any]
    ranked_findings: list[RiskFinding]
    attack_graph: AttackGraph
    compliance_matrix: list[ComplianceItem]
    remediation_plan: list[RemediationItem]
    quality_checks: list[QualityCheck]
    exports: dict[str, str]
