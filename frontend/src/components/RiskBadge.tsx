import type { RiskLevel } from '../lib/types';

export default function RiskBadge({ level }: { level: RiskLevel | string }) {
  return <span className={`risk-badge risk-${String(level).toLowerCase()}`}>{level}</span>;
}
