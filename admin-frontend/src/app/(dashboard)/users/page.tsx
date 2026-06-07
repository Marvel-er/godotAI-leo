'use client';

import React, { useEffect, useState, useCallback } from 'react';
import { fetchUsers, updateUser, deleteUser, AdminUser } from '@/lib/api';

function UserAvatar({ user }: { user: AdminUser }) {
  const [imgOk, setImgOk] = useState(false);
  const backendBase = (process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api').replace('/api', '');
  const avatarSrc = user.avatar_url ? `${backendBase}${user.avatar_url}` : null;

  return (
    <div className="relative w-10 h-10 shrink-0 rounded-full bg-gray-700 flex items-center justify-center border border-gray-600 overflow-hidden">
      {avatarSrc && (
        <img
          src={avatarSrc}
          alt={user.username}
          className={`w-10 h-10 rounded-full object-cover absolute inset-0 ${imgOk ? 'opacity-100' : 'opacity-0'}`}
          onLoad={() => setImgOk(true)}
          onError={() => setImgOk(false)}
        />
      )}
      {!imgOk && (
        <svg className="w-5 h-5 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
            d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
        </svg>
      )}
    </div>
  );
}

export default function UsersPage() {
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [roleFilter, setRoleFilter] = useState('');
  const [sortBy, setSortBy] = useState('created_at');
  const [sortOrder, setSortOrder] = useState('desc');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [editingUser, setEditingUser] = useState<AdminUser | null>(null);
  const [editForm, setEditForm] = useState({ role: '', is_active: true, password: '', email: '' });
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null);
  const pageSize = 20;

  const loadUsers = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await fetchUsers(page, pageSize, search || undefined, roleFilter || undefined, sortBy, sortOrder);
      setUsers(data.users);
      setTotal(data.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : '加载失败');
    } finally {
      setLoading(false);
    }
  }, [page, search, roleFilter, sortBy, sortOrder]);

  useEffect(() => {
    loadUsers();
  }, [loadUsers]);

  useEffect(() => {
    if (toast) {
      const timer = setTimeout(() => setToast(null), 3000);
      return () => clearTimeout(timer);
    }
  }, [toast]);

  const handleEdit = (user: AdminUser) => {
    setEditingUser(user);
    setEditForm({
      role: user.role,
      is_active: user.is_active,
      password: '',
      email: user.email || '',
    });
  };

  const handleSave = async () => {
    if (!editingUser) return;
    try {
      const updateData: Record<string, unknown> = {
        role: editForm.role,
        is_active: editForm.is_active,
        email: editForm.email.trim() || null,
      };
      if (editForm.password) {
        updateData.password = editForm.password;
      }
      await updateUser(editingUser.id, updateData);
      setToast({ message: '用户更新成功', type: 'success' });
      setEditingUser(null);
      loadUsers();
    } catch (err) {
      setToast({ message: err instanceof Error ? err.message : '更新失败', type: 'error' });
    }
  };

  const handleDelete = async (user: AdminUser) => {
    if (!confirm(`确定要删除用户 "${user.username}" 吗？\n\n此操作将同时删除该用户的所有对话、模型配置等数据，且不可撤销。`)) return;
    try {
      await deleteUser(user.id);
      setToast({ message: '用户已删除', type: 'success' });
      loadUsers();
    } catch (err) {
      setToast({ message: err instanceof Error ? err.message : '删除失败', type: 'error' });
    }
  };

  const totalPages = Math.ceil(total / pageSize);

  const statusBadge = (isActive: boolean) => (
    <span className={`px-2 py-0.5 text-xs rounded-full ${isActive ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
      {isActive ? '活跃' : '禁用'}
    </span>
  );

  const roleBadge = (role: string) => (
    <span className={`px-2 py-0.5 text-xs rounded-full ${role === 'admin' ? 'bg-blue-500/20 text-blue-400' : 'bg-gray-500/20 text-gray-400'}`}>
      {role === 'admin' ? '管理员' : '用户'}
    </span>
  );

  const handleSort = (field: string) => {
    if (sortBy === field) {
      setSortOrder(prev => prev === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(field);
      setSortOrder('desc');
    }
    setPage(1);
  };

  const sortIcon = (field: string) => {
    if (sortBy !== field) return ' ↕';
    return sortOrder === 'asc' ? ' ↑' : ' ↓';
  };

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-bold text-white">用户管理</h1>
        <div className="flex items-center gap-3">
          <input type="text" value={search} onChange={e => { setSearch(e.target.value); setPage(1); }}
            placeholder="搜索用户名..."
            className="bg-godot-dark border border-gray-600 rounded-lg px-3 py-1.5 text-white text-sm w-48 focus:outline-none focus:border-godot-blue" />
          <select value={roleFilter} onChange={e => { setRoleFilter(e.target.value); setPage(1); }}
            className="bg-godot-dark border border-gray-600 rounded-lg px-3 py-1.5 text-white text-sm focus:outline-none focus:border-godot-blue">
            <option value="">所有角色</option>
            <option value="user">用户</option>
            <option value="admin">管理员</option>
          </select>
          <button
            onClick={loadUsers}
            disabled={loading}
            className="px-3 py-1.5 text-xs bg-godot-dark border border-gray-600 rounded-lg text-gray-400 hover:text-white hover:border-gray-500 transition-colors disabled:opacity-50"
          >
            {loading ? '刷新中...' : '🔄 刷新'}
          </button>
        </div>
      </div>

      {error && (
        <div className="mb-4 bg-red-500/10 border border-red-500/30 rounded-lg px-4 py-3 text-sm text-red-400">
          {error}
          <button onClick={loadUsers} className="ml-3 underline hover:text-red-300">重试</button>
        </div>
      )}

      {loading && users.length === 0 ? (
        <div className="flex items-center justify-center h-64">
          <div className="w-8 h-8 border-2 border-godot-blue border-t-transparent rounded-full animate-spin" />
        </div>
      ) : (
        <>
          <div className="bg-godot-dark rounded-lg border border-gray-700 overflow-hidden overflow-x-auto">
            <table className="admin-table min-w-[900px]">
              <thead>
                <tr>
                  <th className="w-14 text-left">头像</th>
                  <th
                    className="cursor-pointer hover:text-white select-none"
                    onClick={() => handleSort('username')}
                  >用户名{sortIcon('username')}</th>
                  <th
                    className="cursor-pointer hover:text-white select-none"
                    onClick={() => handleSort('email')}
                  >邮箱{sortIcon('email')}</th>
                  <th
                    className="cursor-pointer hover:text-white select-none"
                    onClick={() => handleSort('role')}
                  >角色{sortIcon('role')}</th>
                  <th
                    className="cursor-pointer hover:text-white select-none"
                    onClick={() => handleSort('is_active')}
                  >状态{sortIcon('is_active')}</th>
                  <th>对话数</th>
                  <th>请求次数</th>
                  <th>消息数</th>
                  <th
                    className="cursor-pointer hover:text-white select-none"
                    onClick={() => handleSort('created_at')}
                  >注册时间{sortIcon('created_at')}</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                {users.length === 0 ? (
                  <tr>
                    <td colSpan={10} className="text-center text-gray-500 py-8">暂无用户</td>
                  </tr>
                ) : users.map(user => (
                  <tr key={user.id} className={loading ? 'opacity-50' : ''}>
                    <td className="w-14">
                      <UserAvatar user={user} />
                    </td>
                    <td className="text-white text-sm font-medium">{user.username}</td>
                    <td className="text-gray-400 text-sm">{user.email || '-'}</td>
                    <td>{roleBadge(user.role)}</td>
                    <td>{statusBadge(user.is_active)}</td>
                    <td className="text-gray-400 text-sm">{user.conversation_count ?? 0}</td>
                    <td className="text-gray-400 text-sm">{user.request_count ?? 0}</td>
                    <td className="text-gray-400 text-sm">{user.message_count ?? 0}</td>
                    <td className="text-gray-500 text-xs">
                      {user.created_at ? new Date(user.created_at).toLocaleDateString('zh-CN') : '-'}
                    </td>
                    <td>
                      <div className="flex items-center gap-2">
                        <button onClick={() => handleEdit(user)}
                          className="px-2 py-1 text-xs bg-blue-500/10 text-blue-400 rounded hover:bg-blue-500/20 transition-colors">编辑</button>
                        <button onClick={() => handleDelete(user)}
                          className="px-2 py-1 text-xs bg-red-500/10 text-red-400 rounded hover:bg-red-500/20 transition-colors">删除</button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="flex items-center justify-between mt-4 text-sm text-gray-400">
            <span>共 {total} 个用户</span>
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

      {editingUser && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50" onClick={() => setEditingUser(null)}>
          <div className="bg-godot-dark rounded-xl p-6 w-full max-w-md mx-4 border border-gray-700" onClick={e => e.stopPropagation()}>
            <h2 className="text-lg font-semibold text-white mb-4">编辑用户: {editingUser.username}</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-xs text-gray-400 mb-1">邮箱</label>
                <input type="email" value={editForm.email} onChange={e => setEditForm({ ...editForm, email: e.target.value })}
                  className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-godot-blue" placeholder="user@example.com" />
              </div>
              <div>
                <label className="block text-xs text-gray-400 mb-1">角色</label>
                <select value={editForm.role} onChange={e => setEditForm({ ...editForm, role: e.target.value })}
                  className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm">
                  <option value="user">用户</option>
                  <option value="admin">管理员</option>
                </select>
              </div>
              <div>
                <label className="block text-xs text-gray-400 mb-1">状态</label>
                <select value={String(editForm.is_active)} onChange={e => setEditForm({ ...editForm, is_active: e.target.value === 'true' })}
                  className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm">
                  <option value="true">活跃</option>
                  <option value="false">禁用</option>
                </select>
              </div>
              <div>
                <label className="block text-xs text-gray-400 mb-1">新密码（留空则不修改）</label>
                <input type="password" value={editForm.password} onChange={e => setEditForm({ ...editForm, password: e.target.value })}
                  className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm" placeholder="至少6位字母+数字" />
              </div>
              <div className="flex gap-3 pt-2">
                <button onClick={handleSave}
                  className="flex-1 py-2 bg-godot-blue hover:bg-blue-600 rounded-lg text-white text-sm transition-colors">保存</button>
                <button onClick={() => setEditingUser(null)}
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
