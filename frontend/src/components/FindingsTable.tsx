import { ShieldAlert } from 'lucide-react';
import RiskBadge from './RiskBadge';
import type { RiskFinding } from '../lib/types';

export default function FindingsTable({ findings }: { findings: RiskFinding[] }) {
  return (
    <div className="table-shell">
      <table>
        <thead>
          <tr>
            <th>编号</th>
            <th>发现</th>
            <th>风险</th>
            <th>影响资产</th>
            <th>协议/端口</th>
            <th>证据</th>
          </tr>
        </thead>
        <tbody>
          {findings.map((finding) => (
            <tr key={finding.finding_id}>
              <td className="mono">{finding.finding_id}</td>
              <td>
                <div className="cell-title">
                  <ShieldAlert size={16} />
                  {finding.title}
                </div>
                <div className="muted">{finding.description}</div>
              </td>
              <td>
                <RiskBadge level={finding.risk_level} />
                <div className="score">{finding.risk_score.toFixed(1)}</div>
              </td>
              <td>{finding.affected_asset_names.join('、') || '未关联'}</td>
              <td>
                <div>{finding.protocols.join('、') || '-'}</div>
                <div className="muted">{finding.ports.join('、') || '-'}</div>
              </td>
              <td>
                {finding.evidence.length} 条
                {finding.quality_flags.length > 0 && <div className="warn-text">{finding.quality_flags.join('、')}</div>}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
