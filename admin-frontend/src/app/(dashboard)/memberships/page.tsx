'use client';

import React, { useEffect, useState, useCallback } from 'react';
import { fetchMemberships, deleteMembership, MembershipRecord } from '@/lib/api';

export default function MembershipsPage() {
  const [memberships, setMemberships] = useState<MembershipRecord[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filterActive, setFilterActive] = useState<string>('');
  const [search, setSearch] = useState('');
  const pageSize = 20;

  // Delete state
  const [deleteTarget, setDeleteTarget] = useState<MembershipRecord | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState('');
  const [toast, setToast] = useState('');
  const [deletingIds, setDeletingIds] = useState<Set<string>>(new Set());

  const loadMemberships = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const activeFilter = filterActive === '' ? undefined : filterActive === 'true';
      const data = await fetchMemberships(page, pageSize, activeFilter, search || undefined);
      setMemberships(data.memberships);
      setTotal(data.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : '加载失败');
    } finally {
      setLoading(false);
    }
  }, [page, filterActive, search]);

  useEffect(() => { loadMemberships(); }, [loadMemberships]);

  // Auto-hide toast
  useEffect(() => {
    if (toast) {
      const t = setTimeout(() => setToast(''), 3000);
      return () => clearTimeout(t);
    }
  }, [toast]);

  const handleDelete = async () => {
    if (!deleteTarget) return;
    setDeleting(true);
    setDeleteError('');
    try {
      await deleteMembership(deleteTarget.id);
      setDeletingIds(prev => new Set(prev).add(deleteTarget.id));
      setToast('会员记录已删除');

      // Animate removal then refresh
      setTimeout(() => {
        setDeletingIds(new Set());
        setDeleteTarget(null);
        loadMemberships();
      }, 350);
    } catch (err) {
      setDeleteError(err instanceof Error ? err.message : '删除失败，请重试');
    } finally {
      setDeleting(false);
    }
  };

  const totalPages = Math.ceil(total / pageSize);
  const now = new Date();

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-bold text-white">会员记录</h1>
        <div className="flex items-center gap-3">
          <input type="text" value={search} onChange={e => { setSearch(e.target.value); setPage(1); }}
            placeholder="搜索用户名或邀请码..."
            className="bg-godot-dark border border-gray-600 rounded-lg px-3 py-1.5 text-white text-sm w-56 focus:outline-none focus:border-godot-blue" />
          <select
            value={filterActive}
            onChange={e => { setFilterActive(e.target.value); setPage(1); }}
            className="bg-godot-dark border border-gray-600 rounded-lg px-3 py-1.5 text-white text-sm focus:outline-none focus:border-godot-blue"
          >
            <option value="">全部状态</option>
            <option value="true">有效会员</option>
            <option value="false">已过期</option>
          </select>
          <button onClick={loadMemberships} disabled={loading}
            className="px-3 py-1.5 text-xs bg-godot-dark border border-gray-600 rounded-lg text-gray-400 hover:text-white transition-colors disabled:opacity-50"
          >{loading ? '刷新中...' : '🔄 刷新'}</button>
        </div>
      </div>

      {/* Toast */}
      {toast && (
        <div className="fixed top-4 right-4 z-50 bg-green-500/90 text-white px-4 py-2.5 rounded-lg shadow-lg text-sm flex items-center gap-2 animate-[fadeIn_0.2s_ease-out]">
          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
          </svg>
          {toast}
        </div>
      )}

      {error && (
        <div className="mb-4 bg-red-500/10 border border-red-500/30 rounded-lg px-4 py-3 text-sm text-red-400">
          {error}
          <button onClick={loadMemberships} className="ml-3 underline hover:text-red-300">重试</button>
        </div>
      )}

      {loading && memberships.length === 0 ? (
        <div className="flex items-center justify-center h-64">
          <div className="w-8 h-8 border-2 border-godot-blue border-t-transparent rounded-full animate-spin" />
        </div>
      ) : (
        <>
          <div className="bg-godot-dark rounded-lg border border-gray-700 overflow-hidden overflow-x-auto">
            <table className="admin-table min-w-[1100px]">
              <thead>
                <tr>
                  <th className="w-14">头像</th>
                  <th>邀请码</th>
                  <th>用户</th>
                  <th>开始时间</th>
                  <th>结束时间</th>
                  <th>剩余天数</th>
                  <th>状态</th>
                  <th>注册时间</th>
                  <th className="text-right">操作</th>
                </tr>
              </thead>
              <tbody>
                {memberships.length === 0 ? (
                  <tr>
                    <td colSpan={9} className="text-center text-gray-500 py-8">暂无会员记录</td>
                  </tr>
                ) : memberships.map(m => {
                  const endDate = m.end_date ? new Date(m.end_date) : null;
                  const daysLeft = m.days_remaining ?? (endDate ? Math.ceil((endDate.getTime() - now.getTime()) / (1000 * 60 * 60 * 24)) : 0);
                  const isExpired = !m.is_active || (daysLeft <= 0);
                  const isExpiringSoon = !isExpired && daysLeft <= 7 && daysLeft > 0;
                  const isRemoving = deletingIds.has(m.id);

                  return (
                    <tr key={m.id} className={`transition-all duration-300 ${isRemoving ? 'opacity-0 -translate-x-4' : ''}`}>
                      <td>
                        <div className="w-10 h-10 shrink-0">
                          {m.avatar_url ? (
                            <img
                              src={`${(process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api').replace('/api', '')}${m.avatar_url}`}
                              alt={m.username}
                              className="w-10 h-10 rounded-full object-cover border border-gray-600"
                              onError={(e) => { (e.target as HTMLImageElement).style.display = 'none'; }}
                            />
                          ) : (
                            <div className="w-10 h-10 rounded-full bg-gray-700 flex items-center justify-center border border-gray-600">
                              <svg className="w-5 h-5 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                                  d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                              </svg>
                            </div>
                          )}
                        </div>
                      </td>
                      <td className="text-white font-mono text-sm">{m.invite_code_str}</td>
                      <td className="text-white text-sm">{m.username}</td>
                      <td className="text-gray-400 text-xs">
                        {m.start_date ? new Date(m.start_date).toLocaleDateString('zh-CN') : '-'}
                      </td>
                      <td className="text-gray-400 text-xs">
                        {endDate ? endDate.toLocaleDateString('zh-CN') : '-'}
                      </td>
                      <td>
                        <span className={`text-xs ${
                          isExpired ? 'text-red-400' : isExpiringSoon ? 'text-yellow-400' : 'text-green-400'
                        }`}>
                          {isExpired ? '已过期' : `${daysLeft} 天`}
                        </span>
                      </td>
                      <td>
                        <span className={`px-2 py-0.5 text-xs rounded-full ${
                          isExpired
                            ? 'bg-red-500/20 text-red-400'
                            : isExpiringSoon
                            ? 'bg-yellow-500/20 text-yellow-400'
                            : 'bg-green-500/20 text-green-400'
                        }`}>
                          {isExpired ? '已过期' : isExpiringSoon ? '即将到期' : '有效'}
                        </span>
                      </td>
                      <td className="text-gray-500 text-xs">
                        {m.created_at ? new Date(m.created_at).toLocaleDateString('zh-CN') : '-'}
                      </td>
                      <td className="text-right">
                        <button
                          onClick={() => { setDeleteTarget(m); setDeleteError(''); }}
                          className="px-2.5 py-1 text-xs text-red-400 hover:text-white bg-red-500/10 hover:bg-red-500/20 border border-red-500/30 rounded transition-all whitespace-nowrap"
                        >
                          删除
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <div className="flex items-center justify-between mt-4 text-sm text-gray-400">
            <span>共 {total} 条记录</span>
            {totalPages > 1 && (
              <div className="flex items-center gap-2">
                <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page <= 1}
                  className="px-3 py-1 bg-godot-dark rounded disabled:opacity-50">上一页</button>
                <span>第 {page} / {totalPages} 页</span>
                <button onClick={() => setPage(p => Math.min(totalPages, p + 1))} disabled={page >= totalPages}
                  className="px-3 py-1 bg-godot-dark rounded disabled:opacity-50">下一页</button>
              </div>
            )}
          </div>
        </>
      )}

      {/* Delete Confirmation Modal */}
      {deleteTarget && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm"
          onClick={() => !deleting && setDeleteTarget(null)}>
          <div className="bg-godot-card border border-gray-700 rounded-xl shadow-2xl w-full max-w-md p-6 mx-4"
            onClick={e => e.stopPropagation()}>
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 rounded-full bg-red-500/10 flex items-center justify-center flex-shrink-0">
                <svg className="w-5 h-5 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
              </div>
              <div>
                <h3 className="text-white font-medium">确认删除</h3>
                <p className="text-sm text-gray-400">此操作不可撤销</p>
              </div>
            </div>

            <div className="bg-godot-dark rounded-lg p-3 mb-4">
              <p className="text-sm text-gray-300">确定要删除以下会员记录吗？</p>
              <div className="mt-2 text-xs text-gray-400 space-y-1">
                <p>用户: <span className="text-white">{deleteTarget.username}</span></p>
                <p>邀请码: <span className="text-white font-mono">{deleteTarget.invite_code_str}</span></p>
                <p>结束时间: <span className="text-white">{deleteTarget.end_date ? new Date(deleteTarget.end_date).toLocaleDateString('zh-CN') : '-'}</span></p>
              </div>
            </div>

            {deleteError && (
              <div className="mb-4 bg-red-500/10 border border-red-500/30 rounded-lg px-3 py-2 text-sm text-red-400">
                {deleteError}
              </div>
            )}

            <div className="flex justify-end gap-3">
              <button
                onClick={() => setDeleteTarget(null)}
                disabled={deleting}
                className="px-4 py-2 text-sm text-gray-400 hover:text-white bg-godot-dark border border-gray-600 rounded-lg transition-colors disabled:opacity-50"
              >
                取消
              </button>
              <button
                onClick={handleDelete}
                disabled={deleting}
                className="px-4 py-2 text-sm text-white bg-red-600 hover:bg-red-700 rounded-lg transition-colors disabled:opacity-50 flex items-center gap-2"
              >
                {deleting && <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />}
                {deleting ? '删除中...' : '确认删除'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
