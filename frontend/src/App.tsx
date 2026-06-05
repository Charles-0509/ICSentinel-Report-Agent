import { useMemo, useState } from 'react';
import {
  Activity,
  Download,
  FileJson,
  FileSpreadsheet,
  FileText,
  Gauge,
  Network,
  RefreshCw,
  Shield,
  Upload,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import AttackGraph from './components/AttackGraph';
import FindingsTable from './components/FindingsTable';
import MetricTile from './components/MetricTile';
import RiskBadge from './components/RiskBadge';
import { analyzePayload, downloadUrl, loadSample, uploadJson } from './lib/api';
import type { AnalysisResult, RiskLevel } from './lib/types';

type Tab = 'overview' | 'findings' | 'graph' | 'compliance' | 'remediation' | 'downloads';

const levelColors: Record<RiskLevel, string> = {
  Critical: '#dc2626',
  High: '#f97316',
  Medium: '#d97706',
  Low: '#0f766e',
  Info: '#64748b',
};

const tabs: Array<{ id: Tab; label: string }> = [
  { id: 'overview', label: '风险总览' },
  { id: 'findings', label: '漏洞详情' },
  { id: 'graph', label: '攻击路径' },
  { id: 'compliance', label: '合规矩阵' },
  { id: 'remediation', label: '整改计划' },
  { id: 'downloads', label: '报告下载' },
];

export default function App() {
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [activeTab, setActiveTab] = useState<Tab>('overview');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  const riskChart = useMemo(() => {
    if (!result) return [];
    return Object.entries(result.risk_statistics.by_level).map(([name, value]) => ({
      name,
      value,
      fill: levelColors[name as RiskLevel],
    }));
  }, [result]);

  const assetTypeChart = useMemo(() => {
    if (!result) return [];
    return Object.entries(result.asset_statistics.by_type).map(([name, value]) => ({ name, value }));
  }, [result]);

  async function handleSample() {
    await run(async () => {
      const payload = await loadSample();
      return analyzePayload(payload);
    });
  }

  async function handleFile(file?: File) {
    if (!file) return;
    await run(() => uploadJson(file));
  }

  async function run(action: () => Promise<AnalysisResult>) {
    setBusy(true);
    setError('');
    try {
      const next = await action();
      setResult(next);
      setActiveTab('overview');
    } catch (err) {
      setError(err instanceof Error ? err.message : '分析失败');
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="app">
      <header className="topbar">
        <div>
          <div className="eyebrow">ICS Reporting Agent</div>
          <h1>工控渗透测试智能报告 Agent</h1>
        </div>
        <div className="actions">
          <label className="icon-button" title="上传 JSON">
            <Upload size={18} />
            <input type="file" accept=".json,application/json" onChange={(event) => handleFile(event.target.files?.[0])} />
          </label>
          <button className="primary-button" onClick={handleSample} disabled={busy}>
            {busy ? <RefreshCw size={18} className="spin" /> : <FileJson size={18} />}
            加载示例
          </button>
        </div>
      </header>

      {error && <div className="error-bar">{error}</div>}

      {!result ? (
        <section className="empty-state">
          <div className="empty-panel">
            <Shield size={42} />
            <h2>等待上游 Agent 数据</h2>
            <p>接收资产、发现项、证据、攻击路径和报告选项后生成报告。</p>
            <div className="empty-actions">
              <button className="primary-button" onClick={handleSample} disabled={busy}>
                <FileJson size={18} />
                加载示例
              </button>
              <label className="secondary-button">
                <Upload size={18} />
                上传 JSON
                <input type="file" accept=".json,application/json" onChange={(event) => handleFile(event.target.files?.[0])} />
              </label>
            </div>
          </div>
        </section>
      ) : (
        <>
          <section className="summary-band">
            <div>
              <h2>{result.summary.title}</h2>
              <p>{result.summary.executive_summary}</p>
            </div>
            <div className="report-meta">
              <span>{result.project_info.test_time}</span>
              <span>{result.project_info.tester}</span>
              <span className="mono">{result.report_id.slice(0, 8)}</span>
            </div>
          </section>

          <section className="metrics-grid">
            <MetricTile label="资产总数" value={result.asset_statistics.total_assets} tone="teal" icon={<Network size={20} />} />
            <MetricTile label="发现总数" value={result.risk_statistics.total_findings} tone="violet" icon={<Activity size={20} />} />
            <MetricTile label="严重/高危" value={(result.risk_statistics.by_level.Critical ?? 0) + (result.risk_statistics.by_level.High ?? 0)} tone="red" icon={<Shield size={20} />} />
            <MetricTile label="平均风险分" value={result.risk_statistics.average_score} tone="orange" icon={<Gauge size={20} />} />
          </section>

          <nav className="tabs" aria-label="报告视图">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                className={activeTab === tab.id ? 'active' : ''}
                onClick={() => setActiveTab(tab.id)}
              >
                {tab.label}
              </button>
            ))}
          </nav>

          {activeTab === 'overview' && (
            <section className="content-grid">
              <div className="panel">
                <div className="panel-header">
                  <h3>风险分布</h3>
                </div>
                <div className="chart-box">
                  <ResponsiveContainer width="100%" height={260}>
                    <PieChart>
                      <Pie data={riskChart} dataKey="value" nameKey="name" innerRadius={58} outerRadius={92} isAnimationActive={false}>
                        {riskChart.map((entry) => (
                          <Cell key={entry.name} fill={entry.fill} />
                        ))}
                      </Pie>
                      <Tooltip />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </div>
              <div className="panel">
                <div className="panel-header">
                  <h3>资产类型</h3>
                </div>
                <div className="chart-box">
                  <ResponsiveContainer width="100%" height={260}>
                    <BarChart data={assetTypeChart}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="name" />
                      <YAxis allowDecimals={false} />
                      <Tooltip />
                      <Bar dataKey="value" fill="#0f766e" radius={[4, 4, 0, 0]} isAnimationActive={false} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
              <div className="panel wide">
                <div className="panel-header">
                  <h3>关键风险</h3>
                </div>
                <div className="risk-list">
                  {result.risk_statistics.top_risks.map((risk) => (
                    <div className="risk-row" key={risk.finding_id}>
                      <span className="mono">{risk.finding_id}</span>
                      <strong>{risk.title}</strong>
                      <RiskBadge level={risk.risk_level} />
                      <span className="score">{risk.risk_score.toFixed(1)}</span>
                    </div>
                  ))}
                </div>
              </div>
            </section>
          )}

          {activeTab === 'findings' && <FindingsTable findings={result.ranked_findings} />}

          {activeTab === 'graph' && (
            <section className="panel">
              <div className="panel-header">
                <h3>攻击路径与资产关系</h3>
              </div>
              <AttackGraph nodes={result.attack_graph.nodes} edges={result.attack_graph.edges} />
              <div className="path-list">
                {result.attack_graph.paths.map((path) => (
                  <div className="path-item" key={path.path_id}>
                    <span className="mono">{path.path_id}</span>
                    <strong>{path.steps.join(' -> ')}</strong>
                    <p>{path.final_impact}</p>
                  </div>
                ))}
              </div>
            </section>
          )}

          {activeTab === 'compliance' && (
            <div className="table-shell">
              <table>
                <thead>
                  <tr>
                    <th>发现</th>
                    <th>标准</th>
                    <th>条款/主题</th>
                    <th>控制要求</th>
                    <th>状态</th>
                  </tr>
                </thead>
                <tbody>
                  {result.compliance_matrix.map((item, index) => (
                    <tr key={`${item.finding_id}-${item.standard}-${index}`}>
                      <td className="mono">{item.finding_id}</td>
                      <td>{item.standard}</td>
                      <td>{item.clause}</td>
                      <td>{item.control}</td>
                      <td>{item.status}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {activeTab === 'remediation' && (
            <div className="table-shell">
              <table>
                <thead>
                  <tr>
                    <th>编号</th>
                    <th>优先级</th>
                    <th>责任角色</th>
                    <th>整改窗口</th>
                    <th>立即缓解</th>
                    <th>短期整改</th>
                  </tr>
                </thead>
                <tbody>
                  {result.remediation_plan.map((item) => (
                    <tr key={item.finding_id}>
                      <td className="mono">{item.finding_id}</td>
                      <td><RiskBadge level={item.priority} /></td>
                      <td>{item.owner_role}</td>
                      <td>{item.window}</td>
                      <td>{item.immediate_action}</td>
                      <td>{item.short_term_action}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {activeTab === 'downloads' && (
            <section className="download-grid">
              {[
                ['pdf', 'PDF 报告', FileText],
                ['docx', 'Word 报告', FileText],
                ['xlsx', '整改 Excel', FileSpreadsheet],
                ['json', '标准 JSON', FileJson],
              ].map(([format, label, Icon]) => (
                <a className="download-tile" href={downloadUrl(result.exports[format as string])} key={format as string}>
                  <Icon size={24} />
                  <span>{label as string}</span>
                  <Download size={18} />
                </a>
              ))}
            </section>
          )}
        </>
      )}
    </main>
  );
}
