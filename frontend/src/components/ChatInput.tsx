'use client';

import React, { useState, useRef, useEffect } from 'react';
import { SendIcon, LoadingIcon, ChevronUpDownIcon, PlusIcon, SparklesIcon, TrashIcon } from './Icons';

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

interface ChatInputProps {
  onSend: (message: string) => void;
  isLoading: boolean;
  disabled?: boolean;
  modelProvider?: string | null;
  activeConfig?: any;
  availableModels?: ModelInfo[];
  tokenUsage?: TokenUsage;
  onModelChange?: (provider: string, modelName: string) => void;
  onAddModel?: () => void;
  onDeleteModel?: (modelId: string) => Promise<void>;
  onOpenInvite?: () => void;
}

export default function ChatInput({
  onSend,
  isLoading,
  disabled,
  modelProvider,
  activeConfig,
  availableModels,
  tokenUsage,
  onModelChange,
  onAddModel,
  onDeleteModel,
  onOpenInvite,
}: ChatInputProps) {
  const [message, setMessage] = useState('');
  const [showModelDropdown, setShowModelDropdown] = useState(false);
  const [deleteConfirm, setDeleteConfirm] = useState<{ id: string; name: string } | null>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 200)}px`;
    }
  }, [message]);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setShowModelDropdown(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const formatTokenNumber = (num: number): string => {
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toString();
  };

  const handleSubmit = () => {
    if (message.trim() && !isLoading && !disabled) {
      onSend(message.trim());
      setMessage('');
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleSelectModel = (provider: string, modelName: string) => {
    onModelChange?.(provider, modelName);
    setShowModelDropdown(false);
  };

  const displayModelName = activeConfig?.model_name || modelProvider || '未配置';

  const handleDeleteClick = (e: React.MouseEvent, modelId: string, modelName: string) => {
    e.stopPropagation();
    setDeleteConfirm({ id: modelId, name: modelName });
  };

  const confirmDelete = async () => {
    if (deleteConfirm && onDeleteModel) {
      await onDeleteModel(deleteConfirm.id);
      setDeleteConfirm(null);
    }
  };

  return (
    <div className="border-t border-gray-700 bg-godot-dark p-4">
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center gap-3 bg-godot-gray rounded-xl p-3 relative">
          <textarea
            ref={textareaRef}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="输入你的问题... (Shift+Enter 换行)"
            disabled={disabled || isLoading}
            className="flex-1 bg-transparent resize-none outline-none text-white placeholder-gray-500 min-h-[24px] max-h-[200px] leading-6"
            rows={1}
            aria-label="输入消息"
          />
          <button
            onClick={handleSubmit}
            disabled={!message.trim() || isLoading || disabled}
            className={`p-2 rounded-lg transition-all flex-shrink-0 self-end mb-0.5 ${
              message.trim() && !isLoading && !disabled
                ? 'bg-godot-blue hover:bg-blue-600 text-white'
                : 'bg-godot-light text-gray-500 cursor-not-allowed'
            }`}
          >
            {isLoading ? (
              <LoadingIcon className="w-5 h-5" />
            ) : (
              <SendIcon className="w-5 h-5" />
            )}
          </button>
        </div>

        <div className="flex items-center justify-between mt-2">
          <div className="flex items-center gap-2">
            <div className="flex items-center gap-1.5 px-2.5 py-1 bg-godot-darker rounded-lg">
              <SparklesIcon className="w-3.5 h-3.5 text-godot-blue" />
              <span className="text-xs text-gray-400">模型:</span>
              <span className="text-xs text-white font-medium">{displayModelName}</span>
            </div>

            {availableModels && availableModels.length > 0 && (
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
                      {availableModels.map((model) => (
                        <div
                          key={model.id}
                          className={`flex items-center justify-between px-3 py-2 rounded-md text-sm transition-colors group ${
                            model.model_name === activeConfig?.model_name
                              ? 'bg-godot-blue text-white'
                              : 'text-gray-300 hover:bg-godot-gray'
                          }`}
                        >
                          <button
                            onClick={() => handleSelectModel(model.provider, model.model_name)}
                            className="flex-1 text-left min-w-0"
                          >
                            <div className="font-medium truncate">{model.model_name}</div>
                            <div className={`text-xs ${model.model_name === activeConfig?.model_name ? 'text-blue-200' : 'text-gray-500'}`}>{model.provider}</div>
                          </button>
                          {model.id && onDeleteModel && (
                            <button
                              onClick={(e) => handleDeleteClick(e, String(model.id), model.model_name)}
                              className="ml-2 p-1 rounded opacity-0 group-hover:opacity-100 hover:bg-red-500/20 text-gray-400 hover:text-red-400 transition-all flex-shrink-0"
                              title="删除模型"
                            >
                              <TrashIcon className="w-3.5 h-3.5" />
                            </button>
                          )}
                        </div>
                      ))}
                    </div>
                    <div className="border-t border-gray-600 p-1">
                      <button
                        onClick={() => {
                          setShowModelDropdown(false);
                          onAddModel?.();
                        }}
                        className="w-full flex items-center gap-2 px-3 py-2 rounded-md text-sm text-godot-blue hover:bg-godot-gray transition-colors"
                      >
                        <PlusIcon className="w-3.5 h-3.5" />
                        <span>添加新模型</span>
                      </button>
                    </div>
                  </div>
                )}
              </div>
            )}

            {onOpenInvite && (
              <button
                onClick={onOpenInvite}
                className="flex items-center gap-1 px-2 py-1 text-xs bg-godot-darker border border-gray-600 rounded-lg text-yellow-400 hover:text-yellow-300 hover:border-yellow-500/50 transition-colors"
                title="输入邀请码续费会员"
              >
                <span>🎫</span>
                <span>输入邀请码</span>
              </button>
            )}
          </div>

          {tokenUsage && (
            <div className="flex flex-col gap-1.5 px-3 pt-1">
              <div className="flex items-center justify-between gap-4">
                <div className="flex items-center gap-3">
                  <span className="text-[11px] text-gray-400">
                    输入 {formatTokenNumber(tokenUsage.input_tokens)}
                  </span>
                  <span className="text-[11px] text-gray-500">|</span>
                  <span className="text-[11px] text-gray-400">
                    输出 {formatTokenNumber(tokenUsage.output_tokens)}
                  </span>
                </div>
                <span className="text-[11px] font-semibold text-godot-blue whitespace-nowrap">
                  {formatTokenNumber(tokenUsage.total_tokens)} tokens
                </span>
              </div>
              {activeConfig && activeConfig.max_tokens > 0 && (
                <>
                  <div className="w-full h-1 bg-godot-darker rounded-full overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all duration-500 ease-out ${
                        tokenUsage.total_tokens / activeConfig.max_tokens > 0.85
                          ? 'bg-red-500'
                          : tokenUsage.total_tokens / activeConfig.max_tokens > 0.6
                            ? 'bg-yellow-500'
                            : 'bg-godot-blue'
                      }`}
                      style={{
                        width: `${Math.min((tokenUsage.total_tokens / activeConfig.max_tokens) * 100, 100)}%`
                      }}
                    />
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] text-gray-600">
                      {activeConfig.model_name}
                    </span>
                    <span className={`text-[10px] font-medium ${
                      tokenUsage.total_tokens / activeConfig.max_tokens > 0.85
                        ? 'text-red-400'
                        : tokenUsage.total_tokens / activeConfig.max_tokens > 0.6
                          ? 'text-yellow-400'
                          : 'text-gray-500'
                    }`}>
                      {Math.round((tokenUsage.total_tokens / activeConfig.max_tokens) * 100)}% / {formatTokenNumber(activeConfig.max_tokens)}
                    </span>
                  </div>
                </>
              )}
            </div>
          )}
        </div>

        <div className="text-center text-xs text-gray-600 mt-2">
          Godot游戏开发智能助手 · 基于AI大模型 · 仅供参考
        </div>
      </div>

      {deleteConfirm && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-[100]">
          <div className="bg-godot-darker border border-gray-600 rounded-xl p-6 max-w-sm w-full mx-4 shadow-2xl">
            <h3 className="text-white font-medium text-base mb-2">确认删除</h3>
            <p className="text-gray-400 text-sm mb-6">
              确定要删除该模型的配置信息么？
            </p>
            <div className="flex justify-end gap-3">
              <button
                onClick={() => setDeleteConfirm(null)}
                className="px-4 py-2 text-sm text-gray-400 hover:text-white hover:bg-godot-gray rounded-lg transition-colors"
              >
                取消
              </button>
              <button
                onClick={confirmDelete}
                className="px-4 py-2 text-sm text-white bg-red-600 hover:bg-red-700 rounded-lg transition-colors"
              >
                确认
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
