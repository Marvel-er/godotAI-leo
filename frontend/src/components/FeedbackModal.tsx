'use client';

import React, { useState } from 'react';
import { API_BASE } from '@/lib/api';
import { getToken } from '@/lib/auth';

interface FeedbackModalProps {
  isOpen: boolean;
  onClose: () => void;
}

const FEEDBACK_TYPES = [
  { key: 'bug', label: '功能异常', icon: '🐛' },
  { key: 'ui', label: '界面问题', icon: '🖥️' },
  { key: 'suggestion', label: '功能建议', icon: '💡' },
  { key: 'other', label: '其他问题', icon: '📝' },
];

export default function FeedbackModal({ isOpen, onClose }: FeedbackModalProps) {
  const [feedbackType, setFeedbackType] = useState('bug');
  const [content, setContent] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = async () => {
    if (content.trim().length < 5) {
      setError('问题描述至少需要5个字符');
      return;
    }
    if (content.trim().length > 2000) {
      setError('问题描述不能超过2000个字符');
      return;
    }

    setSubmitting(true);
    setError(null);

    try {
      const token = getToken();
      const res = await fetch(`${API_BASE}/feedback`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({ feedback_type: feedbackType, content: content.trim() }),
      });

      if (!res.ok) {
        const data = await res.json();
        throw new Error(data.detail || '提交失败');
      }

      setSuccess(true);
      setTimeout(() => {
        onClose();
        setSuccess(false);
        setContent('');
        setFeedbackType('bug');
      }, 1500);
    } catch (e: any) {
      setError(e.message || '提交失败，请稍后重试');
    } finally {
      setSubmitting(false);
    }
  };

  const handleClose = () => {
    onClose();
    setError(null);
    setSuccess(false);
  };

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50" onClick={handleClose}>
      <div
        className="bg-godot-dark rounded-xl p-6 border border-gray-700 w-full max-w-md mx-4"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between mb-5">
          <h3 className="text-lg font-semibold text-white">问题反馈</h3>
          <button onClick={handleClose} className="p-1 hover:bg-godot-gray rounded-lg transition-colors text-gray-400 hover:text-white">
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {success ? (
          <div className="py-8 text-center">
            <div className="text-4xl mb-3">✅</div>
            <p className="text-green-400 font-medium">反馈提交成功！</p>
            <p className="text-gray-500 text-sm mt-1">感谢您的反馈，我们会尽快处理</p>
          </div>
        ) : (
          <>
            {/* Feedback Type */}
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-300 mb-2">问题类型</label>
              <div className="grid grid-cols-2 gap-2">
                {FEEDBACK_TYPES.map((t) => (
                  <button
                    key={t.key}
                    onClick={() => setFeedbackType(t.key)}
                    className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm transition-colors border ${
                      feedbackType === t.key
                        ? 'bg-godot-blue/20 border-godot-blue text-white'
                        : 'bg-godot-gray/50 border-gray-600 text-gray-400 hover:text-white hover:border-gray-500'
                    }`}
                  >
                    <span>{t.icon}</span>
                    <span>{t.label}</span>
                  </button>
                ))}
              </div>
            </div>

            {/* Content */}
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-300 mb-2">
                问题描述 <span className="text-gray-500">({content.length}/2000)</span>
              </label>
              <textarea
                value={content}
                onChange={(e) => setContent(e.target.value)}
                placeholder="请详细描述您遇到的问题或建议..."
                rows={5}
                maxLength={2000}
                className="w-full px-3 py-2 bg-godot-gray border border-gray-600 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-godot-blue resize-none"
              />
            </div>

            {/* Error */}
            {error && (
              <div className="mb-4 bg-red-500/10 border border-red-500/30 rounded-lg px-3 py-2 text-sm text-red-400">
                {error}
              </div>
            )}

            {/* Actions */}
            <div className="flex justify-end gap-3">
              <button
                onClick={handleClose}
                className="px-4 py-2 text-gray-400 hover:text-white transition-colors"
              >
                取消
              </button>
              <button
                onClick={handleSubmit}
                disabled={submitting || content.trim().length < 5}
                className="px-5 py-2 bg-godot-blue hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed text-white rounded-lg transition-colors"
              >
                {submitting ? '提交中...' : '提交反馈'}
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
