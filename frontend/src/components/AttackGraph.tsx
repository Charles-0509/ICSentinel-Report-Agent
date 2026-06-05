import type { GraphEdge, GraphNode } from '../lib/types';

interface Props {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

const riskColor: Record<string, string> = {
  Critical: '#dc2626',
  High: '#f97316',
  Medium: '#d97706',
  Low: '#0f766e',
  Info: '#64748b',
};

export default function AttackGraph({ nodes, edges }: Props) {
  const displayNodes = nodes.slice(0, 14);
  const width = 880;
  const height = 360;
  const centerX = width / 2;
  const centerY = height / 2;
  const radius = 130;
  const positions = new Map<string, { x: number; y: number }>();

  displayNodes.forEach((node, index) => {
    const angle = (Math.PI * 2 * index) / Math.max(displayNodes.length, 1) - Math.PI / 2;
    positions.set(node.id, {
      x: centerX + Math.cos(angle) * radius,
      y: centerY + Math.sin(angle) * radius,
    });
  });

  const visibleEdges = edges.filter((edge) => positions.has(edge.source) && positions.has(edge.target)).slice(0, 28);

  return (
    <div className="graph-wrap">
      <svg viewBox={`0 0 ${width} ${height}`} role="img" aria-label="攻击路径图">
        <defs>
          <marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
            <path d="M0,0 L0,6 L7,3 z" fill="#64748b" />
          </marker>
        </defs>
        {visibleEdges.map((edge, index) => {
          const source = positions.get(edge.source)!;
          const target = positions.get(edge.target)!;
          return (
            <g key={`${edge.source}-${edge.target}-${index}`}>
              <line
                x1={source.x}
                y1={source.y}
                x2={target.x}
                y2={target.y}
                stroke="#94a3b8"
                strokeWidth="1.5"
                markerEnd="url(#arrow)"
              />
            </g>
          );
        })}
        {displayNodes.map((node) => {
          const position = positions.get(node.id)!;
          const fill = node.type === 'finding' ? riskColor[node.risk ?? 'Info'] ?? '#64748b' : '#0f766e';
          return (
            <g key={node.id} transform={`translate(${position.x}, ${position.y})`}>
              <circle r={node.type === 'finding' ? 24 : 22} fill={fill} stroke="#fff" strokeWidth="3" />
              <text y="4" textAnchor="middle" fontSize="10" fontWeight="700" fill="#fff">
                {node.id}
              </text>
              <foreignObject x="-64" y="30" width="128" height="42">
                <div className="graph-label">{node.label}</div>
              </foreignObject>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
