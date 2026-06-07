'use client';

import React, { useState, useEffect, useMemo } from 'react';
import { ZapIcon, ChevronDownIcon } from './Icons';
import { API_BASE } from '@/lib/api';
import { getToken } from '@/lib/auth';

interface ModelTokenData {
  name: string;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  requests: number;
}

interface DailyTokenStats {
  date: string;
  models: Record<string, ModelTokenData>;
  total_tokens: number;
  total_requests: number;
}

interface TokenUsagePanelProps {
  isOpen: boolean;
  onClose: () => void;
}

export default function TokenUsagePanel({ isOpen, onClose }: TokenUsagePanelProps) {
  const [stats, setStats] = useState<DailyTokenStats[]>([]);
  const [loading, setLoading] = useState(false);
  const [expandedDates, setExpandedDates] = useState<Set<string>>(new Set());
  const [viewMode, setViewMode] = useState<'list' | 'chart'>('chart');

  useEffect(() => {
    if (isOpen) {
      fetchTokenUsage();
      setViewMode('chart');
    }
  }, [isOpen]);

  const fetchTokenUsage = async () => {
    setLoading(true);
    try {
      const token = getToken();
      const res = await fetch(`${API_BASE}/chat/token-usage`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!res.ok) {
        throw new Error(`HTTP ${res.status}: ${res.statusText}`);
      }
      const data = await res.json();
      setStats(data.stats || []);
    } catch (error) {
      console.error('获取Token使用统计失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const toggleDate = (date: string) => {
    setExpandedDates(prev => {
      const next = new Set(prev);
      if (next.has(date)) {
        next.delete(date);
      } else {
        next.add(date);
      }
      return next;
    });
  };

  const formatNumber = (num: number): string => {
    if (num >= 1000000) {
      return (num / 1000000).toFixed(2) + 'M';
    } else if (num >= 1000) {
      return (num / 1000).toFixed(1) + 'K';
    }
    return num.toLocaleString();
  };

  const isLocalModel = (modelName: string): boolean => {
    const localIndicators = ['local', 'localhost', 'ollama', '127.0.0.1', '0.0.0.0'];
    return localIndicators.some(indicator => modelName.toLowerCase().includes(indicator));
  };

  const overallSummary = useMemo(() => {
    let totalTokens = 0;
    let totalRequests = 0;
    const modelStats: Record<string, { input: number; output: number; total: number; requests: number }> = {};
    for (const day of stats) {
      totalTokens += day.total_tokens;
      totalRequests += day.total_requests;
      for (const [modelName, modelData] of Object.entries(day.models)) {
        if (!modelStats[modelName]) {
          modelStats[modelName] = { input: 0, output: 0, total: 0, requests: 0 };
        }
        modelStats[modelName].input += modelData.input_tokens;
        modelStats[modelName].output += modelData.output_tokens;
        modelStats[modelName].total += modelData.total_tokens;
        modelStats[modelName].requests += modelData.requests || 0;
      }
    }
    return { totalTokens, totalRequests, modelStats };
  }, [stats]);

  const chartData = useMemo(() => {
    const reversed = [...stats].reverse();
    const maxTokens = Math.max(...reversed.map(d => d.total_tokens), 1);
    // 当只有 1 天数据时，限制柱子最大高度为 60%，避免占满整个图表
    const heightLimit = reversed.length <= 1 ? 60 : 100;
    return reversed.map(d => ({
      date: d.date,
      tokens: d.total_tokens,
      requests: d.total_requests,
      height: (d.total_tokens / maxTokens) * heightLimit
    }));
  }, [stats]);

  const renderSummaryCards = () => (
    <div className="grid grid-cols-3 gap-3 mb-4">
      <div className="bg-godot-darker rounded-xl border border-gray-700/50 p-3">
        <div className="text-[11px] text-gray-500 mb-1">总请求次数</div>
        <div className="text-xl font-bold text-white">{overallSummary.totalRequests}</div>
      </div>
      <div className="bg-godot-darker rounded-xl border border-gray-700/50 p-3">
        <div className="text-[11px] text-gray-500 mb-1">总消耗 Token</div>
        <div className="text-xl font-bold text-godot-blue">{formatNumber(overallSummary.totalTokens)}</div>
      </div>
      <div className="bg-godot-darker rounded-xl border border-gray-700/50 p-3">
        <div className="text-[11px] text-gray-500 mb-1">涉及模型</div>
        <div className="text-xl font-bold text-white">{Object.keys(overallSummary.modelStats).length}</div>
      </div>
    </div>
  );

  const renderChart = () => {
    if (chartData.length === 0) return null;

    const CHART_HEIGHT = 120;
    const Y_TICKS = 4;

    // Calculate y-axis max value (round up to nice number)
    const maxVal = Math.max(...chartData.map(d => d.tokens), 1);
    const yMax = maxVal * 1.15; // 15% headroom

    // Generate y-axis ticks
    const yTicks = Array.from({ length: Y_TICKS }, (_, i) => {
      const val = (yMax / (Y_TICKS - 1)) * i;
      return formatNumber(Math.round(val));
    });

    return (
      <div className="bg-godot-darker rounded-xl border border-gray-700/50 p-4 mb-4">
        <div className="flex items-center justify-between mb-3">
          <span className="text-sm font-medium text-gray-300">每日消耗趋势</span>
          <span className="text-xs text-gray-500">{chartData.length} 天数据</span>
        </div>

        <div className="flex gap-2">
          {/* Y-axis labels */}
          <div className="flex flex-col justify-between" style={{ height: CHART_HEIGHT }}>
            {[...yTicks].reverse().map((tick, i) => (
              <span key={i} className="text-[10px] text-gray-600 w-10 text-right leading-none">
                {tick}
              </span>
            ))}
          </div>

          {/* Chart area */}
          <div className="flex-1 relative">
            {/* Grid lines */}
            <div className="absolute inset-0 flex flex-col justify-between" style={{ height: CHART_HEIGHT }}>
              {yTicks.map((_, i) => (
                <div key={i} className="border-b border-gray-800/50 w-full" />
              ))}
            </div>

            {/* Bars */}
            <div className="absolute inset-0 flex items-end justify-around gap-1" style={{ height: CHART_HEIGHT, paddingTop: 0, paddingBottom: 16 }}>
              {chartData.map((bar, i) => (
                <div key={bar.date} className="flex-1 flex flex-col items-center justify-end h-full">
                  <div className="flex flex-col items-center" style={{ height: '100%' }}>
                    {/* Request count above bar */}
                    <span className="text-[10px] text-gray-500 mb-1 whitespace-nowrap leading-none">
                      {bar.requests} 次
                    </span>
                    {/* Bar */}
                    <div
                      className="w-full max-w-[48px] bg-gradient-to-t from-godot-blue/70 to-amber-500/80 rounded-t-sm hover:opacity-80 transition-opacity cursor-pointer flex-shrink-0"
                      style={{ height: `${Math.max(bar.height, 4)}%` }}
                      title={`${bar.date}: ${formatNumber(bar.tokens)} tokens, ${bar.requests} 次请求`}
                    />
                    {/* Date label below */}
                    <span className="text-[10px] text-gray-500 mt-1 truncate w-full text-center leading-none font-medium">
                      {bar.date.slice(5)}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    );
  };

  const renderModelBreakdown = () => {
    if (Object.keys(overallSummary.modelStats).length === 0) return null;
    return (
      <div className="bg-godot-darker rounded-xl border border-gray-700/50 p-4 mb-4">
        <div className="text-sm font-medium text-gray-300 mb-3">按模型分类</div>
        <div className="space-y-2">
          {Object.entries(overallSummary.modelStats)
            .sort(([, a], [, b]) => b.total - a.total)
            .map(([modelName, data]) => (
              <div key={modelName} className="flex items-center justify-between px-3 py-2 bg-godot-gray/30 rounded-lg">
                <div className="flex items-center gap-2 min-w-0">
                  {isLocalModel(modelName) ? (
                    <span className="px-1.5 py-0.5 text-[10px] rounded bg-green-500/20 text-green-400 flex-shrink-0">
                      本地
                    </span>
                  ) : (
                    <span className="w-2 h-2 rounded-full bg-godot-blue flex-shrink-0" />
                  )}
                  <span className="text-sm text-gray-300 truncate">{modelName}</span>
                </div>
                <div className="flex items-center gap-4 flex-shrink-0">
                  <span className="text-xs text-gray-500">{data.requests} 次</span>
                  <span className="text-sm font-semibold text-godot-blue">
                    {isLocalModel(modelName) ? '免费' : formatNumber(data.total)}
                  </span>
                </div>
              </div>
            ))}
        </div>
      </div>
    );
  };

  const renderListView = () => (
    <div className="space-y-3">
      {stats.map(day => (
        <div key={day.date} className="bg-godot-darker rounded-xl border border-gray-700/50 overflow-hidden">
          <button
            onClick={() => toggleDate(day.date)}
            className="w-full flex items-center justify-between px-4 py-3 hover:bg-godot-gray/50 transition-colors"
          >
            <div className="flex items-center gap-3">
              <span className="text-sm font-medium text-white">{day.date}</span>
              <span className="px-2 py-0.5 text-xs rounded-full bg-godot-blue/20 text-godot-blue">
                {day.total_requests} 次请求
              </span>
            </div>
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2">
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-3.5 h-3.5 text-godot-blue">
                  <path d="M22 12h-4l-3 9L9 3l-3 9H2"></path>
                </svg>
                <span className="text-sm font-semibold text-godot-blue">
                  {isLocalModel(Object.keys(day.models)[0] || '') ? '不消耗Token' : formatNumber(day.total_tokens)}
                </span>
              </div>
              <ChevronDownIcon className={`w-4 h-4 text-gray-400 transition-transform ${expandedDates.has(day.date) ? 'rotate-180' : ''}`} />
            </div>
          </button>

          {expandedDates.has(day.date) && (
            <div className="border-t border-gray-700/50">
              {Object.entries(day.models).map(([modelName, modelData]) => (
                <div key={modelName} className="px-4 py-3 border-b border-gray-700/30 last:border-b-0">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-300">{modelName}</span>
                    {isLocalModel(modelName) && (
                      <span className="px-2 py-0.5 text-xs rounded bg-green-500/20 text-green-400">
                        本地模型
                      </span>
                    )}
                  </div>
                  <div className="grid grid-cols-3 gap-3">
                    <div className="bg-godot-gray/50 rounded-lg px-3 py-2">
                      <div className="text-xs text-gray-500">输入</div>
                      <div className="text-sm font-medium text-white">
                        {isLocalModel(modelName) ? '-' : formatNumber(modelData.input_tokens)}
                      </div>
                    </div>
                    <div className="bg-godot-gray/50 rounded-lg px-3 py-2">
                      <div className="text-xs text-gray-500">输出</div>
                      <div className="text-sm font-medium text-white">
                        {isLocalModel(modelName) ? '-' : formatNumber(modelData.output_tokens)}
                      </div>
                    </div>
                    <div className="bg-godot-gray/50 rounded-lg px-3 py-2">
                      <div className="text-xs text-gray-500">总计</div>
                      <div className="text-sm font-medium text-godot-blue">
                        {isLocalModel(modelName) ? '不消耗Token' : formatNumber(modelData.total_tokens)}
                      </div>
                    </div>
                  </div>
                  <div className="mt-2 w-full h-1.5 bg-godot-gray rounded-full overflow-hidden">
                    <div
                      className="h-full bg-godot-blue rounded-full transition-all"
                      style={{
                        width: overallSummary.totalTokens > 0
                          ? `${Math.min((modelData.total_tokens / overallSummary.totalTokens) * 100, 100)}%`
                          : '0%'
                      }}
                    />
                  </div>
                </div>
              ))}
              <div className="px-4 py-2.5 bg-godot-gray/20 flex items-center justify-between">
                <span className="text-xs text-gray-400">当日总计</span>
                <span className="text-xs font-semibold text-godot-blue">
                  {isLocalModel(Object.keys(day.models)[0] || '')
                    ? '本地模型不消耗Token'
                    : `${formatNumber(day.total_tokens)} tokens (${day.total_requests} 次请求)`
                  }
                </span>
              </div>
            </div>
          )}
        </div>
      ))}
    </div>
  );

  if (!isOpen) return null;

  return (
    <div
      className="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
      onClick={(e) => e.target === e.currentTarget && onClose()}
    >
      <div className="bg-godot-dark rounded-2xl w-full max-w-3xl mx-4 max-h-[80vh] flex flex-col">
        <div className="flex items-center justify-between p-4 border-b border-gray-700 flex-shrink-0">
          <div className="flex items-center gap-2">
            <ZapIcon className="w-5 h-5 text-godot-blue" />
            <h2 className="text-lg font-semibold text-white">Token消耗统计</h2>
          </div>
          <div className="flex items-center gap-2">
            <div className="flex bg-godot-darker rounded-lg p-0.5">
              <button
                onClick={() => setViewMode('chart')}
                className={`px-2.5 py-1 text-xs rounded-md transition-colors ${
                  viewMode === 'chart' ? 'bg-godot-blue text-white' : 'text-gray-400 hover:text-white'
                }`}
              >
                图表
              </button>
              <button
                onClick={() => setViewMode('list')}
                className={`px-2.5 py-1 text-xs rounded-md transition-colors ${
                  viewMode === 'list' ? 'bg-godot-blue text-white' : 'text-gray-400 hover:text-white'
                }`}
              >
                列表
              </button>
            </div>
            <button
              onClick={onClose}
              className="p-1 hover:bg-godot-gray rounded-lg transition-colors"
            >
              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5 text-gray-400">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </button>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-4">
          {loading ? (
            <div className="flex items-center justify-center py-12">
              <div className="text-gray-400">加载中...</div>
            </div>
          ) : stats.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-12 text-gray-500">
              <ZapIcon className="w-12 h-12 mb-3 opacity-30" />
              <p className="text-sm">暂无Token使用记录</p>
              <p className="text-xs mt-1">开始对话后将自动统计</p>
            </div>
          ) : (
            <div>
              {renderSummaryCards()}
              {viewMode === 'chart' ? (
                <>
                  {renderChart()}
                  {renderModelBreakdown()}
                  <div className="text-sm font-medium text-gray-300 mb-2">详细数据</div>
                  {renderListView()}
                </>
              ) : (
                renderListView()
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
