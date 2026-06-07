'use client';

import React, { useState, useEffect, useCallback } from 'react';
import { fetchFeedbacks, fetchFeedbackDetail, replyFeedback, deleteFeedback, FeedbackItem, FeedbackListData } from '@/lib/api';

const TYPE_LABELS: Record<string, string> = {
  bug: '功能异常',
  ui: '界面问题',
  suggestion: '功能建议',
  other: '其他',
};

const TYPE_BADGE: Record<string, string> = {
  bug: 'bg-red-500/20 text-red-400',
  ui: 'bg-blue-500/20 text-blue-400',
  suggestion: 'bg-yellow-500/20 text-yellow-400',
  other: 'bg-gray-500/20 text-gray-400',
};

const STATUS_LABELS: Record<string, string> = {
  pending: '待处理',
  replied: '已回复',
  closed: '已关闭',
};

const STATUS_BADGE: Record<string, string> = {
  pending: 'bg-yellow-500/20 text-yellow-400',
  replied: 'bg-green-500/20 text-green-400',
  closed: 'bg-gray-500/20 text-gray-400',
};

export default function FeedbacksPage() {
  const [data, setData] = useState<FeedbackListData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState('');
  const [typeFilter, setTypeFilter] = useState('');
  const pageSize = 20;

  // Detail modal
  const [selectedFeedback, setSelectedFeedback] = useState<FeedbackItem | null>(null);
  const [showDetail, setShowDetail] = useState(false);
  const [replyContent, setReplyContent] = useState('');
  const [replying, setReplying] = useState(false);
  const [replyError, setReplyError] = useState<string | null>(null);

  // Delete state
  const [confirmDelete, setConfirmDelete] = useState<FeedbackItem | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);
  const [removingIds, setRemovingIds] = useState<Set<string>>(new Set());

  // Toast
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null);

  const showToast = (message: string, type: 'success' | 'error') => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 3000);
  };

  const loadData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await fetchFeedbacks(page, pageSize, statusFilter || undefined, typeFilter || undefined);
      setData(result);
    } catch (e: any) {
      setError(e.message || '加载失败');
    } finally {
      setLoading(false);
    }
  }, [page, statusFilter, typeFilter]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleViewDetail = async (fb: FeedbackItem) => {
    setSelectedFeedback(fb);
    setReplyContent('');
    setReplyError(null);
    setShowDetail(true);

    try {
      const detail = await fetchFeedbackDetail(fb.id);
      setSelectedFeedback(detail);
    } catch (e: any) {
      // Use the list item data if detail fetch fails
    }
  };

  const handleReply = async () => {
    if (!selectedFeedback || !replyContent.trim()) return;
    setReplying(true);
    setReplyError(null);

    try {
      const updated = await replyFeedback(selectedFeedback.id, replyContent.trim());
      setSelectedFeedback(updated);
      showToast('回复成功', 'success');
      loadData();
    } catch (e: any) {
      setReplyError(e.message || '回复失败');
    } finally {
      setReplying(false);
    }
  };

  const handleDeleteClick = (fb: FeedbackItem) => {
    setConfirmDelete(fb);
    setDeleteError(null);
  };

  const handleDeleteConfirm = async () => {
    if (!confirmDelete) return;
    setDeleting(true);
    setDeleteError(null);

    try {
      await deleteFeedback(confirmDelete.id);
      // 添加移除动画
      setRemovingIds((prev) => new Set(Array.from(prev).concat(confirmDelete.id)));
      showToast('删除成功', 'success');
      setConfirmDelete(null);

      // 动画结束后再刷新列表
      setTimeout(() => {
        loadData();
        setRemovingIds((prev) => {
          const next = new Set(prev);
          next.delete(confirmDelete!.id);
          return next;
        });
      }, 350);
    } catch (e: any) {
      setDeleteError(e.message || '删除失败，请稍后重试');
    } finally {
      setDeleting(false);
    }
  };

  const totalPages = data ? Math.ceil(data.total / pageSize) : 1;

  return (
    <div className="p-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-semibold text-white">问题反馈</h1>
        <div className="flex items-center gap-3">
          <select
            value={statusFilter}
            onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }}
            className="bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-godot-blue"
          >
            <option value="">全部状态</option>
            <option value="pending">待处理</option>
            <option value="replied">已回复</option>
            <option value="closed">已关闭</option>
          </select>
          <select
            value={typeFilter}
            onChange={(e) => { setTypeFilter(e.target.value); setPage(1); }}
            className="bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-godot-blue"
          >
            <option value="">全部类型</option>
            <option value="bug">功能异常</option>
            <option value="ui">界面问题</option>
            <option value="suggestion">功能建议</option>
            <option value="other">其他</option>
          </select>
        </div>
      </div>

      {/* Error */}
      {error && (
        <div className="bg-red-500/10 border border-red-500/30 rounded-lg px-4 py-3 mb-4 text-sm text-red-400">
          {error}
        </div>
      )}

      {/* Table */}
      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="w-8 h-8 border-2 border-godot-blue border-t-transparent rounded-full animate-spin" />
        </div>
      ) : !data || data.items.length === 0 ? (
        <div className="bg-godot-dark rounded-lg border border-gray-700 p-8 text-center text-gray-500">
          暂无反馈记录
        </div>
      ) : (
        <>
          <div className="bg-godot-dark rounded-lg border border-gray-700 overflow-hidden overflow-x-auto">
            <table className="admin-table">
              <thead>
                <tr>
                  <th>提交时间</th>
                  <th>用户</th>
                  <th>类型</th>
                  <th>内容摘要</th>
                  <th>状态</th>
                  <th className="min-w-[120px]">操作</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((fb) => (
                  <tr
                    key={fb.id}
                    className={`transition-all duration-300 ease-in-out ${
                      removingIds.has(fb.id)
                        ? 'opacity-0 -translate-x-4 max-h-0 overflow-hidden'
                        : 'opacity-100'
                    }`}
                  >
                    <td className="whitespace-nowrap">
                      {new Date(fb.created_at).toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })}
                    </td>
                    <td>{fb.username || fb.user_id.slice(0, 8)}</td>
                    <td>
                      <span className={`px-2 py-0.5 text-xs rounded-full ${TYPE_BADGE[fb.feedback_type] || TYPE_BADGE.other}`}>
                        {TYPE_LABELS[fb.feedback_type] || fb.feedback_type}
                      </span>
                    </td>
                    <td className="max-w-[300px] truncate">{fb.content}</td>
                    <td>
                      <span className={`px-2 py-0.5 text-xs rounded-full ${STATUS_BADGE[fb.status] || STATUS_BADGE.pending}`}>
                        {STATUS_LABELS[fb.status] || fb.status}
                      </span>
                    </td>
                    <td>
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => handleViewDetail(fb)}
                          className="px-2 py-1 text-xs bg-godot-blue/10 text-godot-blue rounded hover:bg-godot-blue/20 transition-colors whitespace-nowrap"
                        >
                          查看/回复
                        </button>
                        <button
                          onClick={() => handleDeleteClick(fb)}
                          className="px-2 py-1 text-xs bg-red-500/10 text-red-400 rounded hover:bg-red-500/20 transition-colors whitespace-nowrap"
                        >
                          删除
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          <div className="flex items-center justify-between mt-4 text-sm text-gray-400">
            <span>共 {data.total} 条记录</span>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page <= 1}
                className="px-3 py-1 bg-godot-dark rounded disabled:opacity-50"
              >
                上一页
              </button>
              <span>第 {page} / {totalPages} 页</span>
              <button
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                disabled={page >= totalPages}
                className="px-3 py-1 bg-godot-dark rounded disabled:opacity-50"
              >
                下一页
              </button>
            </div>
          </div>
        </>
      )}

      {/* Detail Modal */}
      {showDetail && selectedFeedback && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50" onClick={() => setShowDetail(false)}>
          <div
            className="bg-godot-dark rounded-xl p-6 border border-gray-700 w-full max-w-2xl mx-4 max-h-[80vh] overflow-y-auto"
            onClick={(e) => e.stopPropagation()}
          >
            {/* Header */}
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-white">反馈详情</h3>
              <button onClick={() => setShowDetail(false)} className="text-gray-400 hover:text-white text-xl">&times;</button>
            </div>

            {/* Meta */}
            <div className="grid grid-cols-2 gap-3 mb-4 text-sm">
              <div>
                <span className="text-gray-500">提交用户：</span>
                <span className="text-gray-300">{selectedFeedback.username || selectedFeedback.user_id}</span>
              </div>
              <div>
                <span className="text-gray-500">提交时间：</span>
                <span className="text-gray-300">{new Date(selectedFeedback.created_at).toLocaleString('zh-CN')}</span>
              </div>
              <div>
                <span className="text-gray-500">问题类型：</span>
                <span className={`px-2 py-0.5 text-xs rounded-full ${TYPE_BADGE[selectedFeedback.feedback_type] || TYPE_BADGE.other}`}>
                  {TYPE_LABELS[selectedFeedback.feedback_type] || selectedFeedback.feedback_type}
                </span>
              </div>
              <div>
                <span className="text-gray-500">状态：</span>
                <span className={`px-2 py-0.5 text-xs rounded-full ${STATUS_BADGE[selectedFeedback.status] || STATUS_BADGE.pending}`}>
                  {STATUS_LABELS[selectedFeedback.status] || selectedFeedback.status}
                </span>
              </div>
            </div>

            {/* Content */}
            <div className="mb-4">
              <label className="block text-sm text-gray-500 mb-1">问题描述</label>
              <div className="bg-godot-darker rounded-lg p-4 text-gray-300 text-sm whitespace-pre-wrap border border-gray-700">
                {selectedFeedback.content}
              </div>
            </div>

            {/* Previous Reply */}
            {selectedFeedback.admin_reply && (
              <div className="mb-4">
                <label className="block text-sm text-gray-500 mb-1">
                  管理员回复
                  {selectedFeedback.replied_by_name && <span className="text-gray-600"> ({selectedFeedback.replied_by_name})</span>}
                  {selectedFeedback.replied_at && <span className="text-gray-600"> · {new Date(selectedFeedback.replied_at).toLocaleString('zh-CN')}</span>}
                </label>
                <div className="bg-green-500/5 border border-green-500/20 rounded-lg p-4 text-gray-300 text-sm whitespace-pre-wrap">
                  {selectedFeedback.admin_reply}
                </div>
              </div>
            )}

            {/* Reply Form */}
            {selectedFeedback.status !== 'closed' && (
              <div className="border-t border-gray-700 pt-4">
                <label className="block text-sm text-gray-300 mb-2">
                  {selectedFeedback.admin_reply ? '追加回复' : '回复'}
                </label>
                <textarea
                  value={replyContent}
                  onChange={(e) => setReplyContent(e.target.value)}
                  placeholder="输入回复内容..."
                  rows={3}
                  className="w-full px-3 py-2 bg-godot-darker border border-gray-600 rounded-lg text-white text-sm placeholder-gray-500 focus:outline-none focus:border-godot-blue resize-none mb-3"
                />
                {replyError && (
                  <div className="text-red-400 text-sm mb-2">{replyError}</div>
                )}
                <div className="flex justify-end gap-3">
                  <button
                    onClick={() => setShowDetail(false)}
                    className="px-4 py-2 text-gray-400 hover:text-white transition-colors"
                  >
                    关闭
                  </button>
                  <button
                    onClick={handleReply}
                    disabled={replying || !replyContent.trim()}
                    className="px-5 py-2 bg-godot-blue hover:bg-blue-600 disabled:opacity-50 text-white rounded-lg transition-colors text-sm"
                  >
                    {replying ? '发送中...' : '发送回复'}
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      {confirmDelete && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50" onClick={() => { if (!deleting) { setConfirmDelete(null); setDeleteError(null); } }}>
          <div
            className="bg-godot-dark rounded-xl p-6 border border-gray-700 w-full max-w-md mx-4"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 rounded-full bg-red-500/20 flex items-center justify-center flex-shrink-0">
                <svg className="w-5 h-5 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
              </div>
              <div>
                <h3 className="text-lg font-semibold text-white">确认删除</h3>
                <p className="text-sm text-gray-400">此操作不可撤销</p>
              </div>
            </div>

            <div className="bg-godot-darker rounded-lg p-3 mb-4 border border-gray-700">
              <p className="text-xs text-gray-500 mb-1">
                {confirmDelete.username || confirmDelete.user_id.slice(0, 8)} · {TYPE_LABELS[confirmDelete.feedback_type]}
              </p>
              <p className="text-sm text-gray-300 line-clamp-2">{confirmDelete.content}</p>
            </div>

            {deleteError && (
              <div className="mb-4 bg-red-500/10 border border-red-500/30 rounded-lg px-3 py-2 text-sm text-red-400">
                {deleteError}
              </div>
            )}

            <div className="flex justify-end gap-3">
              <button
                onClick={() => { setConfirmDelete(null); setDeleteError(null); }}
                disabled={deleting}
                className="px-4 py-2 text-gray-400 hover:text-white transition-colors disabled:opacity-50"
              >
                取消
              </button>
              <button
                onClick={handleDeleteConfirm}
                disabled={deleting}
                className="px-5 py-2 bg-red-600 hover:bg-red-700 disabled:opacity-50 text-white rounded-lg transition-colors text-sm flex items-center gap-2"
              >
                {deleting && (
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                )}
                {deleting ? '删除中...' : '确认删除'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Toast */}
      {toast && (
        <div className={`fixed bottom-6 left-1/2 -translate-x-1/2 px-4 py-2.5 rounded-lg text-sm font-medium shadow-lg z-[70] transition-all duration-300 ${
          toast.type === 'success' ? 'bg-green-600 text-white' : 'bg-red-600 text-white'
        }`}>
          {toast.message}
        </div>
      )}
    </div>
  );
}
