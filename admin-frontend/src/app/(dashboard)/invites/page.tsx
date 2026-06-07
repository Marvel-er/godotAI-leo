'use client';

import React, { useEffect, useState, useCallback } from 'react';
import {
  fetchInviteCodes, createInviteCode, batchCreateInviteCodes,
  toggleInviteCode, deleteInviteCode, InviteCode
} from '@/lib/api';

export default function InvitesPage() {
  const [invites, setInvites] = useState<InviteCode[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filterActive, setFilterActive] = useState<string>('');
  const [showCreate, setShowCreate] = useState(false);
  const [createForm, setCreateForm] = useState({ code: '', membership_days: 30, max_uses: 1 });
  const [batchForm, setBatchForm] = useState({ count: 5, membership_days: 30, max_uses: 1 });
  const [showBatch, setShowBatch] = useState(false);
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null);
  const pageSize = 20;

  const loadInvites = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const activeFilter = filterActive === '' ? undefined : filterActive === 'true';
      const data = await fetchInviteCodes(page, pageSize, activeFilter);
      setInvites(data.invite_codes);
      setTotal(data.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : '加载失败');
    } finally {
      setLoading(false);
    }
  }, [page, filterActive]);

  useEffect(() => { loadInvites(); }, [loadInvites]);

  useEffect(() => {
    if (toast) {
      const timer = setTimeout(() => setToast(null), 3000);
      return () => clearTimeout(timer);
    }
  }, [toast]);

  const handleCreate = async () => {
    try {
      await createInviteCode({
        code: createForm.code.trim() || undefined,
        membership_days: createForm.membership_days,
        max_uses: createForm.max_uses,
      });
      setToast({ message: '邀请码创建成功', type: 'success' });
      setShowCreate(false);
      setCreateForm({ code: '', membership_days: 30, max_uses: 1 });
      loadInvites();
    } catch (err) {
      setToast({ message: err instanceof Error ? err.message : '创建失败', type: 'error' });
    }
  };

  const handleBatchCreate = async () => {
    try {
      const result = await batchCreateInviteCodes(batchForm.count, batchForm.membership_days, batchForm.max_uses);
      setToast({ message: result.message, type: 'success' });
      setShowBatch(false);
      loadInvites();
    } catch (err) {
      setToast({ message: err instanceof Error ? err.message : '批量创建失败', type: 'error' });
    }
  };

  const handleToggle = async (invite: InviteCode) => {
    try {
      await toggleInviteCode(invite.id);
      setToast({ message: invite.is_active ? '邀请码已禁用' : '邀请码已启用', type: 'success' });
      loadInvites();
    } catch (err) {
      setToast({ message: err instanceof Error ? err.message : '操作失败', type: 'error' });
    }
  };

  const handleDelete = async (invite: InviteCode) => {
    if (!confirm(`确定要删除邀请码 "${invite.code}" 吗？`)) return;
    try {
      await deleteInviteCode(invite.id);
      setToast({ message: '邀请码已删除', type: 'success' });
      loadInvites();
    } catch (err) {
      setToast({ message: err instanceof Error ? err.message : '删除失败', type: 'error' });
    }
  };

  const totalPages = Math.ceil(total / pageSize);

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-bold text-white">邀请码管理</h1>
        <div className="flex items-center gap-3">
          <select
            value={filterActive}
            onChange={e => { setFilterActive(e.target.value); setPage(1); }}
            className="bg-godot-dark border border-gray-600 rounded-lg px-3 py-1.5 text-white text-sm focus:outline-none focus:border-godot-blue"
          >
            <option value="">全部状态</option>
            <option value="true">已启用</option>
            <option value="false">已禁用</option>
          </select>
          <button onClick={() => setShowBatch(true)}
            className="px-3 py-1.5 text-xs bg-godot-dark border border-gray-600 rounded-lg text-gray-400 hover:text-white transition-colors"
          >批量生成</button>
          <button onClick={() => setShowCreate(true)}
            className="px-3 py-1.5 text-xs bg-godot-blue hover:bg-blue-600 rounded-lg text-white transition-colors"
          >+ 创建邀请码</button>
          <button onClick={loadInvites} disabled={loading}
            className="px-3 py-1.5 text-xs bg-godot-dark border border-gray-600 rounded-lg text-gray-400 hover:text-white transition-colors disabled:opacity-50"
          >{loading ? '刷新中...' : '🔄 刷新'}</button>
        </div>
      </div>

      {error && (
        <div className="mb-4 bg-red-500/10 border border-red-500/30 rounded-lg px-4 py-3 text-sm text-red-400">
          {error}
          <button onClick={loadInvites} className="ml-3 underline hover:text-red-300">重试</button>
        </div>
      )}

      {loading && invites.length === 0 ? (
        <div className="flex items-center justify-center h-64">
          <div className="w-8 h-8 border-2 border-godot-blue border-t-transparent rounded-full animate-spin" />
        </div>
      ) : (
        <>
          <div className="bg-godot-dark rounded-lg border border-gray-700 overflow-hidden">
            <table className="admin-table">
              <thead>
                <tr>
                  <th>邀请码</th>
                  <th>会员天数</th>
                  <th>最大使用</th>
                  <th>已使用</th>
                  <th>状态</th>
                  <th>创建时间</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                {invites.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="text-center text-gray-500 py-8">暂无邀请码</td>
                  </tr>
                ) : invites.map(invite => (
                  <tr key={invite.id}>
                    <td className="text-white font-mono text-sm">{invite.code}</td>
                    <td className="text-gray-400 text-sm">{invite.membership_days} 天</td>
                    <td className="text-gray-400 text-sm">{invite.max_uses}</td>
                    <td className="text-gray-400 text-sm">
                      <span className={invite.used_count >= invite.max_uses ? 'text-red-400' : ''}>
                        {invite.used_count} / {invite.max_uses}
                      </span>
                    </td>
                    <td>
                      <span className={`px-2 py-0.5 text-xs rounded-full ${
                        invite.is_active ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'
                      }`}>
                        {invite.is_active ? '启用' : '禁用'}
                      </span>
                    </td>
                    <td className="text-gray-500 text-xs">
                      {invite.created_at ? new Date(invite.created_at).toLocaleDateString('zh-CN') : '-'}
                    </td>
                    <td>
                      <div className="flex items-center gap-2">
                        <button onClick={() => handleToggle(invite)}
                          className="px-2 py-1 text-xs bg-yellow-500/10 text-yellow-400 rounded hover:bg-yellow-500/20 transition-colors"
                        >{invite.is_active ? '禁用' : '启用'}</button>
                        <button onClick={() => handleDelete(invite)}
                          className="px-2 py-1 text-xs bg-red-500/10 text-red-400 rounded hover:bg-red-500/20 transition-colors"
                        >删除</button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="flex items-center justify-between mt-4 text-sm text-gray-400">
            <span>共 {total} 个邀请码</span>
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

      {/* 创建弹窗 */}
      {showCreate && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50" onClick={() => setShowCreate(false)}>
          <div className="bg-godot-dark rounded-xl p-6 w-full max-w-md mx-4 border border-gray-700" onClick={e => e.stopPropagation()}>
            <h2 className="text-lg font-semibold text-white mb-4">创建邀请码</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-xs text-gray-400 mb-1">自定义邀请码（留空自动生成）</label>
                <input type="text" value={createForm.code}
                  onChange={e => setCreateForm({ ...createForm, code: e.target.value.toUpperCase() })}
                  className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm font-mono"
                  placeholder="例如: VIP-2024" />
              </div>
              <div>
                <label className="block text-xs text-gray-400 mb-1">会员有效天数</label>
                <input type="number" min={1} max={3650} value={createForm.membership_days}
                  onChange={e => setCreateForm({ ...createForm, membership_days: parseInt(e.target.value) || 30 })}
                  className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm" />
              </div>
              <div>
                <label className="block text-xs text-gray-400 mb-1">最大使用次数</label>
                <input type="number" min={1} max={1000} value={createForm.max_uses}
                  onChange={e => setCreateForm({ ...createForm, max_uses: parseInt(e.target.value) || 1 })}
                  className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm" />
              </div>
              <div className="flex gap-3 pt-2">
                <button onClick={handleCreate}
                  className="flex-1 py-2 bg-godot-blue hover:bg-blue-600 rounded-lg text-white text-sm transition-colors">创建</button>
                <button onClick={() => setShowCreate(false)}
                  className="flex-1 py-2 bg-godot-gray hover:bg-gray-600 rounded-lg text-white text-sm transition-colors">取消</button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 批量生成弹窗 */}
      {showBatch && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50" onClick={() => setShowBatch(false)}>
          <div className="bg-godot-dark rounded-xl p-6 w-full max-w-md mx-4 border border-gray-700" onClick={e => e.stopPropagation()}>
            <h2 className="text-lg font-semibold text-white mb-4">批量生成邀请码</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-xs text-gray-400 mb-1">生成数量</label>
                <input type="number" min={1} max={100} value={batchForm.count}
                  onChange={e => setBatchForm({ ...batchForm, count: parseInt(e.target.value) || 5 })}
                  className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm" />
              </div>
              <div>
                <label className="block text-xs text-gray-400 mb-1">会员有效天数</label>
                <input type="number" min={1} max={3650} value={batchForm.membership_days}
                  onChange={e => setBatchForm({ ...batchForm, membership_days: parseInt(e.target.value) || 30 })}
                  className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm" />
              </div>
              <div>
                <label className="block text-xs text-gray-400 mb-1">每个码最大使用次数</label>
                <input type="number" min={1} max={1000} value={batchForm.max_uses}
                  onChange={e => setBatchForm({ ...batchForm, max_uses: parseInt(e.target.value) || 1 })}
                  className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm" />
              </div>
              <div className="flex gap-3 pt-2">
                <button onClick={handleBatchCreate}
                  className="flex-1 py-2 bg-godot-blue hover:bg-blue-600 rounded-lg text-white text-sm transition-colors">批量生成</button>
                <button onClick={() => setShowBatch(false)}
                  className="flex-1 py-2 bg-godot-gray hover:bg-gray-600 rounded-lg text-white text-sm transition-colors">取消</button>
              </div>
            </div>
          </div>
        </div>
      )}

      {toast && (
        <div className={`fixed bottom-6 left-1/2 -translate-x-1/2 px-4 py-2.5 rounded-lg text-sm font-medium z-[60] ${
          toast.type === 'success' ? 'bg-green-600 text-white' : 'bg-red-600 text-white'
        }`}>
          {toast.message}
        </div>
      )}
    </div>
  );
}
