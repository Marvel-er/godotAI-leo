'use client';

import React, { useState, useEffect, useCallback, useMemo, useRef } from 'react';
import { GraphNode, GraphEdge } from '@/lib/projects';

// ============ 常量 ============
const NODE_TYPES = [
  { key: 'project', label: '项目', color: '#478cbf' },
  { key: 'scene', label: '场景', color: '#e8a838' },
  { key: 'script', label: '脚本', color: '#6cc070' },
  { key: 'node', label: '节点', color: '#8b8b8b' },
  { key: 'signal', label: '信号', color: '#e05c73' },
  { key: 'signal_def', label: '信号定义', color: '#d94f6b' },
];

const NODE_COLOR_MAP = Object.fromEntries(NODE_TYPES.map(t => [t.key, t.color]));

const EDGE_TYPES: Record<string, { label: string; color: string; dash?: string }> = {
  contains:     { label: '包含', color: '#4a6a8a' },
  child:        { label: '子节点', color: '#6a8a9a' },
  extends:      { label: '继承', color: '#e8a838', dash: '8,4' },
  uses_script:  { label: '使用脚本', color: '#6cc070' },
  binds_script: { label: '绑定脚本', color: '#6cc070', dash: '4,4' },
  references:   { label: '引用', color: '#8b8b8b', dash: '2,2' },
  instances:    { label: '实例化', color: '#c77dba', dash: '6,3' },
  signal:       { label: '信号', color: '#e05c73' },
  contains_node:{ label: '节点', color: '#5a5a5a' },
  defines_signal:{ label: '定义信号', color: '#d94f6b' },
};

// ============ 节点卡片尺寸 ============
const CARD_W = 180;
const CARD_H = 52;
const CARD_HEADER_H = 22;
const PORT_R = 5;

// ============ 力导向布局（含碰撞避免） ============
interface LayoutNode {
  id: string; x: number; y: number; vx: number; vy: number;
  nodeType: string; label: string; data: Record<string, any>;
}

function forceLayout(
  nodes: LayoutNode[],
  edges: { source: string; target: string }[],
  w: number, h: number
): LayoutNode[] {
  const map = new Map(nodes.map(n => [n.id, n]));
  const iterations = 100;

  for (let iter = 0; iter < iterations; iter++) {
    const temp = 1 - iter / iterations;

    // 斥力（带卡片碰撞避免）
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const dx = nodes[j].x - nodes[i].x;
        const dy = nodes[j].y - nodes[i].y;
        const dist = Math.sqrt(dx * dx + dy * dy) || 1;
        // 卡片碰撞：最小距离 = 卡片对角线
        const minDist = Math.sqrt(CARD_W * CARD_W + CARD_H * CARD_H) + 20;
        const repulsion = dist < minDist
          ? (minDist - dist) * 2 + 800 / (dist * dist)
          : 800 * temp / (dist * dist);
        const fx = (dx / dist) * repulsion;
        const fy = (dy / dist) * repulsion;
        nodes[i].vx -= fx; nodes[i].vy -= fy;
        nodes[j].vx += fx; nodes[j].vy += fy;
      }
    }

    // 引力（沿边）
    for (const e of edges) {
      const s = map.get(e.source), t = map.get(e.target);
      if (!s || !t) continue;
      const dx = t.x - s.x, dy = t.y - s.y;
      const dist = Math.sqrt(dx * dx + dy * dy) || 1;
      const idealDist = 250;
      const f = (dist - idealDist) * 0.003;
      s.vx += dx * f; s.vy += dy * f;
      t.vx -= dx * f; t.vy -= dy * f;
    }

    // 中心引力
    for (const n of nodes) {
      n.vx += (w / 2 - n.x) * 0.005;
      n.vy += (h / 2 - n.y) * 0.005;
    }

    // 更新位置
    for (const n of nodes) {
      n.vx *= 0.8; n.vy *= 0.8;
      n.x += n.vx; n.y += n.vy;
      n.x = Math.max(CARD_W / 2 + 10, Math.min(w - CARD_W / 2 - 10, n.x));
      n.y = Math.max(CARD_H / 2 + 10, Math.min(h - CARD_H / 2 - 10, n.y));
    }
  }
  return nodes;
}

// ============ 贝塞尔曲线 ============
function bezierPath(sx: number, sy: number, tx: number, ty: number): string {
  const dx = tx - sx, dy = ty - sy;
  const cx = Math.abs(dx) * 0.5;
  const cy = Math.abs(dy) * 0.1;
  return `M ${sx} ${sy} C ${sx + cx} ${sy + cy}, ${tx - cx} ${ty - cy}, ${tx} ${ty}`;
}

// ============ 卡片组件 ============
function NodeCard({
  node, isSelected, isHighlighted, isDimmed, onClick, onDragStart,
}: {
  node: LayoutNode; isSelected: boolean; isHighlighted: boolean; isDimmed: boolean;
  onClick: () => void; onDragStart: (e: React.MouseEvent) => void;
}) {
  const color = NODE_COLOR_MAP[node.nodeType] || '#8b8b8b';
  const typeLabel = NODE_TYPES.find(t => t.key === node.nodeType)?.label || node.nodeType;

  return (
    <g
      transform={`translate(${node.x - CARD_W / 2}, ${node.y - CARD_H / 2})`}
      onClick={onClick}
      onMouseDown={onDragStart}
      style={{ cursor: 'grab' }}
      opacity={isDimmed ? 0.15 : 1}
    >
      {/* 卡片阴影 */}
      <rect x={2} y={2} width={CARD_W} height={CARD_H} rx={8} fill="rgba(0,0,0,0.4)" />

      {/* 卡片背景 */}
      <rect
        width={CARD_W} height={CARD_H} rx={8}
        fill="#1e2128"
        stroke={isSelected ? '#fff' : isHighlighted ? color : '#3a3f4b'}
        strokeWidth={isSelected ? 2 : isHighlighted ? 1.5 : 1}
      />

      {/* 顶部色条 */}
      <rect x={0} y={0} width={CARD_W} height={CARD_HEADER_H} rx={8} fill={color} opacity={0.9} />
      <rect x={0} y={CARD_HEADER_H - 4} width={CARD_W} height={4} fill={color} opacity={0.9} />

      {/* 类型标签 */}
      <text x={8} y={15} fill="#fff" fontSize={10} fontFamily="Inter, system-ui, sans-serif" fontWeight="600">
        {typeLabel}
      </text>

      {/* 节点名称 */}
      <text x={8} y={CARD_HEADER_H + 18} fill="#d1d5db" fontSize={11} fontFamily="Inter, system-ui, sans-serif" fontWeight="500">
        {node.label.length > 22 ? node.label.slice(0, 20) + '...' : node.label}
      </text>

      {/* 统计信息（如果有） */}
      {node.data.funcs !== undefined && node.data.funcs !== null && (
        <text x={CARD_W - 8} y={CARD_HEADER_H + 18} fill="#6b7280" fontSize={9} fontFamily="Inter, system-ui, sans-serif" textAnchor="end">
          {node.data.funcs} fn
        </text>
      )}

      {/* 输入端口（左侧） */}
      <circle cx={0} cy={CARD_H / 2} r={PORT_R} fill="#1e2128" stroke={color} strokeWidth={1.5} />

      {/* 输出端口（右侧） */}
      <circle cx={CARD_W} cy={CARD_H / 2} r={PORT_R} fill={color} stroke="#1e2128" strokeWidth={1.5} />
    </g>
  );
}

// ============ 主组件 ============
interface DepGraphProps {
  nodes: GraphNode[];
  edges: GraphEdge[];
  projectName: string;
}

export default function DependencyGraph({ nodes: rawNodes, edges: rawEdges, projectName }: DepGraphProps) {
  const svgRef = useRef<SVGSVGElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const [dims, setDims] = useState({ w: 900, h: 600 });
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [selectedNode, setSelectedNode] = useState<LayoutNode | null>(null);
  const [hoveredNode, setHoveredNode] = useState<LayoutNode | null>(null);
  const [hoveredEdge, setHoveredEdge] = useState<{ x: number; y: number; label: string } | null>(null);
  const [search, setSearch] = useState('');
  const [activeTypes, setActiveTypes] = useState<Set<string>>(new Set(NODE_TYPES.map(t => t.key)));
  const [draggingNodeId, setDraggingNodeId] = useState<string | null>(null);
  const dragRef = useRef({ startX: 0, startY: 0, nodeX: 0, nodeY: 0, nodeId: '' });

  // 容器尺寸
  useEffect(() => {
    if (!containerRef.current) return;
    const obs = new ResizeObserver(entries => {
      const r = entries[0]?.contentRect;
      if (r) setDims({ w: r.width || 900, h: r.height || 600 });
    });
    obs.observe(containerRef.current);
    setDims({ w: containerRef.current.clientWidth || 900, h: containerRef.current.clientHeight || 600 });
    return () => obs.disconnect();
  }, []);

  // 初始化布局
  const layout = useMemo(() => {
    const nodes: LayoutNode[] = rawNodes.map((n, i) => {
      const angle = (i * 137.508 * Math.PI) / 180;
      const r = Math.sqrt(i / Math.max(rawNodes.length, 1)) * Math.min(dims.w, dims.h) * 0.3;
      return {
        id: n.data.id, x: dims.w / 2 + r * Math.cos(angle), y: dims.h / 2 + r * Math.sin(angle),
        vx: 0, vy: 0, nodeType: n.data.nodeType, label: n.data.label, data: n.data,
      };
    });
    const edges = rawEdges.map(e => ({ source: e.data.source, target: e.data.target, edgeType: e.data.edgeType }));
    return forceLayout(nodes, edges, dims.w, dims.h);
  }, [rawNodes, rawEdges, dims]);

  // 节点状态
  const layoutRef = useRef(layout);
  const [nodePositions, setNodePositions] = useState(() => new Map(layout.map(n => [n.id, { x: n.x, y: n.y }])));

  // 当布局更新时同步位置
  useEffect(() => {
    setNodePositions(new Map(layout.map(n => [n.id, { x: n.x, y: n.y }])));
    layoutRef.current = layout;
  }, [layout]);

  const nodeMap = useMemo(() => {
    const m = new Map(layoutRef.current.map(n => [n.id, n]));
    return m;
  }, [layout]);

  // 筛选
  const visibleNodeIds = useMemo(() => {
    const searchLower = search.toLowerCase();
    return new Set(
      layout.filter(n =>
        activeTypes.has(n.nodeType) &&
        (!search || n.label.toLowerCase().includes(searchLower) || n.nodeType.includes(searchLower))
      ).map(n => n.id)
    );
  }, [layout, search, activeTypes]);

  // 选中节点的关联节点
  const connectedIds = useMemo(() => {
    const ids = new Set<string>();
    if (selectedNode) {
      ids.add(selectedNode.id);
      for (const e of rawEdges) {
        if (e.data.source === selectedNode.id) ids.add(e.data.target);
        if (e.data.target === selectedNode.id) ids.add(e.data.source);
      }
    }
    return ids;
  }, [selectedNode, rawEdges]);

  // 滚轮缩放
  const handleWheel = useCallback((e: React.WheelEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setZoom(z => Math.min(3, Math.max(0.2, z - e.deltaY * 0.001)));
  }, []);

  // 平移
  const [isPanning, setIsPanning] = useState(false);
  const panStart = useRef({ x: 0, y: 0, px: 0, py: 0 });

  const handleMouseDown = useCallback((e: React.MouseEvent) => {
    if (e.button !== 0) return;
    setIsPanning(true);
    panStart.current = { x: e.clientX, y: e.clientY, px: pan.x, py: pan.y };
  }, [pan]);

  const handleMouseMove = useCallback((e: React.MouseEvent) => {
    if (draggingNodeId) {
      // 拖拽单个节点
      const dx = (e.clientX - dragRef.current.startX) / zoom;
      const dy = (e.clientY - dragRef.current.startY) / zoom;
      setNodePositions(prev => {
        const next = new Map(prev);
        next.set(draggingNodeId, { x: dragRef.current.nodeX + dx, y: dragRef.current.nodeY + dy });
        return next;
      });
    } else if (isPanning) {
      setPan({
        x: panStart.current.px + (e.clientX - panStart.current.x),
        y: panStart.current.py + (e.clientY - panStart.current.y),
      });
    }
  }, [isPanning, draggingNodeId, zoom]);

  const handleMouseUp = useCallback(() => {
    setDraggingNodeId(null);
    setIsPanning(false);
  }, []);

  // 节点拖拽开始
  const handleNodeDragStart = useCallback((nodeId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    const pos = nodePositions.get(nodeId);
    if (!pos) return;
    setDraggingNodeId(nodeId);
    dragRef.current = { startX: e.clientX, startY: e.clientY, nodeX: pos.x, nodeY: pos.y, nodeId };
  }, [nodePositions]);

  const toggleType = useCallback((key: string) => {
    setActiveTypes(prev => {
      const next = new Set(prev);
      if (next.has(key)) next.delete(key); else next.add(key);
      return next;
    });
  }, []);

  // 缩放控件
  const handleZoomBtn = useCallback((dir: 'in' | 'out' | 'fit') => {
    if (dir === 'in') setZoom(z => Math.min(3, z * 1.3));
    else if (dir === 'out') setZoom(z => Math.max(0.2, z / 1.3));
    else { setZoom(1); setPan({ x: 0, y: 0 }); }
  }, []);

  // 导出
  const handleExport = useCallback((format: 'png' | 'svg' | 'json') => {
    const svgEl = svgRef.current;
    if (!svgEl) return;

    if (format === 'svg') {
      const svgData = new XMLSerializer().serializeToString(svgEl);
      const blob = new Blob([svgData], { type: 'image/svg+xml' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a'); a.href = url; a.download = `${projectName}_dependencies.svg`; a.click();
      URL.revokeObjectURL(url);
    } else if (format === 'png') {
      const svgData = new XMLSerializer().serializeToString(svgEl);
      const canvas = document.createElement('canvas');
      canvas.width = dims.w * 2; canvas.height = dims.h * 2;
      const ctx = canvas.getContext('2d')!;
      ctx.scale(2, 2);
      const img = new Image();
      const blob = new Blob([svgData], { type: 'image/svg+xml' });
      const url = URL.createObjectURL(blob);
      img.onload = () => {
        ctx.fillStyle = '#1a1d24';
        ctx.fillRect(0, 0, dims.w, dims.h);
        ctx.drawImage(img, 0, 0, dims.w, dims.h);
        const a = document.createElement('a'); a.href = canvas.toDataURL('image/png'); a.download = `${projectName}_dependencies.png`; a.click();
        URL.revokeObjectURL(url);
      };
      img.src = url;
    } else if (format === 'json') {
      const data = { nodes: rawNodes, edges: rawEdges };
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a'); a.href = url; a.download = `${projectName}_dependencies.json`; a.click();
      URL.revokeObjectURL(url);
    }
  }, [rawNodes, rawEdges, projectName, dims]);

  return (
    <div className="h-full flex flex-col">
      {/* 工具栏 */}
      <div className="flex items-center gap-3 px-4 py-2 border-b border-gray-700/30 bg-godot-dark/50 flex-shrink-0">
        {/* 搜索 */}
        <div className="relative flex-1 max-w-xs">
          <svg className="absolute left-2 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          <input
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="搜索组件..."
            className="w-full pl-7 pr-3 py-1.5 bg-godot-darker rounded-md text-xs text-gray-300 placeholder-gray-600 border border-gray-700/50 focus:border-godot-blue/50 focus:outline-none"
          />
        </div>

        {/* 类型筛选 */}
        <div className="flex items-center gap-1">
          {NODE_TYPES.map(t => (
            <button
              key={t.key}
              onClick={() => toggleType(t.key)}
              className={`px-2 py-1 text-[10px] rounded-md border transition-colors ${
                activeTypes.has(t.key)
                  ? 'border-gray-600 text-white'
                  : 'border-transparent text-gray-600 opacity-40'
              }`}
              style={activeTypes.has(t.key) ? { borderColor: t.color + '60', backgroundColor: t.color + '15' } : {}}
            >
              <span className="inline-block w-2 h-2 rounded-full mr-1" style={{ backgroundColor: t.color }} />
              {t.label}
            </button>
          ))}
        </div>

        <div className="flex-1" />

        {/* 缩放 */}
        <div className="flex items-center gap-0.5 bg-godot-darker rounded-lg p-0.5">
          <button onClick={() => handleZoomBtn('out')} className="p-1.5 text-gray-400 hover:text-white rounded" title="缩小">
            <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 12H4" /></svg>
          </button>
          <span className="text-[10px] text-gray-500 px-1 min-w-[32px] text-center">{Math.round(zoom * 100)}%</span>
          <button onClick={() => handleZoomBtn('in')} className="p-1.5 text-gray-400 hover:text-white rounded" title="放大">
            <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" /></svg>
          </button>
          <button onClick={() => handleZoomBtn('fit')} className="p-1.5 text-gray-400 hover:text-white rounded" title="适应屏幕">
            <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 8V4m0 0h4M4 4l5 5m11-1V4m0 0h-4m4 0l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5l-5-5m5 5v-4m0 4h-4" /></svg>
          </button>
        </div>

        {/* 导出 */}
        <div className="relative group">
          <button className="px-2.5 py-1.5 text-xs text-gray-300 hover:text-white bg-godot-darker hover:bg-godot-gray rounded-lg transition-colors flex items-center gap-1">
            <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" /></svg>
            导出
          </button>
          <div className="absolute right-0 top-full mt-1 w-28 bg-godot-darker border border-gray-700 rounded-lg shadow-xl opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all z-30">
            <button onClick={() => handleExport('png')} className="w-full px-3 py-2 text-xs text-gray-300 hover:text-white hover:bg-godot-gray/50 text-left rounded-t-lg">PNG</button>
            <button onClick={() => handleExport('svg')} className="w-full px-3 py-2 text-xs text-gray-300 hover:text-white hover:bg-godot-gray/50 text-left">SVG</button>
            <button onClick={() => handleExport('json')} className="w-full px-3 py-2 text-xs text-gray-300 hover:text-white hover:bg-godot-gray/50 text-left rounded-b-lg">JSON</button>
          </div>
        </div>
      </div>

      {/* SVG 画布 */}
      <div ref={containerRef} className="flex-1 overflow-hidden relative" style={{ minHeight: 0 }}>
        <svg
          ref={svgRef}
          width={dims.w} height={dims.h}
          className="w-full h-full"
          style={{
            cursor: isPanning ? 'grabbing' : 'default',
            background: 'radial-gradient(circle at 50% 50%, #252830 0%, #1a1d24 100%)',
          }}
          onWheel={handleWheel}
          onMouseDown={handleMouseDown}
          onMouseMove={handleMouseMove}
          onMouseUp={handleMouseUp}
          onMouseLeave={() => { handleMouseUp(); setHoveredEdge(null); setHoveredNode(null); }}
        >
          <defs>
            {/* 箭头 */}
            <marker id="dep-arrow" markerWidth="10" markerHeight="8" refX="10" refY="4" orient="auto">
              <polygon points="0 0, 10 4, 0 8" fill="#5a5a5a" opacity="0.7" />
            </marker>
            {/* 发光效果 */}
            <filter id="glow">
              <feGaussianBlur stdDeviation="3" result="blur" />
              <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
            {/* 卡片阴影 */}
            <filter id="card-shadow">
              <feDropShadow dx="0" dy="2" stdDeviation="3" floodColor="#000" floodOpacity="0.5" />
            </filter>
          </defs>

          <g transform={`translate(${pan.x},${pan.y}) scale(${zoom})`}>
            {/* 连线 */}
            {rawEdges.map((edge, i) => {
              const sPos = nodePositions.get(edge.data.source);
              const tPos = nodePositions.get(edge.data.target);
              if (!sPos || !tPos) return null;
              if (!visibleNodeIds.has(edge.data.source) && !visibleNodeIds.has(edge.data.target)) return null;

              const etype = EDGE_TYPES[edge.data.edgeType] || { label: edge.data.edgeType, color: '#5a5a5a' };
              const sx = sPos.x + CARD_W / 2;
              const sy = sPos.y;
              const tx = tPos.x - CARD_W / 2;
              const ty = tPos.y;
              const path = bezierPath(sx, sy, tx, ty);

              const isDimmed = selectedNode && !connectedIds.has(edge.data.source) && !connectedIds.has(edge.data.target);

              return (
                <g key={i} opacity={isDimmed ? 0.08 : 1}>
                  {/* 隐形宽线（增大 hover 区域） */}
                  <path d={path} fill="none" stroke="transparent" strokeWidth={14}
                    onMouseEnter={(e) => {
                      const srcName = nodeMap.get(edge.data.source)?.label?.split(':').pop() || edge.data.source.split(':').pop();
                      const tgtName = nodeMap.get(edge.data.target)?.label?.split(':').pop() || edge.data.target.split(':').pop();
                      setHoveredEdge({ x: e.clientX, y: e.clientY, label: `${srcName} → ${tgtName}\n类型: ${etype.label}` });
                    }}
                    onMouseLeave={() => setHoveredEdge(null)}
                    style={{ cursor: 'pointer' }}
                  />
                  {/* 可见曲线 */}
                  <path d={path} fill="none" stroke={etype.color} strokeWidth={2}
                    strokeDasharray={etype.dash} opacity={0.6}
                    markerEnd="url(#dep-arrow)"
                    style={{ pointerEvents: 'none' }}
                  />
                  {/* 选中高亮 */}
                  {selectedNode && connectedIds.has(edge.data.source) && connectedIds.has(edge.data.target) && (
                    <path d={path} fill="none" stroke={etype.color} strokeWidth={2.5}
                      opacity={0.9} filter="url(#glow)"
                      style={{ pointerEvents: 'none' }}
                    />
                  )}
                </g>
              );
            })}

            {/* 节点卡片 */}
            {layout.map(node => {
              const pos = nodePositions.get(node.id);
              if (!pos) return null;
              return (
                <g key={node.id} transform={`translate(${pos.x - node.x}, ${pos.y - node.y})`}>
                  <NodeCard
                    node={node}
                    isSelected={selectedNode?.id === node.id}
                    isHighlighted={selectedNode ? connectedIds.has(node.id) : false}
                    isDimmed={selectedNode ? !connectedIds.has(node.id) && node.id !== selectedNode.id : false}
                    onClick={() => setSelectedNode(selectedNode?.id === node.id ? null : node)}
                    onDragStart={(e) => handleNodeDragStart(node.id, e)}
                  />
                </g>
              );
            })}
          </g>
        </svg>

        {/* Hover 提示 */}
        {hoveredEdge && (
          <div className="fixed z-50 bg-godot-dark border border-gray-600 rounded-lg px-3 py-2 text-xs text-gray-300 pointer-events-none shadow-xl" style={{ left: hoveredEdge.x + 12, top: hoveredEdge.y - 10 }}>
            {hoveredEdge.label.split('\n').map((l, i) => <div key={i}>{l}</div>)}
          </div>
        )}

        {/* 详情面板 */}
        {selectedNode && (
          <div className="absolute right-3 top-3 w-56 bg-godot-dark/95 border border-gray-700/50 rounded-xl p-4 shadow-2xl z-20 backdrop-blur-sm">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <span className="w-3 h-3 rounded-full" style={{ backgroundColor: NODE_COLOR_MAP[selectedNode.nodeType] }} />
                <span className="text-sm font-medium text-white truncate">{selectedNode.label}</span>
              </div>
              <button onClick={() => setSelectedNode(null)} className="text-gray-500 hover:text-white p-0.5">
                <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
              </button>
            </div>

            <div className="space-y-2 text-xs">
              <div><span className="text-gray-500">类型</span><div className="text-gray-300">{NODE_TYPES.find(t => t.key === selectedNode.nodeType)?.label}</div></div>
              {selectedNode.data.path && <div><span className="text-gray-500">路径</span><div className="text-gray-300 break-all">{selectedNode.data.path}</div></div>}
              {selectedNode.data.extends && <div><span className="text-gray-500">继承</span><div className="text-gray-300">{selectedNode.data.extends}</div></div>}
              {selectedNode.data.funcs !== undefined && <div><span className="text-gray-500">函数数</span><div className="text-gray-300">{selectedNode.data.funcs}</div></div>}
            </div>

            {/* 关联连接 */}
            {(() => {
              const conns = rawEdges.filter(e => e.data.source === selectedNode.id || e.data.target === selectedNode.id);
              if (conns.length === 0) return null;
              return (
                <div className="mt-3 pt-3 border-t border-gray-700/50">
                  <div className="text-[10px] text-gray-500 mb-2">依赖关系 ({conns.length})</div>
                  <div className="space-y-1 max-h-40 overflow-y-auto">
                    {conns.map((e, i) => {
                      const other = e.data.source === selectedNode.id ? e.data.target : e.data.source;
                      const otherName = nodeMap.get(other)?.label || other.split(':').pop();
                      const isOut = e.data.source === selectedNode.id;
                      const etype = EDGE_TYPES[e.data.edgeType];
                      return (
                        <div key={i} className="flex items-center gap-1.5 text-[10px]">
                          <span className={isOut ? 'text-blue-400' : 'text-orange-400'}>{isOut ? '→' : '←'}</span>
                          <span className="w-1.5 h-1.5 rounded-full flex-shrink-0" style={{ backgroundColor: etype?.color || '#5a5a5a' }} />
                          <span className="text-gray-400 truncate">{otherName}</span>
                          <span className="text-gray-600 ml-auto flex-shrink-0">{etype?.label || e.data.edgeType}</span>
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })()}
          </div>
        )}

        {/* 图例 */}
        <div className="absolute bottom-3 left-3 bg-godot-dark/90 rounded-xl p-3 border border-gray-700/30 text-[10px] space-y-1.5 backdrop-blur-sm">
          <div className="text-gray-400 font-medium mb-1">图例</div>
          <div className="grid grid-cols-2 gap-x-4 gap-y-1">
            {Object.entries(EDGE_TYPES).filter(([k]) => ['extends', 'uses_script', 'references', 'instances'].includes(k)).map(([k, v]) => (
              <div key={k} className="flex items-center gap-1.5">
                <svg width="20" height="2"><line x1="0" y1="1" x2="20" y2="1" stroke={v.color} strokeWidth={2} strokeDasharray={v.dash || 'none'} /></svg>
                <span className="text-gray-500">{v.label}</span>
              </div>
            ))}
          </div>
        </div>

        {/* 空状态 */}
        {rawNodes.length === 0 && (
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="text-center text-gray-500">
              <svg className="w-12 h-12 mx-auto mb-3 text-gray-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" />
              </svg>
              <div className="text-sm">暂无依赖关系数据</div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
