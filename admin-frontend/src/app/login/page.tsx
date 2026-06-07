'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { adminLogin, isAdminAuthenticated } from '@/lib/api';

export default function AdminLoginPage() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [checkDone, setCheckDone] = useState(false);
  const router = useRouter();

  useEffect(() => {
    if (isAdminAuthenticated()) {
      router.push('/');
    } else {
      setCheckDone(true);
    }
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await adminLogin(username.trim(), password);
      router.push('/');
    } catch (err) {
      setError(err instanceof Error ? err.message : '登录失败');
    } finally {
      setLoading(false);
    }
  };

  if (!checkDone) {
    return (
      <div className="min-h-screen bg-godot-darker flex items-center justify-center">
        <div className="w-8 h-8 border-2 border-godot-blue border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-godot-darker flex items-center justify-center px-4">
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <h1 className="text-2xl font-bold text-white mb-2">管理后台</h1>
          <p className="text-sm text-gray-400">Godot游戏开发智能助手</p>
        </div>
        <form onSubmit={handleSubmit} className="bg-godot-dark rounded-xl p-6 space-y-4 border border-gray-700">
          {error && (
            <div className="bg-red-500/10 border border-red-500/30 rounded-lg px-4 py-2.5 text-sm text-red-400">{error}</div>
          )}
          <div>
            <label className="block text-xs text-gray-400 mb-1.5">管理员用户名</label>
            <input type="text" value={username} onChange={e => setUsername(e.target.value)}
              className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-godot-blue" placeholder="请输入管理员用户名" disabled={loading} maxLength={50} />
          </div>
          <div>
            <label className="block text-xs text-gray-400 mb-1.5">密码</label>
            <input type="password" value={password} onChange={e => setPassword(e.target.value)}
              className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-godot-blue" placeholder="请输入密码" disabled={loading} maxLength={128} />
          </div>
          <button type="submit" disabled={loading}
            className="w-full py-2.5 bg-godot-blue hover:bg-blue-600 disabled:opacity-50 rounded-lg text-white font-medium transition-colors">
            {loading ? '正在登录...' : '登录'}
          </button>
        </form>
        <div className="text-center mt-4">
          <Link href="/" className="text-xs text-gray-500 hover:text-gray-400 transition-colors">
            ← 返回主站
          </Link>
        </div>
      </div>
    </div>
  );
}
