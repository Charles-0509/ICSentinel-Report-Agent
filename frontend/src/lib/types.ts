export type RiskLevel = 'Critical' | 'High' | 'Medium' | 'Low' | 'Info';

export interface Evidence {
  type: string;
  summary: string;
  path_or_hash?: string | null;
}

export interface RiskFinding {
  finding_id: string;
  title: string;
  description: string;
  affected_assets: string[];
  affected_asset_names: string[];
  severity: string;
  cvss_score?: number | null;
  risk_score: number;
  risk_level: RiskLevel;
  risk_reason: string;
  cve: string[];
  cwe: string[];
  ports: number[];
  protocols: string[];
  exploitability: string;
  known_exploited: boolean;
  safety_impact: string;
  production_impact: string;
  patch_difficulty: string;
  evidence: Evidence[];
  recommendation: string;
  quality_flags: string[];
  compliance_refs: string[];
  attack_techniques: string[];
}

export interface ComplianceItem {
  finding_id: string;
  finding_title: string;
  standard: string;
  clause: string;
  control: string;
  status: string;
}

export interface RemediationItem {
  finding_id: string;
  title: string;
  priority: RiskLevel;
  owner_role: string;
  window: string;
  immediate_action: string;
  short_term_action: string;
  long_term_action: string;
}

export interface QualityCheck {
  target_id: string;
  target_type: string;
  severity: string;
  message: string;
}

export interface GraphNode {
  id: string;
  label: string;
  type: string;
  asset_type?: string;
  zone?: string;
  risk?: string;
  score?: number;
}

export interface GraphEdge {
  source: string;
  target: string;
  label: string;
}

export interface AttackPath {
  path_id: string;
  steps: string[];
  entry_asset_id?: string | null;
  target_asset_id?: string | null;
  final_impact: string;
}

export interface AnalysisResult {
  report_id: string;
  project_info: {
    project_name: string;
    target_name: string;
    test_time: string;
    tester: string;
    scope: string[];
    limitations: string[];
  };
  summary: {
    title: string;
    executive_summary: string;
    business_impact: string;
    recommended_strategy: string;
    key_risks: Array<{
      finding_id: string;
      title: string;
      risk_score: number;
      risk_level: RiskLevel;
    }>;
    llm_note?: string;
  };
  risk_statistics: {
    total_findings: number;
    by_level: Record<RiskLevel, number>;
    average_score: number;
    top_risks: Array<{
      finding_id: string;
      title: string;
      risk_score: number;
      risk_level: RiskLevel;
    }>;
  };
  asset_statistics: {
    total_assets: number;
    by_type: Record<string, number>;
    by_zone: Record<string, number>;
    by_purdue_level: Record<string, number>;
    by_protocol: Record<string, number>;
    critical_assets: Array<Record<string, string>>;
  };
  ranked_findings: RiskFinding[];
  attack_graph: {
    nodes: GraphNode[];
    edges: GraphEdge[];
    paths: AttackPath[];
  };
  compliance_matrix: ComplianceItem[];
  remediation_plan: RemediationItem[];
  quality_checks: QualityCheck[];
  exports: Record<string, string>;
}
