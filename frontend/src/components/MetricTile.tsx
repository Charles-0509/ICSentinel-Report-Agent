import type { ReactNode } from 'react';

interface Props {
  label: string;
  value: string | number;
  tone?: 'red' | 'orange' | 'teal' | 'violet' | 'neutral';
  icon: ReactNode;
}

export default function MetricTile({ label, value, tone = 'neutral', icon }: Props) {
  return (
    <div className={`metric metric-${tone}`}>
      <div className="metric-icon">{icon}</div>
      <div>
        <div className="metric-value">{value}</div>
        <div className="metric-label">{label}</div>
      </div>
    </div>
  );
}
