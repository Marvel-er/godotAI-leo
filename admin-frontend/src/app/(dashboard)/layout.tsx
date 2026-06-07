'use client';

import React, { useEffect, useState, useRef } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import Link from 'next/link';
import { isAdminAuthenticated, adminLogout, getAdminUser, changePassword, uploadAvatar } from '@/lib/api';

const SIDEBAR_KEY = 'admin_sidebar_open';

// ====== 密码修改弹窗 ======
function ChangePasswordModal({ isOpen, onClose }: { isOpen: boolean; onClose: () => void }) {
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    if (isOpen) {
      setCurrentPassword('');
      setNewPassword('');
      setConfirmPassword('');
      setError('');
      setSuccess(false);
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    if (!currentPassword) { setError('请输入当前密码'); return; }
    if (newPassword.length < 8) { setError('新密码长度至少8位'); return; }
    if (newPassword === currentPassword) { setError('新密码不能与当前密码相同'); return; }
    if (newPassword !== confirmPassword) { setError('两次输入的密码不一致'); return; }

    setLoading(true);
    try {
      await changePassword(currentPassword, newPassword);
      setSuccess(true);
      setTimeout(() => { onClose(); }, 1500);
    } catch (err) {
      setError(err instanceof Error ? err.message : '密码修改失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm" onClick={() => !loading && onClose()}>
      <div className="bg-godot-card border border-gray-700 rounded-xl shadow-2xl w-full max-w-md p-6 mx-4" onClick={e => e.stopPropagation()}>
        <h3 className="text-lg font-semibold text-white mb-4">修改密码</h3>
        {success ? (
          <div className="flex flex-col items-center py-6">
            <div className="w-12 h-12 rounded-full bg-green-500/10 flex items-center justify-center mb-3">
              <svg className="w-6 h-6 text-green-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            </div>
            <p className="text-green-400 font-medium">密码修改成功</p>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1.5">当前密码</label>
              <input type="password" value={currentPassword} onChange={e => setCurrentPassword(e.target.value)}
                className="w-full bg-godot-dark border border-gray-600 rounded-lg px-3 py-2.5 text-white text-sm focus:outline-none focus:border-godot-blue" placeholder="输入当前密码" />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1.5">新密码</label>
              <input type="password" value={newPassword} onChange={e => setNewPassword(e.target.value)}
                className="w-full bg-godot-dark border border-gray-600 rounded-lg px-3 py-2.5 text-white text-sm focus:outline-none focus:border-godot-blue" placeholder="至少8位，包含字母和数字" />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1.5">确认新密码</label>
              <input type="password" value={confirmPassword} onChange={e => setConfirmPassword(e.target.value)}
                className="w-full bg-godot-dark border border-gray-600 rounded-lg px-3 py-2.5 text-white text-sm focus:outline-none focus:border-godot-blue" placeholder="再次输入新密码" />
              {confirmPassword && newPassword !== confirmPassword && (
                <p className="text-xs text-red-400 mt-1">两次输入的密码不一致</p>
              )}
            </div>
            {error && <div className="bg-red-500/10 border border-red-500/30 rounded-lg px-3 py-2 text-sm text-red-400">{error}</div>}
            <div className="flex justify-end gap-3 pt-2">
              <button type="button" onClick={onClose} disabled={loading}
                className="px-4 py-2 text-sm text-gray-400 hover:text-white bg-godot-dark border border-gray-600 rounded-lg transition-colors disabled:opacity-50">取消</button>
              <button type="submit" disabled={loading}
                className="px-4 py-2 text-sm text-white bg-godot-blue hover:bg-blue-600 rounded-lg transition-colors disabled:opacity-50 flex items-center gap-2">
                {loading && <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />}
                {loading ? '修改中...' : '确认修改'}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}

// ====== 头像上传弹窗 ======
function AvatarUploadModal({ isOpen, onClose, onSuccess }: { isOpen: boolean; onClose: () => void; onSuccess: (url: string) => void }) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);
  const user = getAdminUser();

  useEffect(() => {
    if (isOpen) { setSelectedFile(null); setPreview(null); setError(''); }
  }, [isOpen]);

  if (!isOpen) return null;

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError('');
    if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) { setError('仅支持 JPG、PNG、WEBP 格式'); return; }
    if (file.size > 5 * 1024 * 1024) { setError('图片大小不能超过 5MB'); return; }
    setSelectedFile(file);
    const reader = new FileReader();
    reader.onload = (e) => setPreview(e.target?.result as string);
    reader.readAsDataURL(file);
  };

  const handleUpload = async () => {
    if (!selectedFile) return;
    setLoading(true);
    setError('');
    try {
      const url = await uploadAvatar(selectedFile);
      onSuccess(url);
      setTimeout(() => onClose(), 500);
    } catch (err) {
      setError(err instanceof Error ? err.message : '上传失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm" onClick={() => !loading && onClose()}>
      <div className="bg-godot-card border border-gray-700 rounded-xl shadow-2xl w-full max-w-sm p-6 mx-4" onClick={e => e.stopPropagation()}>
        <h3 className="text-lg font-semibold text-white mb-5">更换头像</h3>
        <div className="flex flex-col items-center gap-4">
          <div className="w-28 h-28 rounded-full overflow-hidden border-2 border-gray-600 bg-godot-dark flex items-center justify-center">
            {preview ? (
              <img src={preview} alt="预览" className="w-full h-full object-cover" />
            ) : user?.avatar_url ? (
              <img src={`${process.env.NEXT_PUBLIC_API_URL?.replace('/api', '') || 'http://localhost:8000'}${user.avatar_url}`} alt="头像" className="w-full h-full object-cover" />
            ) : (
              <span className="text-3xl font-bold text-godot-blue">{user?.username?.[0]?.toUpperCase() || 'A'}</span>
            )}
          </div>
          <input ref={fileInputRef} type="file" accept="image/jpeg,image/png,image/webp" onChange={handleFileSelect} className="hidden" />
          <button onClick={() => fileInputRef.current?.click()} className="px-4 py-2 text-sm text-gray-300 hover:text-white bg-godot-dark border border-gray-600 rounded-lg transition-colors">选择图片</button>
          <p className="text-xs text-gray-500">支持 JPG、PNG、WEBP，最大 5MB</p>
          {selectedFile && <p className="text-xs text-gray-400">已选择: {selectedFile.name}</p>}
          {error && <div className="w-full bg-red-500/10 border border-red-500/30 rounded-lg px-3 py-2 text-sm text-red-400 text-center">{error}</div>}
          <div className="flex gap-3 w-full">
            <button onClick={onClose} disabled={loading} className="flex-1 px-4 py-2 text-sm text-gray-400 hover:text-white bg-godot-dark border border-gray-600 rounded-lg transition-colors disabled:opacity-50">取消</button>
            <button onClick={handleUpload} disabled={loading || !selectedFile} className="flex-1 px-4 py-2 text-sm text-white bg-godot-blue hover:bg-blue-600 rounded-lg transition-colors disabled:opacity-50 flex items-center justify-center gap-2">
              {loading && <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />}
              {loading ? '上传中...' : '上传头像'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

// ====== 主布局 ======
export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const [user, setUser] = useState<any>(null);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [mounted, setMounted] = useState(false);
  const [showChangePassword, setShowChangePassword] = useState(false);
  const [showAvatarUpload, setShowAvatarUpload] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem(SIDEBAR_KEY);
    if (saved !== null) setSidebarOpen(saved === 'true');
    setUser(getAdminUser());
    setMounted(true);
  }, []);

  useEffect(() => {
    if (mounted && !isAdminAuthenticated()) router.replace('/login');
  }, [mounted, router]);

  const toggleSidebar = () => {
    const next = !sidebarOpen;
    setSidebarOpen(next);
    localStorage.setItem(SIDEBAR_KEY, String(next));
  };

  const isActive = (path: string) => pathname === path;

  if (!mounted) return null;
  if (!isAdminAuthenticated()) {
    return (
      <div className="min-h-screen bg-godot-darker flex items-center justify-center">
        <div className="w-8 h-8 border-2 border-godot-blue border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-godot-darker flex">
      <aside className={`bg-godot-dark border-r border-gray-700 flex flex-col transition-all shrink-0 ${sidebarOpen ? 'w-56' : 'w-16'}`}>
        <div className="flex items-center justify-between px-4 py-4 border-b border-gray-700">
          {sidebarOpen && <span className="text-white font-semibold text-sm">管理后台</span>}
          <button onClick={toggleSidebar} className="text-gray-400 hover:text-white text-sm">
            {sidebarOpen ? '◀' : '▶'}
          </button>
        </div>
        <nav className="flex-1 px-3 py-4 space-y-1">
          <Link href="/" className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${isActive('/') ? 'bg-godot-blue text-white' : 'text-gray-400 hover:text-white hover:bg-godot-gray'}`}>
            <span>📊</span>{sidebarOpen && <span>仪表盘</span>}
          </Link>
          <Link href="/users" className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${isActive('/users') ? 'bg-godot-blue text-white' : 'text-gray-400 hover:text-white hover:bg-godot-gray'}`}>
            <span>👥</span>{sidebarOpen && <span>用户管理</span>}
          </Link>
          <Link href="/invites" className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${isActive('/invites') ? 'bg-godot-blue text-white' : 'text-gray-400 hover:text-white hover:bg-godot-gray'}`}>
            <span>🎫</span>{sidebarOpen && <span>邀请码</span>}
          </Link>
          <Link href="/memberships" className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${isActive('/memberships') ? 'bg-godot-blue text-white' : 'text-gray-400 hover:text-white hover:bg-godot-gray'}`}>
            <span>💎</span>{sidebarOpen && <span>会员记录</span>}
          </Link>
          <Link href="/feedbacks" className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${isActive('/feedbacks') ? 'bg-godot-blue text-white' : 'text-gray-400 hover:text-white hover:bg-godot-gray'}`}>
            <span>📧</span>{sidebarOpen && <span>问题反馈</span>}
          </Link>
          <Link href="/announcements" className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${isActive('/announcements') ? 'bg-godot-blue text-white' : 'text-gray-400 hover:text-white hover:bg-godot-gray'}`}>
            <span>📢</span>{sidebarOpen && <span>公告管理</span>}
          </Link>
        </nav>
        <div className="p-3 border-t border-gray-700">
          {sidebarOpen && user && (
            <div className="px-3 py-2 mb-2">
              <div className="flex items-center gap-2 mb-1">
                {user.avatar_url ? (
                  <img src={`${process.env.NEXT_PUBLIC_API_URL?.replace('/api', '') || 'http://localhost:8000'}${user.avatar_url}`} alt="头像"
                    className="w-8 h-8 rounded-full object-cover border border-gray-600" />
                ) : (
                  <div className="w-8 h-8 rounded-full bg-godot-blue/20 flex items-center justify-center text-sm font-bold text-godot-blue">
                    {user.username?.[0]?.toUpperCase() || 'A'}
                  </div>
                )}
                <div>
                  <div className="text-xs text-gray-500">管理员</div>
                  <div className="text-sm text-white truncate">{user.username}</div>
                </div>
              </div>
              <div className="flex gap-2 mt-2 px-1">
                <button onClick={() => setShowAvatarUpload(true)} className="text-[11px] text-gray-500 hover:text-godot-blue transition-colors underline">更换头像</button>
                <button onClick={() => setShowChangePassword(true)} className="text-[11px] text-gray-500 hover:text-godot-blue transition-colors underline">修改密码</button>
              </div>
            </div>
          )}
          <button onClick={adminLogout}
            className="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm text-gray-500 hover:text-red-400 hover:bg-red-500/10 transition-colors">
            <span>🚪</span>
            {sidebarOpen && <span>退出登录</span>}
          </button>
        </div>
      </aside>
      <main className="flex-1 overflow-auto min-w-0">
        {children}
      </main>

      <ChangePasswordModal isOpen={showChangePassword} onClose={() => setShowChangePassword(false)} />
      <AvatarUploadModal
        isOpen={showAvatarUpload}
        onClose={() => setShowAvatarUpload(false)}
        onSuccess={(avatarUrl) => {
          const updatedUser = { ...user, avatar_url: avatarUrl };
          localStorage.setItem('admin_user', JSON.stringify(updatedUser));
          setUser(updatedUser);
        }}
      />
    </div>
  );
}
