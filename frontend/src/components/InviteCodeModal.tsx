'use client';

import React, { useState } from 'react';

interface InviteCodeModalProps {
  isOpen: boolean;
  onClose: () => void;
  onApply: (code: string) => Promise<{
    message: string;
    membership_end_date: string;
    membership_days_added: number;
    remaining_days_before?: number;
    new_total_days?: number;
    is_reuse?: boolean;
  }>;
}

export default function InviteCodeModal({ isOpen, onClose, onApply }: InviteCodeModalProps) {
  const [code, setCode] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<{
    message: string;
    membership_end_date: string;
    membership_days_added: number;
    remaining_days_before?: number;
    new_total_days?: number;
    is_reuse?: boolean;
  } | null>(null);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setResult(null);
    const trimmed = code.trim();
    if (!trimmed) {
      setError('请输入邀请码');
      return;
    }
    setLoading(true);
    try {
      const data = await onApply(trimmed);
      setResult(data);
      setCode('');
    } catch (err) {
      setError(err instanceof Error ? err.message : '激活失败');
    } finally {
      setLoading(false);
    }
  };

  const handleClose = () => {
    setResult(null);
    setError('');
    onClose();
  };

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50" onClick={handleClose}>
      <div className="bg-godot-dark rounded-xl p-6 w-full max-w-sm mx-4 border border-gray-700" onClick={e => e.stopPropagation()}>
        <h2 className="text-lg font-semibold text-white mb-2">输入邀请码</h2>
        <p className="text-xs text-gray-400 mb-4">输入有效邀请码以激活或延长会员资格</p>

        {error && (
          <div className="mb-3 bg-red-500/10 border border-red-500/30 rounded-lg px-3 py-2 text-sm text-red-400">{error}</div>
        )}

        {result ? (
          /* 成功结果展示 */
          <div className="mb-4">
            <div className="bg-green-500/10 border border-green-500/30 rounded-lg p-4 mb-3">
              <div className="flex items-center gap-2 mb-2">
                <span className="text-green-400 text-lg">✓</span>
                <span className="text-green-400 font-medium">{result.message}</span>
              </div>
              {result.is_reuse ? (
                /* 重复使用 - 叠加详情 */
                <div className="space-y-1.5 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-400">原有剩余天数</span>
                    <span className="text-gray-300">{result.remaining_days_before} 天</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-400">本次叠加天数</span>
                    <span className="text-godot-blue font-medium">+{result.membership_days_added} 天</span>
                  </div>
                  <div className="border-t border-gray-700 my-1.5" />
                  <div className="flex justify-between">
                    <span className="text-gray-400">新总天数</span>
                    <span className="text-white font-semibold">{result.new_total_days} 天</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-400">新到期日期</span>
                    <span className="text-white">{new Date(result.membership_end_date).toLocaleDateString('zh-CN')}</span>
                  </div>
                </div>
              ) : (
                /* 首次激活 */
                <div className="space-y-1 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-400">激活天数</span>
                    <span className="text-godot-blue font-medium">{result.membership_days_added} 天</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-400">到期日期</span>
                    <span className="text-white">{new Date(result.membership_end_date).toLocaleDateString('zh-CN')}</span>
                  </div>
                </div>
              )}
            </div>
            <button
              onClick={handleClose}
              className="w-full py-2.5 bg-godot-blue hover:bg-blue-600 text-white rounded-lg text-sm font-medium transition-colors"
            >
              完成
            </button>
          </div>
        ) : (
          /* 输入表单 */
          <form onSubmit={handleSubmit} className="space-y-4">
            <input
              type="text"
              value={code}
              onChange={e => setCode(e.target.value.toUpperCase())}
              placeholder="输入邀请码，如 GODOT-XXXX"
              className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2.5 text-white text-sm font-mono focus:outline-none focus:border-godot-blue"
              disabled={loading}
              autoFocus
            />
            <div className="flex gap-3">
              <button
                type="submit"
                disabled={loading}
                className="flex-1 py-2.5 bg-godot-blue hover:bg-blue-600 disabled:opacity-50 rounded-lg text-white text-sm font-medium transition-colors"
              >
                {loading ? '验证中...' : '激活'}
              </button>
              <button
                type="button"
                onClick={handleClose}
                className="flex-1 py-2.5 bg-godot-gray hover:bg-gray-600 rounded-lg text-white text-sm font-medium transition-colors"
              >
                取消
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}
