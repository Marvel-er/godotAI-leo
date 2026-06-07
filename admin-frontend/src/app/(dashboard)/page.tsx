'use client';

import React, { useEffect, useState, useRef } from 'react';
import { fetchDashboard, fetchUserModels, DashboardStats, RecentUser, UserModelConfig } from '@/lib/api';

const statCards = [
  { key: 'user_count', label: '总用户数', icon: '👥', color: 'border-blue-500' },
  { key: 'online_user_count', label: '在线用户', icon: '🟢', color: 'border-green-500' },
  { key: 'new_user_today', label: '今日新增', icon: '🆕', color: 'border-orange-500' },
  { key: 'conversation_count', label: '对话总数', icon: '💬', color: 'border-purple-500' },
  { key: 'message_count', label: '消息总数', icon: '📝', color: 'border-yellow-500' },
  { key: 'model_count', label: '模型配置', icon: '🤖', color: 'border-cyan-500', clickable: true },
];

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [recentUsers, setRecentUsers] = useState<RecentUser[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showModels, setShowModels] = useState(false);
  const [userModels, setUserModels] = useState<UserModelConfig[]>([]);
  const [modelsLoading, setModelsLoading] = useState(false);
  const [expandedUsers, setExpandedUsers] = useState<Set<string>>(new Set());
  const pollRef = useRef<number | null>(null);

  const loadStats = async (isPolling = false) => {
    if (!isPolling) {
      setLoading(true);
    }
    setError('');
    try {
      const data = await fetchDashboard();
      setStats(data.stats);
      setRecentUsers(data.recent_users || []);
    } catch (err) {
      if (!isPolling) {
        setError(err instanceof Error ? err.message : '加载失败');
      }
    } finally {
      if (!isPolling) {
        setLoading(false);
      }
    }
  };

  const loadUserModels = async () => {
    setModelsLoading(true);
    try {
      const data = await fetchUserModels();
      setUserModels(data.user_models);
    } catch (err) {
      setError(err instanceof Error ? err.message : '加载模型配置失败');
    } finally {
      setModelsLoading(false);
    }
  };

  useEffect(() => {
    loadStats();
    // 每 5 秒轮询一次在线用户数据
    pollRef.current = window.setInterval(() => loadStats(true), 5000);
    return () => {
      if (pollRef.current) clearInterval(pollRef.current);
    };
  }, []);

  const handleModelClick = async () => {
    setShowModels(true);
    await loadUserModels();
  };

  const toggleUserExpand = (username: string) => {
    setExpandedUsers(prev => {
      const next = new Set(prev);
      if (next.has(username)) {
        next.delete(username);
      } else {
        next.add(username);
      }
      return next;
    });
  };

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-bold text-white">仪表盘</h1>
        <button
            onClick={() => loadStats(false)}
            disabled={loading}
            className="px-3 py-1.5 text-xs bg-godot-dark border border-gray-600 rounded-lg text-gray-400 hover:text-white hover:border-gray-500 transition-colors disabled:opacity-50"
          >
            {loading ? '刷新中...' : '🔄 刷新'}
          </button>
      </div>

      {error && (
        <div className="mb-4 bg-red-500/10 border border-red-500/30 rounded-lg px-4 py-3 text-sm text-red-400">
          {error}
          <button onClick={() => loadStats()} className="ml-3 underline hover:text-red-300">重试</button>
        </div>
      )}

      {loading && !stats ? (
        <div className="flex items-center justify-center h-64">
          <div className="w-8 h-8 border-2 border-godot-blue border-t-transparent rounded-full animate-spin" />
        </div>
      ) : stats ? (
        <>
          <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4 mb-8">
            {statCards.map(card => (
              <div
                key={card.key}
                className={`bg-godot-dark border-l-4 ${card.color} rounded-lg p-4 ${card.clickable ? 'cursor-pointer hover:scale-105 transition-transform' : ''}`}
                onClick={card.clickable ? handleModelClick : undefined}
              >
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-xl">{card.icon}</span>
                  <span className="text-xs text-gray-400">{card.label}</span>
                </div>
                <div className="text-2xl font-bold text-white">
                  {stats[card.key as keyof DashboardStats] ?? 0}
                </div>
              </div>
            ))}
          </div>

          {recentUsers.length > 0 && (
            <div className="bg-godot-dark rounded-lg border border-gray-700 p-4">
              <h2 className="text-sm font-semibold text-gray-300 mb-3">最近注册的用户</h2>
              <div className="overflow-x-auto">
                <table className="admin-table">
                  <thead>
                    <tr>
                      <th>用户名</th>
                      <th>邮箱</th>
                      <th>角色</th>
                      <th>注册时间</th>
                    </tr>
                  </thead>
                  <tbody>
                    {recentUsers.map(user => (
                      <tr key={user.id}>
                        <td className="text-white text-sm">{user.username}</td>
                        <td className="text-gray-400 text-sm">{user.email || '-'}</td>
                        <td>
                          <span className={`px-2 py-0.5 text-xs rounded-full ${user.role === 'admin' ? 'bg-blue-500/20 text-blue-400' : 'bg-gray-500/20 text-gray-400'}`}>
                            {user.role === 'admin' ? '管理员' : '用户'}
                          </span>
                        </td>
                        <td className="text-gray-500 text-xs">
                          {user.created_at ? new Date(user.created_at).toLocaleDateString('zh-CN') : '-'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </>
      ) : null}

      {/* 模型配置弹窗 */}
      {showModels && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50" onClick={() => setShowModels(false)}>
          <div className="bg-godot-dark rounded-xl p-6 w-full max-w-2xl mx-4 border border-gray-700 max-h-[80vh] flex flex-col" onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-white">用户模型配置</h2>
              <button onClick={() => setShowModels(false)} className="text-gray-400 hover:text-white text-xl">✕</button>
            </div>
            <div className="overflow-y-auto flex-1">
              {modelsLoading ? (
                <div className="flex items-center justify-center h-32">
                  <div className="w-6 h-6 border-2 border-godot-blue border-t-transparent rounded-full animate-spin" />
                </div>
              ) : userModels.length === 0 ? (
                <p className="text-gray-500 text-center py-8">暂无用户模型配置</p>
              ) : (
                <div className="space-y-2">
                  {userModels.map(user => (
                    <div key={user.username} className="border border-gray-700 rounded-lg overflow-hidden">
                      <button
                        onClick={() => toggleUserExpand(user.username)}
                        className="w-full flex items-center justify-between px-4 py-3 bg-godot-darker hover:bg-gray-700/50 transition-colors text-left"
                      >
                        <span className="text-white text-sm font-medium">{user.username}</span>
                        <span className="text-xs text-gray-400">
                          {user.models.length} 个模型
                          <span className={`ml-2 transition-transform ${expandedUsers.has(user.username) ? 'rotate-90' : ''}`}></span>
                        </span>
                      </button>
                      {expandedUsers.has(user.username) && (
                        <div className="bg-godot-darker/50 divide-y divide-gray-700/50">
                          {user.models.map((model, idx) => (
                            <div key={idx} className="flex items-center justify-between px-4 py-2.5 text-sm">
                              <div>
                                <span className="text-white">{model.model_name}</span>
                                <span className="text-gray-500 text-xs ml-2">{model.provider}</span>
                              </div>
                              <span className={`px-2 py-0.5 text-xs rounded-full ${model.is_active ? 'bg-green-500/20 text-green-400' : 'bg-gray-500/20 text-gray-400'}`}>
                                {model.is_active ? '启用' : '禁用'}
                              </span>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
