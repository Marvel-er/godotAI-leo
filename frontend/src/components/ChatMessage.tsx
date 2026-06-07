'use client';

import React, { memo, useState } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import MarkdownRenderer from './MarkdownRenderer';
import { GodotLogo } from './Icons';
import { exportMessage } from '@/lib/api';

interface ChatMessageProps {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp?: string;
  isStreaming?: boolean;
  messageId?: string;
}

const ChatMessage = memo(function ChatMessage({ role, content, timestamp, isStreaming, messageId }: ChatMessageProps) {
  const [copied, setCopied] = useState(false);
  const [showExportMenu, setShowExportMenu] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [exportError, setExportError] = useState('');

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      const textArea = document.createElement('textarea');
      textArea.value = content;
      textArea.style.position = 'fixed';
      textArea.style.left = '-9999px';
      document.body.appendChild(textArea);
      textArea.select();
      document.execCommand('copy');
      document.body.removeChild(textArea);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleExport = async (format: 'pdf' | 'md') => {
    if (!messageId) {
      setExportError('消息ID不可用，请刷新页面后重试');
      return;
    }
    setExporting(true);
    setShowExportMenu(false);
    setExportError('');
    try {
      const blob = await exportMessage(messageId, format);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      const ext = format === 'pdf' ? 'pdf' : 'md';
      a.href = url;
      a.download = `GodotAI_${new Date().toISOString().slice(0, 10)}.${ext}`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch (err) {
      const msg = err instanceof Error ? err.message : '导出失败';
      console.error('导出失败:', msg);
      setExportError(msg);
    } finally {
      setExporting(false);
    }
  };

  return (
    <div className={`flex gap-4 py-4 ${role === 'user' ? 'justify-end' : ''}`}>
      {role === 'assistant' && (
        <div className="flex-shrink-0 w-8 h-8 rounded-lg overflow-hidden">
          <img src="/assets/godot-assistant-avatar.png" alt="AI助手" className="w-full h-full object-cover" onError={(e) => { (e.target as HTMLImageElement).style.display = 'none'; }} />
        </div>
      )}

      <div className="flex flex-col gap-2 max-w-[80%]">
        <div
          className={`rounded-2xl px-4 py-3 overflow-hidden ${
            role === 'user'
              ? 'bg-godot-blue text-white'
              : 'bg-godot-gray text-gray-100'
          }`}
        >
          {role === 'assistant' ? (
            <MarkdownRenderer content={content} isStreaming={isStreaming} />
          ) : (
            <div className="whitespace-pre-wrap">{content}</div>
          )}
        </div>

        {role === 'assistant' && content && !isStreaming && (
          <div className="flex items-center justify-between px-1">
            <button
              onClick={handleCopy}
              className="flex items-center gap-1.5 text-xs text-gray-500 hover:text-gray-300 transition-colors cursor-pointer group"
              title="复制回答"
            >
              {copied ? (
                <>
                  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-3.5 h-3.5 text-green-400">
                    <polyline points="20 6 9 17 4 12"></polyline>
                  </svg>
                  <span className="text-green-400">已复制</span>
                </>
              ) : (
                <>
                  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-3.5 h-3.5 group-hover:text-gray-300 transition-colors">
                    <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
                    <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
                  </svg>
                  <span>复制</span>
                </>
              )}
            </button>
            {messageId && (
              <div className="relative">
                <button
                  onClick={() => setShowExportMenu(!showExportMenu)}
                  disabled={exporting}
                  className="flex items-center gap-1 text-xs text-gray-500 hover:text-gray-300 transition-colors disabled:opacity-50"
                  title="导出回答"
                >
                  {exporting ? (
                    <div className="w-3 h-3 border border-gray-400 border-t-transparent rounded-full animate-spin" />
                  ) : (
                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-3.5 h-3.5">
                      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                      <polyline points="7 10 12 15 17 10"></polyline>
                      <line x1="12" y1="15" x2="12" y2="3"></line>
                    </svg>
                  )}
                  <span>{exporting ? '导出中...' : '导出'}</span>
                </button>
                {showExportMenu && (
                  <div className="absolute bottom-full left-0 mb-1 bg-godot-dark border border-gray-600 rounded-lg shadow-xl py-1 min-w-[120px] z-10">
                    <button
                      onClick={() => handleExport('pdf')}
                      className="w-full text-left px-3 py-1.5 text-xs text-gray-300 hover:bg-gray-700 hover:text-white flex items-center gap-2"
                    >
                      <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="w-3.5 h-3.5 text-red-400"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>
                      PDF 格式
                    </button>
                    <button
                      onClick={() => handleExport('md')}
                      className="w-full text-left px-3 py-1.5 text-xs text-gray-300 hover:bg-gray-700 hover:text-white flex items-center gap-2"
                    >
                      <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="w-3.5 h-3.5 text-blue-400"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>
                      Markdown 格式
                    </button>
                  </div>
                )}
              </div>
            )}
            <span className="text-xs text-gray-500">回答完成</span>
            {exportError && (
              <span className="text-xs text-red-400 ml-2" title={exportError}>
                ⚠ {exportError.length > 30 ? exportError.slice(0, 30) + '...' : exportError}
              </span>
            )}
          </div>
        )}
      </div>

      {role === 'user' && (
        <div className="flex-shrink-0 w-8 h-8 rounded-lg bg-godot-light flex items-center justify-center">
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5 text-white">
            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
            <circle cx="12" cy="7" r="4"></circle>
          </svg>
        </div>
      )}
    </div>
  );
});

export default ChatMessage;

export function TypingIndicator() {
  return (
    <div className="flex gap-4 py-4">
      <div className="flex-shrink-0 w-8 h-8 rounded-lg overflow-hidden">
        <img src="/assets/godot-assistant-avatar.png" alt="AI助手" className="w-full h-full object-cover" onError={(e) => { (e.target as HTMLImageElement).style.display = 'none'; }} />
      </div>
      <div className="bg-godot-gray rounded-2xl px-4 py-3 flex items-center gap-1">
        <span className="typing-dot w-2 h-2 bg-gray-400 rounded-full"></span>
        <span className="typing-dot w-2 h-2 bg-gray-400 rounded-full"></span>
        <span className="typing-dot w-2 h-2 bg-gray-400 rounded-full"></span>
      </div>
    </div>
  );
}

export function WelcomeMessage() {
  return (
    <div className="flex flex-col items-center justify-center h-full text-center px-4">
      <div className="w-20 h-20 rounded-2xl overflow-hidden mb-6">
        <img src="/assets/godot-assistant-avatar.png" alt="AI助手" className="w-full h-full object-cover" onError={(e) => { (e.target as HTMLImageElement).style.display = 'none'; }} />
      </div>
      <h2 className="text-2xl font-bold text-white mb-3">
        Godot游戏开发智能助手
      </h2>
      <p className="text-gray-400 max-w-md mb-8">
        我是你的Godot游戏开发助手，可以帮助你解答关于Godot引擎的任何问题，包括GDScript编程、场景设计、物理系统、UI开发等。
      </p>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-w-lg w-full">
        {[
          { text: '如何创建一个2D角色控制器？', icon: '🎮' },
          { text: '解释GDScript中的信号系统', icon: '📡' },
          { text: '如何优化游戏性能？', icon: '⚡' },
          { text: 'UI布局最佳实践', icon: '🎨' },
        ].map((suggestion, index) => (
          <div
            key={index}
            className="bg-godot-gray hover:bg-godot-light rounded-xl p-4 cursor-pointer transition-colors text-left"
          >
            <span className="text-lg mb-2 block">{suggestion.icon}</span>
            <span className="text-sm text-gray-300">{suggestion.text}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
