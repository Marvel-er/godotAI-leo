'use client';

import React, { useEffect, useState, useCallback } from 'react';
import { fetchAnnouncements, createAnnouncement, updateAnnouncement, deleteAnnouncement, AnnouncementItem } from '@/lib/api';

const PRIORITY_OPTIONS = [
  { value: 'normal', label: '普通', color: 'bg-gray-500/20 text-gray-400' },
  { value: 'important', label: '重要', color: 'bg-yellow-500/20 text-yellow-400' },
  { value: 'urgent', label: '紧急', color: 'bg-red-500/20 text-red-400' },
];

const PRIORITY_MAP: Record<string, { label: string; color: string }> = {};
PRIORITY_OPTIONS.forEach(p => { PRIORITY_MAP[p.value] = { label: p.label, color: p.color }; });

export default function AnnouncementsPage() {
  const [items, setItems] = useState<AnnouncementItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [search, setSearch] = useState('');
  const [filterActive, setFilterActive] = useState<string>('');
  const [filterPriority, setFilterPriority] = useState<string>('');
  const [toast, setToast] = useState('');
  const [toastType, setToastType] = useState<'success' | 'error'>('success');
  const pageSize = 20;

  // Modal state
  const [showModal, setShowModal] = useState(false);
  const [editing, setEditing] = useState<AnnouncementItem | null>(null);
  const [form, setForm] = useState({ title: '', content: '', is_active: true, priority: 'normal' });
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState('');

  // Delete state
  const [deleteTarget, setDeleteTarget] = useState<AnnouncementItem | null>(null);
  const [deleting, setDeleting] = useState(false);

  const showToast = (msg: string, type: 'success' | 'error' = 'success') => {
    setToast(msg);
    setToastType(type);
  };

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const activeFilter = filterActive === '' ? undefined : filterActive === 'true';
      const data = await fetchAnnouncements(page, pageSize, activeFilter, filterPriority || undefined, search || undefined);
      setItems(data.items);
      setTotal(data.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : '加载失败');
    } finally {
      setLoading(false);
    }
  }, [page, search, filterActive, filterPriority]);

  useEffect(() => { load(); }, [load]);
  useEffect(() => {
    if (toast) { const t = setTimeout(() => setToast(''), 3000); return () => clearTimeout(t); }
  }, [toast]);

  const openCreate = () => {
    setEditing(null);
    setForm({ title: '', content: '', is_active: true, priority: 'normal' });
    setFormError('');
    setShowModal(true);
  };

  const openEdit = (a: AnnouncementItem) => {
    setEditing(a);
    setForm({ title: a.title, content: a.content, is_active: a.is_active, priority: a.priority });
    setFormError('');
    setShowModal(true);
  };

  const handleSave = async () => {
    if (!form.title.trim()) { setFormError('请输入公告标题'); return; }
    if (!form.content.trim()) { setFormError('请输入公告内容'); return; }
    setSaving(true);
    setFormError('');
    try {
      if (editing) {
        await updateAnnouncement(editing.id, form);
        showToast('公告已更新');
      } else {
        await createAnnouncement(form);
        showToast('公告已创建');
      }
      setShowModal(false);
      load();
    } catch (err) {
      setFormError(err instanceof Error ? err.message : '保存失败');
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await deleteAnnouncement(deleteTarget.id);
      showToast('公告已删除');
      setDeleteTarget(null);
      load();
    } catch (err) {
      showToast(err instanceof Error ? err.message : '删除失败', 'error');
    } finally {
      setDeleting(false);
    }
  };

  const totalPages = Math.ceil(total / pageSize);

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-bold text-white">公告管理</h1>
        <div className="flex items-center gap-3">
          <input type="text" value={search} onChange={e => { setSearch(e.target.value); setPage(1); }}
            placeholder="搜索标题..."
            className="bg-godot-dark border border-gray-600 rounded-lg px-3 py-1.5 text-white text-sm w-40 focus:outline-none focus:border-godot-blue" />
          <select value={filterActive} onChange={e => { setFilterActive(e.target.value); setPage(1); }}
            className="bg-godot-dark border border-gray-600 rounded-lg px-3 py-1.5 text-white text-sm focus:outline-none focus:border-godot-blue">
            <option value="">全部状态</option>
            <option value="true">已发布</option>
            <option value="false">草稿</option>
          </select>
          <select value={filterPriority} onChange={e => { setFilterPriority(e.target.value); setPage(1); }}
            className="bg-godot-dark border border-gray-600 rounded-lg px-3 py-1.5 text-white text-sm focus:outline-none focus:border-godot-blue">
            <option value="">全部优先级</option>
            {PRIORITY_OPTIONS.map(p => <option key={p.value} value={p.value}>{p.label}</option>)}
          </select>
          <button onClick={openCreate}
            className="px-4 py-1.5 text-sm bg-godot-blue hover:bg-blue-600 text-white rounded-lg transition-colors">
            + 新建公告
          </button>
        </div>
      </div>

      {error && (
        <div className="mb-4 bg-red-500/10 border border-red-500/30 rounded-lg px-4 py-3 text-sm text-red-400">
          {error}
          <button onClick={load} className="ml-3 underline hover:text-red-300">重试</button>
        </div>
      )}

      {loading && items.length === 0 ? (
        <div className="flex items-center justify-center h-64">
          <div className="w-8 h-8 border-2 border-godot-blue border-t-transparent rounded-full animate-spin" />
        </div>
      ) : (
        <>
          <div className="bg-godot-dark rounded-lg border border-gray-700 overflow-hidden overflow-x-auto">
            <table className="admin-table min-w-[900px]">
              <thead>
                <tr>
                  <th className="w-14">优先级</th>
                  <th>标题</th>
                  <th>状态</th>
                  <th>创建人</th>
                  <th>创建时间</th>
                  <th>更新时间</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                {items.length === 0 ? (
                  <tr><td colSpan={7} className="text-center text-gray-500 py-8">暂无公告</td></tr>
                ) : items.map(a => (
                  <tr key={a.id}>
                    <td>
                      <span className={`px-2 py-0.5 text-xs rounded-full ${PRIORITY_MAP[a.priority]?.color || 'bg-gray-500/20 text-gray-400'}`}>
                        {PRIORITY_MAP[a.priority]?.label || a.priority}
                      </span>
                    </td>
                    <td className="text-white text-sm font-medium max-w-xs truncate">{a.title}</td>
                    <td>
                      <span className={`px-2 py-0.5 text-xs rounded-full ${a.is_active ? 'bg-green-500/20 text-green-400' : 'bg-gray-500/20 text-gray-400'}`}>
                        {a.is_active ? '已发布' : '草稿'}
                      </span>
                    </td>
                    <td className="text-gray-400 text-sm">{a.author_name || '-'}</td>
                    <td className="text-gray-500 text-xs">{new Date(a.created_at).toLocaleString('zh-CN')}</td>
                    <td className="text-gray-500 text-xs">{new Date(a.updated_at).toLocaleString('zh-CN')}</td>
                    <td>
                      <div className="flex items-center gap-2">
                        <button onClick={() => openEdit(a)}
                          className="px-2 py-1 text-xs bg-blue-500/10 text-blue-400 rounded hover:bg-blue-500/20 transition-colors">编辑</button>
                        <button onClick={() => setDeleteTarget(a)}
                          className="px-2 py-1 text-xs bg-red-500/10 text-red-400 rounded hover:bg-red-500/20 transition-colors">删除</button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="flex items-center justify-between mt-4 text-sm text-gray-400">
            <span>共 {total} 条公告</span>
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

      {/* Create/Edit Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50" onClick={() => !saving && setShowModal(false)}>
          <div className="bg-godot-card border border-gray-700 rounded-xl shadow-2xl w-full max-w-lg mx-4 p-6" onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-5">
              <h3 className="text-lg font-semibold text-white">{editing ? '编辑公告' : '新建公告'}</h3>
              <button onClick={() => setShowModal(false)} className="text-gray-400 hover:text-white">
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1.5">标题</label>
                <input type="text" value={form.title} onChange={e => setForm({ ...form, title: e.target.value })}
                  className="w-full bg-godot-dark border border-gray-600 rounded-lg px-3 py-2.5 text-white text-sm focus:outline-none focus:border-godot-blue"
                  placeholder="公告标题" maxLength={200} />
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-1.5">内容</label>
                <textarea value={form.content} onChange={e => setForm({ ...form, content: e.target.value })}
                  className="w-full bg-godot-dark border border-gray-600 rounded-lg px-3 py-2.5 text-white text-sm focus:outline-none focus:border-godot-blue resize-none"
                  rows={8} placeholder="公告内容（支持多行文本）" maxLength={10000} />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm text-gray-400 mb-1.5">优先级</label>
                  <select value={form.priority} onChange={e => setForm({ ...form, priority: e.target.value })}
                    className="w-full bg-godot-dark border border-gray-600 rounded-lg px-3 py-2.5 text-white text-sm focus:outline-none focus:border-godot-blue">
                    {PRIORITY_OPTIONS.map(p => <option key={p.value} value={p.value}>{p.label}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block text-sm text-gray-400 mb-1.5">状态</label>
                  <select value={String(form.is_active)} onChange={e => setForm({ ...form, is_active: e.target.value === 'true' })}
                    className="w-full bg-godot-dark border border-gray-600 rounded-lg px-3 py-2.5 text-white text-sm focus:outline-none focus:border-godot-blue">
                    <option value="true">已发布</option>
                    <option value="false">草稿</option>
                  </select>
                </div>
              </div>

              {formError && <div className="bg-red-500/10 border border-red-500/30 rounded-lg px-3 py-2 text-sm text-red-400">{formError}</div>}

              <div className="flex justify-end gap-3 pt-2">
                <button onClick={() => setShowModal(false)} disabled={saving}
                  className="px-4 py-2 text-sm text-gray-400 hover:text-white bg-godot-dark border border-gray-600 rounded-lg transition-colors disabled:opacity-50">取消</button>
                <button onClick={handleSave} disabled={saving}
                  className="px-4 py-2 text-sm text-white bg-godot-blue hover:bg-blue-600 rounded-lg transition-colors disabled:opacity-50 flex items-center gap-2">
                  {saving && <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />}
                  {saving ? '保存中...' : editing ? '保存修改' : '创建公告'}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      {deleteTarget && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50" onClick={() => !deleting && setDeleteTarget(null)}>
          <div className="bg-godot-card border border-gray-700 rounded-xl shadow-2xl w-full max-w-sm mx-4 p-6" onClick={e => e.stopPropagation()}>
            <h3 className="text-lg font-semibold text-white mb-3">确认删除</h3>
            <p className="text-gray-400 text-sm mb-1">确定要删除以下公告吗？此操作不可撤销。</p>
            <div className="bg-godot-dark rounded-lg px-3 py-2 mb-4">
              <p className="text-white text-sm font-medium">{deleteTarget.title}</p>
            </div>
            <div className="flex justify-end gap-3">
              <button onClick={() => setDeleteTarget(null)} disabled={deleting}
                className="px-4 py-2 text-sm text-gray-400 hover:text-white bg-godot-dark border border-gray-600 rounded-lg transition-colors disabled:opacity-50">取消</button>
              <button onClick={handleDelete} disabled={deleting}
                className="px-4 py-2 text-sm text-white bg-red-500 hover:bg-red-600 rounded-lg transition-colors disabled:opacity-50 flex items-center gap-2">
                {deleting && <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />}
                {deleting ? '删除中...' : '确认删除'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Toast */}
      {toast && (
        <div className={`fixed bottom-6 left-1/2 -translate-x-1/2 px-4 py-2.5 rounded-lg text-sm font-medium z-[60] ${
          toastType === 'success' ? 'bg-green-600 text-white' : 'bg-red-600 text-white'
        }`}>{toast}</div>
      )}
    </div>
  );
}
