'use client';

import React, { useState, useEffect, useCallback, useRef } from 'react';
import {
  fetchProjectGraph,
  ProjectGraphData,
  ProjectSummary,
  SceneTreeItem,
  SceneTreeNode,
} from '@/lib/projects';
import DependencyGraph from '@/components/DependencyGraph';

interface ProjectGraphProps {
  isOpen: boolean;
  onClose: () => void;
  projectId: string;
  projectName: string;
}

type GraphType = 'overview' | 'scene_tree' | 'dependencies' | 'signals';

// ============ 图标组件 ============
function StatIcon({ type }: { type: string }) {
  const s = 'w-5 h-5';
  switch (type) {
    case 'scenes': return <svg className={s} fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" /></svg>;
    case 'scripts': return <svg className={s} fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" /></svg>;
    case 'nodes': return <svg className={s} fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 5a1 1 0 011-1h14a1 1 0 011 1v2a1 1 0 01-1 1H5a1 1 0 01-1-1V5zM4 13a1 1 0 011-1h6a1 1 0 011 1v6a1 1 0 01-1 1H5a1 1 0 01-1-1v-6z" /></svg>;
    case 'funcs': return <svg className={s} fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 9l3 3-3 3m5 0h3M5 20h14a2 2 0 002-2V6a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" /></svg>;
    case 'vars': return <svg className={s} fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A2 2 0 013 12V7a4 4 0 014-4z" /></svg>;
    case 'signals': return <svg className={s} fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>;
    default: return <svg className={s} fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>;
  }
}

// ============ 概览卡片视图 ============
function OverviewView({ summary, stats }: { summary?: ProjectSummary; stats: ProjectGraphData['stats'] }) {
  const s = summary;
  const cards = [
    { label: '场景文件', value: stats.scenes, type: 'scenes', color: 'text-[#e8a838]' },
    { label: '脚本文件', value: stats.scripts, type: 'scripts', color: 'text-[#6cc070]' },
    { label: '节点总数', value: s?.totalNodes || 0, type: 'nodes', color: 'text-[#478cbf]' },
    { label: '函数总数', value: s?.totalFunctions || 0, type: 'funcs', color: 'text-purple-400' },
    { label: '变量总数', value: s?.totalVariables || 0, type: 'vars', color: 'text-cyan-400' },
    { label: '信号总数', value: s?.totalSignals || 0, type: 'signals', color: 'text-[#e05c73]' },
  ];

  const maxComplexity = Math.max(...(s?.topScripts || []).map(t => t.complexity || 1), 1);

  return (
    <div className="h-full overflow-y-auto p-6 space-y-6">
      <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
        {cards.map(c => (
          <div key={c.type} className="bg-godot-darker/80 rounded-xl p-4 border border-gray-700/30 hover:border-gray-600/50 transition-colors">
            <div className="flex items-center gap-3">
              <div className={`p-2 rounded-lg bg-godot-gray/50 ${c.color}`}><StatIcon type={c.type} /></div>
              <div>
                <div className="text-2xl font-bold text-white">{c.value}</div>
                <div className="text-xs text-gray-400">{c.label}</div>
              </div>
            </div>
          </div>
        ))}
      </div>
      {s && (
        <div className="bg-godot-darker/80 rounded-xl p-4 border border-gray-700/30">
          <div className="text-sm font-medium text-white mb-3">项目信息</div>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs">
            <div><span className="text-gray-500">引擎版本</span><div className="text-gray-300 mt-1">{s.engineVersion}</div></div>
            <div><span className="text-gray-500">平均复杂度</span><div className="text-gray-300 mt-1">{s.avgComplexity}</div></div>
            <div><span className="text-gray-500">资源文件</span><div className="text-gray-300 mt-1">{s.fileTypes.resources}</div></div>
            <div><span className="text-gray-500">总连接数</span><div className="text-gray-300 mt-1">{stats.edges}</div></div>
          </div>
        </div>
      )}
      {s && s.topScripts.length > 0 && (
        <div className="bg-godot-darker/80 rounded-xl p-4 border border-gray-700/30">
          <div className="text-sm font-medium text-white mb-3">脚本复杂度排行</div>
          <div className="space-y-2">
            {s.topScripts.map((script, i) => (
              <div key={i} className="flex items-center gap-3">
                <span className="text-xs text-gray-500 w-5 text-right">{i + 1}.</span>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-xs text-gray-300 truncate">{script.name}</span>
                    <span className="text-xs text-gray-500 ml-2">{script.functions} fn / {script.complexity}</span>
                  </div>
                  <div className="h-1.5 bg-godot-gray rounded-full overflow-hidden">
                    <div className="h-full rounded-full transition-all duration-500" style={{
                      width: `${(script.complexity / maxComplexity) * 100}%`,
                      backgroundColor: script.complexity > maxComplexity * 0.7 ? '#e05c73' : script.complexity > maxComplexity * 0.4 ? '#e8a838' : '#6cc070',
                    }} />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
      {s && (
        <div className="bg-godot-darker/80 rounded-xl p-4 border border-gray-700/30">
          <div className="text-sm font-medium text-white mb-3">文件类型分布</div>
          <div className="flex items-end gap-6 h-32 justify-center">
            {[
              { label: '场景', value: s.fileTypes.scenes, color: '#e8a838' },
              { label: '脚本', value: s.fileTypes.scripts, color: '#6cc070' },
              { label: '资源', value: s.fileTypes.resources, color: '#478cbf' },
            ].map(item => {
              const maxVal = Math.max(s.fileTypes.scenes, s.fileTypes.scripts, s.fileTypes.resources, 1);
              const h = (item.value / maxVal) * 100;
              return (
                <div key={item.label} className="flex flex-col items-center gap-1">
                  <span className="text-xs text-gray-400">{item.value}</span>
                  <div className="w-12 rounded-t-md" style={{ height: `${Math.max(h, 4)}%`, backgroundColor: item.color, opacity: 0.8 }} />
                  <span className="text-xs text-gray-500">{item.label}</span>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

// ============ 场景树视图 ============
function hasDescendantMatch(node: SceneTreeNode, term: string): boolean {
  const lower = term.toLowerCase();
  if (node.name.toLowerCase().includes(lower) || node.type.toLowerCase().includes(lower)) return true;
  return node.children.some(c => hasDescendantMatch(c, term));
}

function TreeNode({ node, depth, searchTerm, expanded, onToggle }: {
  node: SceneTreeNode; depth: number; searchTerm: string;
  expanded: Set<string>; onToggle: (id: string) => void;
}) {
  const hasChildren = node.children.length > 0;
  const isOpen = expanded.has(node.id);
  const matchesSearch = !searchTerm || node.name.toLowerCase().includes(searchTerm.toLowerCase()) || node.type.toLowerCase().includes(searchTerm.toLowerCase());
  const descendantMatch = !!searchTerm && hasDescendantMatch(node, searchTerm);
  if (searchTerm && !matchesSearch && !descendantMatch) return null;

  const typeColors: Record<string, string> = {
    Node2D: 'text-[#e8a838]', Node3D: 'text-[#e8a838]', Control: 'text-[#478cbf]',
    Sprite2D: 'text-[#6cc070]', CharacterBody2D: 'text-[#c77dba]', AnimationPlayer: 'text-[#e05c73]',
  };

  return (
    <div>
      <div
        className={`flex items-center gap-1 py-1 px-2 rounded-md hover:bg-godot-gray/30 cursor-pointer text-xs ${matchesSearch && searchTerm ? 'bg-godot-blue/10' : ''}`}
        style={{ paddingLeft: `${depth * 16 + 4}px` }}
        onClick={() => hasChildren && onToggle(node.id)}
      >
        {hasChildren ? (
          <svg className={`w-3 h-3 text-gray-500 transition-transform flex-shrink-0 ${isOpen ? 'rotate-90' : ''}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
          </svg>
        ) : <span className="w-3" />}
        {node.hasScript && <span className="w-1.5 h-1.5 rounded-full bg-[#6cc070] flex-shrink-0" />}
        <span className="text-gray-400 truncate max-w-[100px]">{node.name}</span>
        <span className={`text-gray-600 text-[10px] ml-1 ${typeColors[node.type] || 'text-gray-500'}`}>{node.type}</span>
        {hasChildren && <span className="text-gray-600 text-[10px] ml-auto">{node.childCount}</span>}
      </div>
      {isOpen && hasChildren && node.children.map(child => (
        <TreeNode key={child.id} node={child} depth={depth + 1} searchTerm={searchTerm} expanded={expanded} onToggle={onToggle} />
      ))}
    </div>
  );
}

function SceneTreeView({ treeItems, stats }: { treeItems?: SceneTreeItem[]; stats: ProjectGraphData['stats'] }) {
  const [search, setSearch] = useState('');
  const [expanded, setExpanded] = useState<Set<string>>(new Set());
  const [selectedScene, setSelectedScene] = useState<string | null>(null);

  useEffect(() => {
    if (treeItems) setExpanded(new Set(treeItems.map(t => t.sceneId)));
  }, [treeItems]);

  useEffect(() => {
    if (!search || !treeItems) return;
    const ids = new Set(expanded);
    const walk = (nodes: SceneTreeNode[]) => {
      for (const n of nodes) {
        if (hasDescendantMatch(n, search) && n.children.length > 0) ids.add(n.id);
        walk(n.children);
      }
    };
    for (const item of treeItems) { ids.add(item.sceneId); walk(item.children); }
    setExpanded(ids);
  }, [search, treeItems]);

  const toggleNode = useCallback((id: string) => {
    setExpanded(prev => { const next = new Set(prev); if (next.has(id)) next.delete(id); else next.add(id); return next; });
  }, []);

  const expandAll = useCallback(() => {
    if (!treeItems) return;
    const ids = new Set<string>();
    const walk = (nodes: SceneTreeNode[]) => { for (const n of nodes) { if (n.children.length > 0) ids.add(n.id); walk(n.children); } };
    for (const item of treeItems) { ids.add(item.sceneId); walk(item.children); }
    setExpanded(ids);
  }, [treeItems]);

  const collapseAll = useCallback(() => setExpanded(new Set()), []);

  if (!treeItems || treeItems.length === 0) {
    return <div className="h-full flex items-center justify-center text-gray-500 text-sm">暂无场景数据</div>;
  }
  const activeScene = treeItems.find(t => t.sceneId === selectedScene) || treeItems[0];

  return (
    <div className="h-full flex">
      <div className="w-56 border-r border-gray-700/30 flex flex-col flex-shrink-0">
        <div className="p-3 border-b border-gray-700/30">
          <div className="text-xs font-medium text-gray-400 mb-2">场景列表 ({treeItems.length})</div>
          <div className="space-y-1">
            {treeItems.map(item => (
              <button key={item.sceneId} onClick={() => setSelectedScene(item.sceneId)}
                className={`w-full text-left px-2 py-1.5 rounded-md text-xs transition-colors ${selectedScene === item.sceneId ? 'bg-godot-blue/20 text-godot-blue' : 'text-gray-400 hover:text-gray-200 hover:bg-godot-gray/30'}`}>
                <div className="truncate">{item.sceneName}</div>
                <div className="text-[10px] text-gray-600 truncate">{item.filePath?.split('/').pop()}</div>
              </button>
            ))}
          </div>
        </div>
        <div className="p-3 text-xs text-gray-600 space-y-1">
          <div>{stats.scenes} 场景 / {stats.scripts} 脚本</div>
          <div>{stats.nodes} 节点 / {stats.edges} 连接</div>
        </div>
      </div>
      <div className="flex-1 flex flex-col min-w-0">
        <div className="flex items-center gap-2 p-3 border-b border-gray-700/30">
          <div className="relative flex-1">
            <svg className="absolute left-2 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
            <input value={search} onChange={e => setSearch(e.target.value)} placeholder="搜索节点..."
              className="w-full pl-7 pr-2 py-1.5 bg-godot-darker rounded-md text-xs text-gray-300 placeholder-gray-600 border border-gray-700/50 focus:border-godot-blue/50 focus:outline-none" />
          </div>
          <button onClick={expandAll} className="p-1.5 text-gray-500 hover:text-gray-300 rounded" title="全部展开">
            <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 8V4m0 0h4M4 4l5 5m11-1V4m0 0h-4m4 0l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5l-5-5m5 5v-4m0 4h-4" /></svg>
          </button>
          <button onClick={collapseAll} className="p-1.5 text-gray-500 hover:text-gray-300 rounded" title="全部折叠">
            <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 12H4" /></svg>
          </button>
        </div>
        <div className="flex-1 overflow-y-auto p-2">
          {activeScene && (
            <div>
              <div className="text-xs text-gray-500 mb-2 px-2">{activeScene.sceneName} - {activeScene.nodeCount} 节点, 根类型: {activeScene.rootType || 'N/A'}</div>
              {activeScene.children.map(child => (
                <TreeNode key={child.id} node={child} depth={0} searchTerm={search} expanded={expanded} onToggle={toggleNode} />
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

// ============ 主组件 ============
export default function ProjectGraph({ isOpen, onClose, projectId, projectName }: ProjectGraphProps) {
  const [activeTab, setActiveTab] = useState<GraphType>('overview');
  const [graphData, setGraphData] = useState<ProjectGraphData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [cache, setCache] = useState<Record<string, ProjectGraphData>>({});

  const loadGraph = useCallback(async (type: GraphType) => {
    if (cache[type]) { setGraphData(cache[type]); return; }
    setLoading(true);
    setError(null);
    try {
      const data = await fetchProjectGraph(projectId, type);
      setGraphData(data);
      setCache(prev => ({ ...prev, [type]: data }));
    } catch (e: any) { setError(e.message || '加载图谱失败'); }
    finally { setLoading(false); }
  }, [projectId, cache]);

  useEffect(() => {
    if (isOpen) loadGraph(activeTab);
    else setCache({});
  }, [isOpen, activeTab, loadGraph]);

  const handleExport = useCallback((format: 'png' | 'svg' | 'json') => {
    if (!graphData) return;
    const blob = new Blob([JSON.stringify(graphData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a'); a.href = url; a.download = `${projectName}_${activeTab}_graph.json`; a.click();
    URL.revokeObjectURL(url);
  }, [graphData, projectName, activeTab]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50" onClick={e => e.target === e.currentTarget && onClose()}>
      <div className="bg-godot-dark rounded-2xl w-full max-w-7xl mx-4 h-[88vh] flex flex-col border border-gray-700/50 overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between px-5 py-3 border-b border-gray-700/50 flex-shrink-0">
          <div className="flex items-center gap-3">
            <svg className="w-5 h-5 text-godot-blue" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 5a1 1 0 011-1h14a1 1 0 011 1v2a1 1 0 01-1 1H5a1 1 0 01-1-1V5zM4 13a1 1 0 011-1h6a1 1 0 011 1v6a1 1 0 01-1 1H5a1 1 0 01-1-1v-6zM16 13a1 1 0 011-1h2a1 1 0 011 1v6a1 1 0 01-1 1h-2a1 1 0 01-1-1v-6z" /></svg>
            <h2 className="text-lg font-semibold text-white">项目图谱</h2>
            <span className="text-sm text-gray-400">- {projectName}</span>
            {graphData && <span className="text-xs text-gray-500 bg-godot-darker px-2 py-0.5 rounded">{graphData.stats.scenes} 场景 / {graphData.stats.scripts} 脚本</span>}
          </div>
          <div className="flex items-center gap-2">
            <div className="relative group">
              <button className="px-3 py-1.5 text-xs text-gray-300 hover:text-white bg-godot-darker hover:bg-godot-gray rounded-lg transition-colors flex items-center gap-1">
                <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" /></svg>
                导出
              </button>
              <div className="absolute right-0 top-full mt-1 w-32 bg-godot-darker border border-gray-700 rounded-lg shadow-xl opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all z-10">
                <button onClick={() => handleExport('json')} className="w-full px-3 py-2 text-xs text-gray-300 hover:text-white hover:bg-godot-gray/50 text-left rounded-lg">导出 JSON</button>
              </div>
            </div>
            <button onClick={onClose} className="p-1.5 hover:bg-godot-gray rounded-lg transition-colors">
              <svg className="w-5 h-5 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
            </button>
          </div>
        </div>

        {/* Tabs */}
        <div className="flex items-center gap-1 px-5 py-2 border-b border-gray-700/30 flex-shrink-0">
          {([
            { key: 'overview' as GraphType, label: '项目概览' },
            { key: 'scene_tree' as GraphType, label: '场景树' },
            { key: 'dependencies' as GraphType, label: '依赖关系' },
            { key: 'signals' as GraphType, label: '信号流' },
          ]).map(tab => (
            <button key={tab.key} onClick={() => setActiveTab(tab.key)}
              className={`px-4 py-1.5 text-sm rounded-lg transition-colors ${activeTab === tab.key ? 'bg-godot-blue/20 text-godot-blue border border-godot-blue/30' : 'text-gray-400 hover:text-gray-200 hover:bg-godot-darker'}`}
            >{tab.label}</button>
          ))}
        </div>

        {/* Content */}
        <div className="flex-1 min-h-0 relative">
          {loading ? (
            <div className="absolute inset-0 flex items-center justify-center bg-godot-dark/80 z-10">
              <div className="flex items-center gap-3 text-gray-400">
                <div className="w-5 h-5 border-2 border-godot-blue/30 border-t-godot-blue rounded-full animate-spin" />
                <span className="text-sm">加载中...</span>
              </div>
            </div>
          ) : error ? (
            <div className="absolute inset-0 flex items-center justify-center z-10">
              <div className="bg-red-900/80 text-red-300 px-4 py-2 rounded-lg text-sm">{error}</div>
            </div>
          ) : activeTab === 'overview' ? (
            <OverviewView summary={graphData?.summary} stats={graphData?.stats || { scenes: 0, scripts: 0, nodes: 0, edges: 0 }} />
          ) : activeTab === 'scene_tree' ? (
            <SceneTreeView treeItems={graphData?.tree} stats={graphData?.stats || { scenes: 0, scripts: 0, nodes: 0, edges: 0 }} />
          ) : activeTab === 'dependencies' ? (
            <DependencyGraph
              nodes={graphData?.elements?.nodes || []}
              edges={graphData?.elements?.edges || []}
              projectName={projectName}
            />
          ) : (
            <DependencyGraph
              nodes={graphData?.elements?.nodes || []}
              edges={graphData?.elements?.edges || []}
              projectName={projectName}
            />
          )}
        </div>
      </div>
    </div>
  );
}
