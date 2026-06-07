'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuth } from '@/contexts/AuthContext';

export default function LoginPage() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login, isLoggedIn } = useAuth();
  const router = useRouter();

  React.useEffect(() => {
    if (isLoggedIn) {
      router.push('/');
    }
  }, [isLoggedIn, router]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    if (!username.trim() || !password.trim()) {
      setError('请输入用户名和密码');
      return;
    }

    setLoading(true);
    try {
      await login(username.trim(), password);
      router.push('/');
    } catch (err) {
      setError(err instanceof Error ? err.message : '登录失败，请重试');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-godot-darker flex items-center justify-center px-4">
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <h1 className="text-2xl font-bold text-white mb-2">Godot游戏开发智能助手</h1>
          <p className="text-sm text-gray-400">登录您的账户</p>
        </div>

        <form onSubmit={handleSubmit} className="bg-godot-dark rounded-xl p-6 space-y-4 border border-gray-700">
          {error && (
            <div className="bg-red-500/10 border border-red-500/30 rounded-lg px-4 py-2.5 text-sm text-red-400">
              {error}
            </div>
          )}

          <div>
            <label className="block text-xs text-gray-400 mb-1.5">用户名</label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm
                placeholder-gray-500 focus:outline-none focus:border-godot-blue transition-colors"
              placeholder="请输入用户名"
              autoComplete="username"
              disabled={loading}
            />
          </div>

          <div>
            <label className="block text-xs text-gray-400 mb-1.5">密码</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm
                placeholder-gray-500 focus:outline-none focus:border-godot-blue transition-colors"
              placeholder="请输入密码"
              autoComplete="current-password"
              disabled={loading}
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 bg-godot-blue hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed
              rounded-lg text-white font-medium transition-colors"
          >
            {loading ? '正在登录...' : '登录'}
          </button>

          <p className="text-center text-xs text-gray-500">
            还没有账户？{' '}
            <Link href="/register" className="text-godot-blue hover:underline">
              立即注册
            </Link>
          </p>
        </form>
      </div>
    </div>
  );
}
