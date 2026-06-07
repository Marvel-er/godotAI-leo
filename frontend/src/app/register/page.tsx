'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuth } from '@/contexts/AuthContext';

export default function RegisterPage() {
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [inviteCode, setInviteCode] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { register, isLoggedIn } = useAuth();
  const router = useRouter();

  React.useEffect(() => {
    if (isLoggedIn) {
      router.push('/');
    }
  }, [isLoggedIn, router]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    if (!username.trim()) {
      setError('请输入用户名');
      return;
    }
    if (username.trim().length < 2) {
      setError('用户名至少2个字符');
      return;
    }
    if (!email.trim()) {
      setError('请输入邮箱地址');
      return;
    }
    if (!/^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/.test(email.trim())) {
      setError('邮箱格式不正确');
      return;
    }
    if (!inviteCode.trim()) {
      setError('请输入邀请码');
      return;
    }
    if (password.length < 6) {
      setError('密码长度至少6位');
      return;
    }
    if (!/[a-zA-Z]/.test(password)) {
      setError('密码必须包含至少一个字母');
      return;
    }
    if (!/\d/.test(password)) {
      setError('密码必须包含至少一个数字');
      return;
    }
    if (password !== confirmPassword) {
      setError('两次输入的密码不一致');
      return;
    }

    setLoading(true);
    try {
      await register(username.trim(), password, email.trim(), inviteCode.trim().toUpperCase());
      router.push('/');
    } catch (err) {
      setError(err instanceof Error ? err.message : '注册失败，请重试');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-godot-darker flex items-center justify-center px-4">
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <h1 className="text-2xl font-bold text-white mb-2">Godot游戏开发智能助手</h1>
          <p className="text-sm text-gray-400">创建新账户</p>
        </div>

        <form onSubmit={handleSubmit} className="bg-godot-dark rounded-xl p-6 space-y-4 border border-gray-700">
          {error && (
            <div className="bg-red-500/10 border border-red-500/30 rounded-lg px-4 py-2.5 text-sm text-red-400">
              {error}
            </div>
          )}

          <div>
            <label className="block text-xs text-gray-400 mb-1.5">
              用户名 <span className="text-red-400">*</span>
            </label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm
                placeholder-gray-500 focus:outline-none focus:border-godot-blue transition-colors"
              placeholder="请输入用户名（2-50个字符）"
              autoComplete="username"
              disabled={loading}
            />
          </div>

          <div>
            <label className="block text-xs text-gray-400 mb-1.5">
              邮箱 <span className="text-red-400">*</span>
            </label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm
                placeholder-gray-500 focus:outline-none focus:border-godot-blue transition-colors"
              placeholder="请输入邮箱"
              autoComplete="email"
              disabled={loading}
            />
          </div>

          <div>
            <label className="block text-xs text-gray-400 mb-1.5">
              邀请码 <span className="text-red-400">*</span>
            </label>
            <input
              type="text"
              value={inviteCode}
              onChange={(e) => setInviteCode(e.target.value.toUpperCase())}
              className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm font-mono
                placeholder-gray-500 focus:outline-none focus:border-godot-blue transition-colors"
              placeholder="请输入邀请码，如 GODOT-XXXX"
              autoComplete="off"
              disabled={loading}
            />
          </div>

          <div>
            <label className="block text-xs text-gray-400 mb-1.5">
              密码 <span className="text-red-400">*</span>
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm
                placeholder-gray-500 focus:outline-none focus:border-godot-blue transition-colors"
              placeholder="至少6位，包含字母和数字"
              autoComplete="new-password"
              disabled={loading}
            />
          </div>

          <div>
            <label className="block text-xs text-gray-400 mb-1.5">
              确认密码 <span className="text-red-400">*</span>
            </label>
            <input
              type="password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2 text-white text-sm
                placeholder-gray-500 focus:outline-none focus:border-godot-blue transition-colors"
              placeholder="再次输入密码"
              autoComplete="new-password"
              disabled={loading}
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 bg-godot-blue hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed
              rounded-lg text-white font-medium transition-colors"
          >
            {loading ? '正在注册...' : '注册'}
          </button>

          <p className="text-center text-xs text-gray-500">
            已有账户？{' '}
            <Link href="/login" className="text-godot-blue hover:underline">
              立即登录
            </Link>
          </p>
        </form>
      </div>
    </div>
  );
}
