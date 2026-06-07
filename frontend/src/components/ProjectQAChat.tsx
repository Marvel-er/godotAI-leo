'use client';

import React, { useState, useRef, useEffect, useCallback } from 'react';
import { streamProjectChat, GodotProject, fetchProjectChatHistory, clearProjectChatHistory } from '@/lib/projects';
import { exportToMarkdown, exportToPDF } from '@/lib/chatExport';
import MarkdownRenderer from './MarkdownRenderer';
import { SendIcon, FolderIcon, ArrowLeftIcon, BotIcon, UserIcon, LoadingIcon, ChevronUpDownIcon, SparklesIcon } from './Icons';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp?: string;
}

interface ModelInfo {
  id?: string;
  provider: string;
  model_name: string;
  api_base?: string;
  is_active: boolean;
}

interface TokenUsage {
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
}

interface TokenHistoryEntry {
  id: string;
  timestamp: string;
  model_name: string;
  question: string;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
}

interface ProjectQAChatProps {
  project: GodotProject;
  onBack: () => void;
  onOpenGraph?: () => void;
  modelProvider?: string;
  activeConfig?: any;
  availableModels?: ModelInfo[];
  tokenUsage?: TokenUsage;
  onModelChange?: (provider: string, modelName: string) => void;
  onTokenUpdate?: (usage: TokenUsage) => void;
}

const SUGGESTED_QUESTIONS = [
  "分析这个项目的整体架构和代码结构",
  "有哪些性能可以优化的地方？",
  "帮我检查代码中可能存在的错误或问题",
  "这个游戏的核心玩法逻辑是怎样的？",
  "如何给项目添加新功能？",
  "项目使用了哪些Godot引擎特性？"
];

const STORAGE_KEY_TOKEN_HISTORY = 'godot_qa_token_history';

export default function ProjectQAChat({
  project,
  onBack,
  onOpenGraph,
  modelProvider,
  activeConfig,
  availableModels = [],
  tokenUsage,
  onModelChange,
  onTokenUpdate,
}: ProjectQAChatProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  const [isLoadingHistory, setIsLoadingHistory] = useState(false);
  const [historyLoaded, setHistoryLoaded] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [showSearch, setShowSearch] = useState(false);
  const [showModelDropdown, setShowModelDropdown] = useState(false);
  const [copiedMsgId, setCopiedMsgId] = useState<string | null>(null);
  const [showTokenHistory, setShowTokenHistory] = useState(false);
  const [exportStatus, setExportStatus] = useState<'idle' | 'exporting' | 'success' | 'error'>('idle');
  const [exportFormat, setExportFormat] = useState<'md' | 'pdf' | null>(null);
  const [tokenHistory, setTokenHistory] = useState<TokenHistoryEntry[]>([]);
  const [currentTokenUsage, setCurrentTokenUsage] = useState<TokenUsage>({ input_tokens: 0, output_tokens: 0, total_tokens: 0 });
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const streamControllerRef = useRef<AbortController | null>(null);
  const dropdownRef = useRef<HTMLDivElement>(null);

  // 使用 ref 缓存最新的模型配置，避免闭包捕获旧值
  const modelProviderRef = useRef(modelProvider);
  const activeConfigRef = useRef(activeConfig);
  useEffect(() => { modelProviderRef.current = modelProvider; }, [modelProvider]);
  useEffect(() => { activeConfigRef.current = activeConfig; }, [activeConfig]);

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, scrollToBottom]);

  // 点击外部关闭下拉
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setShowModelDropdown(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // 加载 token 历史记录
  useEffect(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY_TOKEN_HISTORY);
      if (saved) {
        setTokenHistory(JSON.parse(saved));
      }
    } catch { /* ignore */ }
  }, []);

  // 加载项目问答历史记录
  useEffect(() => {
    if (!project?.project_id || historyLoaded || isLoadingHistory) return;
    const loadHistory = async () => {
      setIsLoadingHistory(true);
      try {
        const data = await fetchProjectChatHistory(project.project_id, 100);
        if (data.messages && data.messages.length > 0) {
          const historyMessages: Message[] = data.messages.map(m => ({
            id: m.id,
            role: m.role,
            content: m.content,
            timestamp: m.created_at,
          }));
          setMessages(historyMessages);
        }
      } catch (e) {
        console.warn('加载项目问答历史失败:', e);
      } finally {
        setIsLoadingHistory(false);
        setHistoryLoaded(true);
      }
    };
    loadHistory();
  }, [project?.project_id, historyLoaded, isLoadingHistory]);

  // 清空历史记录
  const handleClearHistory = useCallback(async () => {
    if (!project?.project_id) return;
    if (!confirm('确定要清空该项目的所有问答历史记录吗？此操作不可恢复。')) return;
    try {
      await clearProjectChatHistory(project.project_id);
      setMessages([]);
    } catch (e) {
      console.error('清空历史记录失败:', e);
    }
  }, [project?.project_id]);

  // 搜索历史记录
  const handleSearch = useCallback(async (query: string) => {
    if (!project?.project_id) return;
    setSearchQuery(query);
    if (!query.trim()) {
      // 清空搜索时重新加载全部
      setHistoryLoaded(false);
      return;
    }
    try {
      const data = await fetchProjectChatHistory(project.project_id, 100, 0, query);
      if (data.messages) {
        const historyMessages: Message[] = data.messages.map(m => ({
          id: m.id,
          role: m.role,
          content: m.content,
          timestamp: m.created_at,
        }));
        setMessages(historyMessages);
      }
    } catch (e) {
      console.warn('搜索历史记录失败:', e);
    }
  }, [project?.project_id]);

  const formatTokenNumber = (num: number): string => {
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toString();
  };

  const estimateTokens = (text: string): number => {
    return Math.ceil(text.length / 4);
  };

  // 复制回答内容
  const handleCopyMessage = useCallback(async (msgId: string, content: string) => {
    try {
      await navigator.clipboard.writeText(content);
      setCopiedMsgId(msgId);
      setTimeout(() => setCopiedMsgId(null), 2000);
    } catch {
      // fallback
      const ta = document.createElement('textarea');
      ta.value = content;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      document.body.removeChild(ta);
      setCopiedMsgId(msgId);
      setTimeout(() => setCopiedMsgId(null), 2000);
    }
  }, []);

  const displayModelName = activeConfig?.model_name || modelProvider || '未配置';

  // 导出问答记录
  const handleExport = useCallback(async (format: 'md' | 'pdf') => {
    if (messages.length === 0 || exportStatus === 'exporting') return;
    setExportStatus('exporting');
    setExportFormat(format);
    try {
      const exportMessages = messages.filter(m => m.content);
      if (format === 'md') {
        exportToMarkdown(exportMessages, project.name);
      } else {
        exportToPDF(exportMessages, project.name);
      }
      setExportStatus('success');
      setTimeout(() => { setExportStatus('idle'); setExportFormat(null); }, 2000);
    } catch (e) {
      console.error('导出失败:', e);
      setExportStatus('error');
      setTimeout(() => { setExportStatus('idle'); setExportFormat(null); }, 3000);
    }
  }, [messages, project.name, exportStatus]);

  // 更新 token 使用量
  const updateTokenUsage = useCallback((inputText: string, outputText: string, modelName: string) => {
    const usage: TokenUsage = {
      input_tokens: estimateTokens(inputText),
      output_tokens: estimateTokens(outputText),
      total_tokens: estimateTokens(inputText) + estimateTokens(outputText),
    };
    setCurrentTokenUsage(usage);
    onTokenUpdate?.(usage);

    // 记录到历史
    const entry: TokenHistoryEntry = {
      id: `qa-${Date.now()}`,
      timestamp: new Date().toISOString(),
      model_name: modelName,
      question: inputText.slice(0, 100),
      input_tokens: usage.input_tokens,
      output_tokens: usage.output_tokens,
      total_tokens: usage.total_tokens,
    };
    setTokenHistory(prev => {
      const updated = [entry, ...prev].slice(0, 100); // 最多保留100条
      try {
        localStorage.setItem(STORAGE_KEY_TOKEN_HISTORY, JSON.stringify(updated));
      } catch { /* ignore */ }
      return updated;
    });
  }, [onTokenUpdate]);

  const handleSend = async (content?: string) => {
    const text = content || inputValue.trim();
    if (!text || isStreaming) return;

    // 使用 ref 获取最新的模型配置（解决闭包陈旧值问题）
    const currentProvider = modelProviderRef.current;
    const currentConfig = activeConfigRef.current;

    const userMessage: Message = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsStreaming(true);

    const assistantMessage: Message = {
      id: `assistant-${Date.now()}`,
      role: 'assistant',
      content: '',
      timestamp: new Date().toISOString(),
    };
    setMessages(prev => [...prev, assistantMessage]);

    try {
      const currentMessages = messages;
      const history: Array<{ role: 'user' | 'assistant'; content: string }> = currentMessages
        .filter(m => m.content)
        .map(m => ({ role: m.role, content: m.content }));

      const stream = streamProjectChat(
        project.project_id,
        text,
        history,
        currentProvider,
        currentConfig?.model_name,
        currentConfig?.temperature,
        currentConfig?.max_tokens,
        currentConfig?.api_base,
        currentConfig?.id
      );
      let fullContent = '';

      for await (const chunk of stream) {
        if (chunk.error) {
          throw new Error(chunk.error);
        }
        if (chunk.content) {
          fullContent += chunk.content;
          setMessages(prev => {
            const newMessages = [...prev];
            const lastMsg = newMessages[newMessages.length - 1];
            if (lastMsg.role === 'assistant') {
              lastMsg.content = fullContent;
            }
            return [...newMessages];
          });
        }
        if (chunk.done) {
          // 对话完成
        }
      }

      // 对话结束后更新 token 消耗
      updateTokenUsage(text, fullContent, currentConfig?.model_name || currentProvider || 'unknown');
    } catch (error) {
      const errorMsg = error instanceof Error ? error.message : '未知错误';
      setMessages(prev => {
        const newMessages = [...prev];
        const lastMsg = newMessages[newMessages.length - 1];
        if (lastMsg.role === 'assistant') {
          lastMsg.content = `抱歉，发生了错误：${errorMsg}`;
        }
        return [...newMessages];
      });
    } finally {
      setIsStreaming(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleSelectModel = (provider: string, modelName: string) => {
    onModelChange?.(provider, modelName);
    setShowModelDropdown(false);
  };

  const clearTokenHistory = () => {
    setTokenHistory([]);
    localStorage.removeItem(STORAGE_KEY_TOKEN_HISTORY);
  };

  return (
    <div className="flex-1 flex flex-col min-w-0 h-full">
      {/* 顶部项目信息栏 */}
      <div className="flex items-center gap-3 px-4 py-3 border-b border-gray-700 bg-godot-dark/80 backdrop-blur-sm flex-shrink-0">
        <button
          onClick={onBack}
          className="p-1.5 hover:bg-godot-gray rounded-lg transition-colors"
          title="返回项目管理"
        >
          <ArrowLeftIcon className="w-4 h-4 text-gray-400" />
        </button>
        <FolderIcon className="w-5 h-5 text-godot-blue" />
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <span className="text-sm font-medium text-white truncate">{project.name}</span>
            {project.engine_version && (
              <span className="px-1.5 py-0.5 text-xs rounded bg-godot-blue/20 text-godot-blue">{project.engine_version}</span>
            )}
          </div>
          <div className="flex items-center gap-3 text-xs text-gray-500">
            <span>{project.scene_count} 场景</span>
            <span>{project.script_count} 脚本</span>
            <span>{project.resource_count} 资源</span>
          </div>
        </div>
        <span className="text-xs text-godot-blue bg-godot-blue/10 px-2 py-1 rounded-full">项目问答模式</span>
        {/* 图谱按钮 */}
        {onOpenGraph && (
          <button
            onClick={onOpenGraph}
            className="p-1.5 hover:bg-godot-gray rounded-lg transition-colors"
            title="查看项目图谱"
          >
            <svg className="w-4 h-4 text-gray-400 hover:text-godot-blue" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 5a1 1 0 011-1h14a1 1 0 011 1v2a1 1 0 01-1 1H5a1 1 0 01-1-1V5zM4 13a1 1 0 011-1h6a1 1 0 011 1v6a1 1 0 01-1 1H5a1 1 0 01-1-1v-6zM16 13a1 1 0 011-1h2a1 1 0 011 1v6a1 1 0 01-1 1h-2a1 1 0 01-1-1v-6z" />
            </svg>
          </button>
        )}
        {/* 历史记录操作按钮 */}
        <div className="flex items-center gap-1">
          {/* 导出按钮 */}
          {messages.length > 0 && (
            <div className="flex items-center gap-1 mr-1">
              <button
                onClick={() => handleExport('md')}
                disabled={exportStatus === 'exporting'}
                className={`flex items-center gap-1 px-2 py-1 text-xs rounded-lg transition-colors ${
                  exportStatus === 'success' && exportFormat === 'md'
                    ? 'bg-green-900/40 text-green-400'
                    : exportStatus === 'error' && exportFormat === 'md'
                    ? 'bg-red-900/40 text-red-400'
                    : 'hover:bg-godot-gray text-gray-400 hover:text-gray-300'
                }`}
                title="导出为Markdown"
              >
                {exportStatus === 'exporting' && exportFormat === 'md' ? (
                  <LoadingIcon className="w-3.5 h-3.5 animate-spin" />
                ) : exportStatus === 'success' && exportFormat === 'md' ? (
                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                ) : (
                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                )}
                <span>{exportStatus === 'success' && exportFormat === 'md' ? '已导出' : 'MD'}</span>
              </button>
              <button
                onClick={() => handleExport('pdf')}
                disabled={exportStatus === 'exporting'}
                className={`flex items-center gap-1 px-2 py-1 text-xs rounded-lg transition-colors ${
                  exportStatus === 'success' && exportFormat === 'pdf'
                    ? 'bg-green-900/40 text-green-400'
                    : exportStatus === 'error' && exportFormat === 'pdf'
                    ? 'bg-red-900/40 text-red-400'
                    : 'hover:bg-godot-gray text-gray-400 hover:text-gray-300'
                }`}
                title="导出为PDF"
              >
                {exportStatus === 'exporting' && exportFormat === 'pdf' ? (
                  <LoadingIcon className="w-3.5 h-3.5 animate-spin" />
                ) : exportStatus === 'success' && exportFormat === 'pdf' ? (
                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                ) : (
                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
                  </svg>
                )}
                <span>{exportStatus === 'success' && exportFormat === 'pdf' ? '已导出' : 'PDF'}</span>
              </button>
            </div>
          )}
          <button
            onClick={() => setShowSearch(!showSearch)}
            className="p-1.5 hover:bg-godot-gray rounded-lg transition-colors"
            title="搜索历史记录"
          >
            <svg className="w-4 h-4 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          </button>
          {messages.length > 0 && (
            <button
              onClick={handleClearHistory}
              className="p-1.5 hover:bg-red-900/30 rounded-lg transition-colors"
              title="清空历史记录"
            >
              <svg className="w-4 h-4 text-gray-400 hover:text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
              </svg>
            </button>
          )}
        </div>
      </div>

      {/* 搜索栏 */}
      {showSearch && (
        <div className="px-4 py-2 border-b border-gray-800">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => handleSearch(e.target.value)}
            placeholder="搜索历史对话内容..."
            className="w-full bg-godot-darker border border-gray-700 rounded-lg px-3 py-1.5 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-godot-blue"
            autoFocus
          />
        </div>
      )}

      {/* 消息区域 */}
      <div className="flex-1 overflow-y-auto px-4">
        {isLoadingHistory ? (
          <div className="flex flex-col items-center justify-center h-full">
            <LoadingIcon className="w-8 h-8 text-godot-blue animate-spin mb-3" />
            <p className="text-sm text-gray-400">加载历史对话记录...</p>
          </div>
        ) : messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full max-w-2xl mx-auto">
            <div className="w-16 h-16 rounded-2xl bg-godot-blue/10 flex items-center justify-center mb-4">
              <FolderIcon className="w-8 h-8 text-godot-blue" />
            </div>
            <h3 className="text-lg font-semibold text-white mb-2">项目问答 - {project.name}</h3>
            <p className="text-sm text-gray-400 text-center mb-6">
              AI 已分析你的项目，可以提问关于代码结构、性能优化、错误检测等问题
            </p>
            <div className="grid grid-cols-2 gap-2 w-full">
              {SUGGESTED_QUESTIONS.map((q, i) => (
                <button
                  key={i}
                  onClick={() => handleSend(q)}
                  className="text-left px-3 py-2.5 text-sm text-gray-300 bg-godot-darker border border-gray-700 rounded-lg hover:border-godot-blue hover:bg-godot-blue/5 transition-colors"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="max-w-4xl mx-auto py-4">
            {messages.map((msg, index) => {
              const isLastAssistant = msg.role === 'assistant' && index === messages.length - 1;
              return (
                <div key={msg.id} className="mb-4">
                  <div className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : ''}`}>
                    {msg.role === 'assistant' && (
                      <div className="w-8 h-8 rounded-lg bg-godot-blue/20 flex items-center justify-center flex-shrink-0 mt-1">
                        <BotIcon className="w-4 h-4 text-godot-blue" />
                      </div>
                    )}
                    <div className={`max-w-[80%] ${msg.role === 'user' ? 'order-1' : ''}`}>
                      <div className={`px-4 py-3 rounded-xl ${
                        msg.role === 'user'
                          ? 'bg-godot-blue text-white'
                          : 'bg-godot-darker text-gray-200 border border-gray-700'
                      }`}>
                        {msg.role === 'assistant' ? (
                          <div className="prose prose-invert prose-sm max-w-none">
                            <MarkdownRenderer content={msg.content} />
                            {isLastAssistant && isStreaming && !msg.content && (
                              <div className="flex items-center gap-2 text-gray-400">
                                <LoadingIcon className="w-4 h-4 animate-spin" />
                                <span className="text-sm">思考中...</span>
                              </div>
                            )}
                          </div>
                        ) : (
                          <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                        )}
                      </div>
                      {/* 复制按钮 - 仅在助手消息且有内容且不在流式输出中时显示 */}
                      {msg.role === 'assistant' && msg.content && !(isLastAssistant && isStreaming) && (
                        <div className="mt-1.5 flex justify-start">
                          <button
                            onClick={() => handleCopyMessage(msg.id, msg.content)}
                            className={`flex items-center gap-1 px-2 py-1 text-xs rounded-md transition-all duration-200 ${
                              copiedMsgId === msg.id
                                ? 'bg-green-900/40 text-green-400 border border-green-700/50'
                                : 'text-gray-500 hover:text-gray-300 hover:bg-gray-700/50 border border-transparent hover:border-gray-600'
                            }`}
                            title="复制回答内容"
                          >
                            {copiedMsgId === msg.id ? (
                              <>
                                <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                                </svg>
                                <span>已复制</span>
                              </>
                            ) : (
                              <>
                                <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                                </svg>
                                <span>复制</span>
                              </>
                            )}
                          </button>
                        </div>
                      )}
                      <div className={`text-xs text-gray-500 mt-1 ${msg.role === 'user' ? 'text-right' : ''}`}>
                        {msg.role === 'user' ? '你' : 'AI助手'}
                        {msg.timestamp && (
                          <span className="ml-2 text-gray-600">
                            {new Date(msg.timestamp).toLocaleString('zh-CN', { month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit' })}
                          </span>
                        )}
                      </div>
                    </div>
                    {msg.role === 'user' && (
                      <div className="w-8 h-8 rounded-lg bg-godot-gray flex items-center justify-center flex-shrink-0 mt-1">
                        <UserIcon className="w-4 h-4 text-gray-300" />
                      </div>
                    )}
                  </div>
                </div>
              );
            })}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* 输入区域 */}
      <div className="border-t border-gray-700 bg-godot-dark/80 backdrop-blur-sm px-4 py-3 flex-shrink-0">
        <div className="max-w-4xl mx-auto">
          <div className="flex gap-2 items-end">
            <textarea
              ref={textareaRef}
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="询问关于这个项目的问题..."
              rows={1}
              className="flex-1 bg-godot-darker border border-gray-700 rounded-xl px-4 py-2.5 text-sm text-white placeholder-gray-500 resize-none focus:outline-none focus:border-godot-blue transition-colors min-h-[40px] max-h-[120px]"
              style={{ height: 'auto' }}
              onInput={(e) => {
                const target = e.target as HTMLTextAreaElement;
                target.style.height = 'auto';
                target.style.height = Math.min(target.scrollHeight, 120) + 'px';
              }}
              disabled={isStreaming}
            />
            <button
              onClick={() => handleSend()}
              disabled={!inputValue.trim() || isStreaming}
              className="p-2.5 bg-godot-blue hover:bg-blue-600 disabled:bg-gray-600 disabled:cursor-not-allowed rounded-xl transition-colors flex-shrink-0"
            >
              <SendIcon className="w-4 h-4 text-white" />
            </button>
          </div>

          {/* 底部信息栏：模型 + 切换 + token + 历史 */}
          <div className="flex items-center justify-between mt-2">
            <div className="flex items-center gap-2">
              {/* 当前模型名称 */}
              <div className="flex items-center gap-1.5 px-2.5 py-1 bg-godot-darker rounded-lg">
                <SparklesIcon className="w-3.5 h-3.5 text-godot-blue" />
                <span className="text-xs text-gray-400">模型:</span>
                <span className="text-xs text-white font-medium">{displayModelName}</span>
              </div>

              {/* 模型切换按钮 */}
              {availableModels.length > 0 && (
                <div className="relative" ref={dropdownRef}>
                  <button
                    onClick={() => setShowModelDropdown(!showModelDropdown)}
                    className="flex items-center gap-1 px-2 py-1 text-xs text-gray-500 hover:text-gray-300 transition-colors"
                  >
                    <ChevronUpDownIcon className="w-3 h-3" />
                    <span>切换</span>
                  </button>

                  {showModelDropdown && (
                    <div className="absolute bottom-full left-0 mb-2 bg-godot-darker border border-gray-600 rounded-lg shadow-xl min-w-[220px] z-50">
                      <div className="p-1">
                        <div className="px-3 py-1.5 text-xs text-gray-500 font-medium">可用模型</div>
                        {availableModels.map((model) => {
                          const isActive = model.model_name === activeConfig?.model_name && model.provider === activeConfig?.provider;
                          return (
                            <div
                              key={model.id || model.model_name}
                              className={`flex items-center px-3 py-2 rounded-md text-sm transition-colors ${
                                isActive
                                  ? 'bg-godot-blue text-white'
                                  : 'text-gray-300 hover:bg-godot-gray'
                              }`}
                            >
                              <button
                                onClick={() => handleSelectModel(model.provider, model.model_name)}
                                className="flex-1 text-left min-w-0"
                              >
                                <div className="font-medium truncate">{model.model_name}</div>
                                <div className={`text-xs ${isActive ? 'text-blue-200' : 'text-gray-500'}`}>{model.provider}</div>
                              </button>
                              {isActive && (
                                <span className="ml-2 text-xs text-blue-200">当前</span>
                              )}
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Token 使用量统计 */}
            {tokenUsage && (
              <div className="flex items-center gap-3">
                <span className="text-[11px] text-gray-400">
                  输入 {formatTokenNumber(tokenUsage.input_tokens)}
                </span>
                <span className="text-[11px] text-gray-500">|</span>
                <span className="text-[11px] text-gray-400">
                  输出 {formatTokenNumber(tokenUsage.output_tokens)}
                </span>
                <button
                  onClick={() => setShowTokenHistory(!showTokenHistory)}
                  className="text-[11px] font-semibold text-godot-blue whitespace-nowrap hover:underline cursor-pointer"
                  title="查看历史消耗"
                >
                  {formatTokenNumber(tokenUsage.total_tokens)} tokens
                </button>
              </div>
            )}
          </div>

          {/* Token 历史记录面板 */}
          {showTokenHistory && (
            <div className="mt-2 bg-godot-darker border border-gray-700 rounded-lg p-3 max-h-[200px] overflow-y-auto">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-gray-400 font-medium">Token 消耗历史</span>
                <div className="flex items-center gap-2">
                  {tokenHistory.length > 0 && (
                    <button onClick={clearTokenHistory} className="text-xs text-red-400 hover:text-red-300">
                      清空
                    </button>
                  )}
                  <button onClick={() => setShowTokenHistory(false)} className="text-xs text-gray-500 hover:text-gray-300">
                    收起
                  </button>
                </div>
              </div>
              {tokenHistory.length === 0 ? (
                <p className="text-xs text-gray-600 text-center py-2">暂无历史记录</p>
              ) : (
                <div className="space-y-1.5">
                  {tokenHistory.map(entry => (
                    <div key={entry.id} className="flex items-center justify-between text-[11px] py-1 border-b border-gray-800 last:border-0">
                      <div className="flex-1 min-w-0">
                        <span className="text-gray-400">{entry.question}</span>
                        <span className="text-gray-600 ml-2">{entry.model_name}</span>
                      </div>
                      <div className="flex items-center gap-2 ml-2 flex-shrink-0">
                        <span className="text-gray-500">入{formatTokenNumber(entry.input_tokens)}</span>
                        <span className="text-gray-500">出{formatTokenNumber(entry.output_tokens)}</span>
                        <span className="text-godot-blue font-medium">{formatTokenNumber(entry.total_tokens)}</span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
