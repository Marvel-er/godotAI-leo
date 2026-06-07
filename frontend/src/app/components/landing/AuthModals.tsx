'use client';

import React, { useState, useEffect } from 'react';
import { X, Eye, EyeOff, Loader2, User, Lock, Mail, KeyRound } from 'lucide-react';

type AuthMode = 'login' | 'register';

interface AuthModalsProps {
  mode: AuthMode;
  isOpen: boolean;
  onClose: () => void;
  onSwitchMode: (mode: AuthMode) => void;
  onSuccess: () => void;
  onLogin: (username: string, password: string) => Promise<void>;
  onRegister: (username: string, password: string, email: string, inviteCode: string) => Promise<void>;
}

interface FormErrors {
  username?: string;
  password?: string;
  confirmPassword?: string;
  email?: string;
  inviteCode?: string;
}

export default function AuthModals({
  mode,
  isOpen,
  onClose,
  onSwitchMode,
  onSuccess,
  onLogin,
  onRegister,
}: AuthModalsProps) {
  // Login form state
  const [loginUsername, setLoginUsername] = useState('');
  const [loginPassword, setLoginPassword] = useState('');

  // Register form state
  const [regUsername, setRegUsername] = useState('');
  const [regPassword, setRegPassword] = useState('');
  const [regConfirmPassword, setRegConfirmPassword] = useState('');
  const [regEmail, setRegEmail] = useState('');
  const [regInviteCode, setRegInviteCode] = useState('');

  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [errors, setErrors] = useState<FormErrors>({});
  const [submitError, setSubmitError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  // Reset form when modal opens or mode changes
  useEffect(() => {
    if (isOpen) {
      setLoginUsername('');
      setLoginPassword('');
      setRegUsername('');
      setRegPassword('');
      setRegConfirmPassword('');
      setRegEmail('');
      setRegInviteCode('');
      setShowPassword(false);
      setShowConfirmPassword(false);
      setErrors({});
      setSubmitError('');
      setIsLoading(false);
    }
  }, [isOpen, mode]);

  // Lock body scroll when open
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = '';
    }
    return () => {
      document.body.style.overflow = '';
    };
  }, [isOpen]);

  if (!isOpen) return null;

  // ---- Validation ----
  const validateLogin = (): boolean => {
    const newErrors: FormErrors = {};
    if (!loginUsername.trim()) {
      newErrors.username = '请输入用户名';
    }
    if (!loginPassword) {
      newErrors.password = '请输入密码';
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const validateRegister = (): boolean => {
    const newErrors: FormErrors = {};
    if (!regUsername.trim()) {
      newErrors.username = '请输入用户名';
    } else if (regUsername.trim().length < 3) {
      newErrors.username = '用户名至少 3 个字符';
    } else if (regUsername.trim().length > 20) {
      newErrors.username = '用户名不能超过 20 个字符';
    }
    if (!regPassword) {
      newErrors.password = '请输入密码';
    } else if (regPassword.length < 6) {
      newErrors.password = '密码至少 6 个字符';
    }
    if (!regConfirmPassword) {
      newErrors.confirmPassword = '请确认密码';
    } else if (regPassword !== regConfirmPassword) {
      newErrors.confirmPassword = '两次输入的密码不一致';
    }
    if (regEmail && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(regEmail)) {
      newErrors.email = '请输入有效的邮箱地址';
    }
    if (!regInviteCode.trim()) {
      newErrors.inviteCode = '请输入邀请码';
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  // ---- Submit ----
  const handleLoginSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitError('');
    if (!validateLogin()) return;
    setIsLoading(true);
    try {
      await onLogin(loginUsername.trim(), loginPassword);
      onSuccess();
    } catch (err: any) {
      setSubmitError(err.message || '登录失败，请重试');
    } finally {
      setIsLoading(false);
    }
  };

  const handleRegisterSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitError('');
    if (!validateRegister()) return;
    setIsLoading(true);
    try {
      await onRegister(regUsername.trim(), regPassword, regEmail.trim(), regInviteCode.trim());
      onSuccess();
    } catch (err: any) {
      setSubmitError(err.message || '注册失败，请重试');
    } finally {
      setIsLoading(false);
    }
  };

  // ---- Input helper ----
  const inputClass = (field?: string) =>
    `w-full bg-[#0f1419] border ${
      field && errors[field as keyof FormErrors] ? 'border-red-500/60' : 'border-gray-700'
    } rounded-lg px-4 py-2.5 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-[#478cbf] transition-colors`;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm px-4"
      onClick={onClose}
    >
      <div
        className="bg-[#1a1d22] border border-gray-800 rounded-2xl max-w-md w-full p-8 relative"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Close */}
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-gray-500 hover:text-white transition-colors"
        >
          <X size={20} />
        </button>

        {/* Header */}
        <div className="mb-6">
          <h2 className="text-2xl font-bold text-white">
            {mode === 'login' ? '登录账号' : '注册账号'}
          </h2>
          <p className="text-sm text-gray-400 mt-1">
            {mode === 'login'
              ? '欢迎回来，请输入你的账号信息'
              : '创建账号，开始使用 GodotAI 智能助手'}
          </p>
        </div>

        {/* Error banner */}
        {submitError && (
          <div className="mb-4 px-4 py-2.5 bg-red-500/10 border border-red-500/30 rounded-lg text-sm text-red-400">
            {submitError}
          </div>
        )}

        {mode === 'login' ? (
          /* ============ LOGIN FORM ============ */
          <form onSubmit={handleLoginSubmit} className="space-y-4">
            {/* Username */}
            <div>
              <label className="block text-sm text-gray-300 mb-1.5">用户名</label>
              <div className="relative">
                <User size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-gray-500" />
                <input
                  type="text"
                  value={loginUsername}
                  onChange={(e) => {
                    setLoginUsername(e.target.value);
                    if (errors.username) setErrors((p) => ({ ...p, username: undefined }));
                  }}
                  placeholder="请输入用户名"
                  className={`${inputClass('username')} pl-10`}
                  autoComplete="username"
                />
              </div>
              {errors.username && (
                <p className="text-xs text-red-400 mt-1">{errors.username}</p>
              )}
            </div>

            {/* Password */}
            <div>
              <label className="block text-sm text-gray-300 mb-1.5">密码</label>
              <div className="relative">
                <Lock size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-gray-500" />
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={loginPassword}
                  onChange={(e) => {
                    setLoginPassword(e.target.value);
                    if (errors.password) setErrors((p) => ({ ...p, password: undefined }));
                  }}
                  placeholder="请输入密码"
                  className={`${inputClass('password')} pl-10 pr-10`}
                  autoComplete="current-password"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-300 transition-colors"
                >
                  {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
              {errors.password && (
                <p className="text-xs text-red-400 mt-1">{errors.password}</p>
              )}
            </div>

            {/* Forgot password */}
            <div className="flex justify-end">
              <button
                type="button"
                className="text-xs text-[#478cbf] hover:text-[#5a9fd4] transition-colors"
              >
                忘记密码？
              </button>
            </div>

            {/* Submit */}
            <button
              type="submit"
              disabled={isLoading}
              className="w-full py-2.5 bg-[#478cbf] hover:bg-[#3a7aab] disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium rounded-lg transition-colors flex items-center justify-center gap-2"
            >
              {isLoading ? (
                <>
                  <Loader2 size={16} className="animate-spin" />
                  登录中...
                </>
              ) : (
                '登录'
              )}
            </button>

            {/* Switch to register */}
            <p className="text-center text-sm text-gray-400">
              还没有账号？{' '}
              <button
                type="button"
                onClick={() => onSwitchMode('register')}
                className="text-[#478cbf] hover:text-[#5a9fd4] transition-colors"
              >
                立即注册
              </button>
            </p>
          </form>
        ) : (
          /* ============ REGISTER FORM ============ */
          <form onSubmit={handleRegisterSubmit} className="space-y-4">
            {/* Username */}
            <div>
              <label className="block text-sm text-gray-300 mb-1.5">用户名</label>
              <div className="relative">
                <User size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-gray-500" />
                <input
                  type="text"
                  value={regUsername}
                  onChange={(e) => {
                    setRegUsername(e.target.value);
                    if (errors.username) setErrors((p) => ({ ...p, username: undefined }));
                  }}
                  placeholder="请输入用户名（3-20 个字符）"
                  className={`${inputClass('username')} pl-10`}
                  autoComplete="username"
                />
              </div>
              {errors.username && (
                <p className="text-xs text-red-400 mt-1">{errors.username}</p>
              )}
            </div>

            {/* Password */}
            <div>
              <label className="block text-sm text-gray-300 mb-1.5">密码</label>
              <div className="relative">
                <Lock size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-gray-500" />
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={regPassword}
                  onChange={(e) => {
                    setRegPassword(e.target.value);
                    if (errors.password) setErrors((p) => ({ ...p, password: undefined }));
                  }}
                  placeholder="请输入密码（至少 6 个字符）"
                  className={`${inputClass('password')} pl-10 pr-10`}
                  autoComplete="new-password"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-300 transition-colors"
                >
                  {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
              {errors.password && (
                <p className="text-xs text-red-400 mt-1">{errors.password}</p>
              )}
            </div>

            {/* Confirm Password */}
            <div>
              <label className="block text-sm text-gray-300 mb-1.5">确认密码</label>
              <div className="relative">
                <Lock size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-gray-500" />
                <input
                  type={showConfirmPassword ? 'text' : 'password'}
                  value={regConfirmPassword}
                  onChange={(e) => {
                    setRegConfirmPassword(e.target.value);
                    if (errors.confirmPassword) setErrors((p) => ({ ...p, confirmPassword: undefined }));
                  }}
                  placeholder="请再次输入密码"
                  className={`${inputClass('confirmPassword')} pl-10 pr-10`}
                  autoComplete="new-password"
                />
                <button
                  type="button"
                  onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-300 transition-colors"
                >
                  {showConfirmPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
              {errors.confirmPassword && (
                <p className="text-xs text-red-400 mt-1">{errors.confirmPassword}</p>
              )}
            </div>

            {/* Email (optional) */}
            <div>
              <label className="block text-sm text-gray-300 mb-1.5">
                邮箱 <span className="text-gray-600">（可选）</span>
              </label>
              <div className="relative">
                <Mail size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-gray-500" />
                <input
                  type="email"
                  value={regEmail}
                  onChange={(e) => {
                    setRegEmail(e.target.value);
                    if (errors.email) setErrors((p) => ({ ...p, email: undefined }));
                  }}
                  placeholder="请输入邮箱地址"
                  className={`${inputClass('email')} pl-10`}
                  autoComplete="email"
                />
              </div>
              {errors.email && (
                <p className="text-xs text-red-400 mt-1">{errors.email}</p>
              )}
            </div>

            {/* Invite Code */}
            <div>
              <label className="block text-sm text-gray-300 mb-1.5">邀请码</label>
              <div className="relative">
                <KeyRound size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-gray-500" />
                <input
                  type="text"
                  value={regInviteCode}
                  onChange={(e) => {
                    setRegInviteCode(e.target.value);
                    if (errors.inviteCode) setErrors((p) => ({ ...p, inviteCode: undefined }));
                  }}
                  placeholder="请输入邀请码"
                  className={`${inputClass('inviteCode')} pl-10`}
                />
              </div>
              {errors.inviteCode && (
                <p className="text-xs text-red-400 mt-1">{errors.inviteCode}</p>
              )}
            </div>

            {/* Submit */}
            <button
              type="submit"
              disabled={isLoading}
              className="w-full py-2.5 bg-[#478cbf] hover:bg-[#3a7aab] disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium rounded-lg transition-colors flex items-center justify-center gap-2"
            >
              {isLoading ? (
                <>
                  <Loader2 size={16} className="animate-spin" />
                  注册中...
                </>
              ) : (
                '注册'
              )}
            </button>

            {/* Switch to login */}
            <p className="text-center text-sm text-gray-400">
              已有账号？{' '}
              <button
                type="button"
                onClick={() => onSwitchMode('login')}
                className="text-[#478cbf] hover:text-[#5a9fd4] transition-colors"
              >
                立即登录
              </button>
            </p>
          </form>
        )}
      </div>
    </div>
  );
}
