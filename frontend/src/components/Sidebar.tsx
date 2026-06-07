'use client';

import React, { useState, useEffect, useRef } from 'react';
import { PlusIcon, TrashIcon, EditIcon, CloseIcon, SettingsIcon, BookIcon, ChatIcon, GodotLogo, ZapIcon, FolderIcon, UserIcon, CrownIcon, LogoutIcon } from './Icons';
import { renameConversation } from '@/lib/api';

interface Conversation {
  id: string;
  title: string;
  updated_at: string;
  message_count: number;
  has_summary?: boolean;
}

interface SidebarProps {
  conversations: Conversation[];
  activeConversationId: string | null;
  onSelectConversation: (id: string) => void;
  onNewConversation: () => void;
  onDeleteConversation: (id: string) => void;
  onOpenSettings: () => void;
  onOpenKnowledge: () => void;
  onOpenTokenUsage: () => void;
  onOpenProjectUpload: () => void;
  onOpenFeedback?: () => void;
  onOpenNotifications?: () => void;
  notificationCount?: number;
  onRenameConversation?: (id: string, newTitle: string) => void;
  user?: { username: string; role: string; is_member?: boolean; membership_days_left?: number | null; membership_end_date?: string | null; avatar_url?: string | null } | null;
  onLogout?: () => void;
  onChangePassword?: () => void;
  onChangeAvatar?: () => void;
}

export default function Sidebar({
  conversations,
  activeConversationId,
  onSelectConversation,
  onNewConversation,
  onDeleteConversation,
  onOpenSettings,
  onOpenKnowledge,
  onOpenTokenUsage,
  onOpenProjectUpload,
  onOpenFeedback,
  onOpenNotifications,
  notificationCount,
  onRenameConversation,
  user,
  onLogout,
  onChangePassword,
  onChangeAvatar,
}: SidebarProps) {
  const [isCollapsed, setIsCollapsed] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editTitle, setEditTitle] = useState('');
  const [saving, setSaving] = useState(false);
  const [editError, setEditError] = useState<string | null>(null);
  const [originalTitle, setOriginalTitle] = useState('');
  const editInputRef = useRef<HTMLInputElement>(null);

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diff = now.getTime() - date.getTime();
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));

    if (days === 0) return '今天';
    if (days === 1) return '昨天';
    if (days < 7) return `${days}天前`;
    return date.toLocaleDateString('zh-CN');
  };

  const startEditing = (conv: Conversation) => {
    setEditingId(conv.id);
    setEditTitle(conv.title);
    setOriginalTitle(conv.title);
    setEditError(null);
    setTimeout(() => editInputRef.current?.focus(), 50);
  };

  const cancelEditing = () => {
    setEditTitle(originalTitle);
    setEditingId(null);
    setEditError(null);
  };

  const saveEditing = async () => {
    const trimmed = editTitle.trim();
    if (!trimmed || !editingId) {
      setEditTitle(originalTitle);
      setEditingId(null);
      setEditError(null);
      return;
    }

    setSaving(true);
    setEditError(null);

    try {
      await renameConversation(editingId, trimmed);
      if (onRenameConversation) {
        onRenameConversation(editingId, trimmed);
      }
      setEditingId(null);
      setEditError(null);
    } catch (error) {
      console.error('重命名失败:', error);
      setEditError('保存失败，请重试');
    } finally {
      setSaving(false);
    }
  };

  const handleEditKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      saveEditing();
    } else if (e.key === 'Escape') {
      cancelEditing();
    }
  };

  return (
    <div
      className={`flex flex-col bg-godot-darker border-r border-gray-700 transition-all duration-300 ${
        isCollapsed ? 'w-16' : 'w-72'
      }`}
    >
      <div className="flex items-center justify-between p-4 border-b border-gray-700">
        {!isCollapsed && (
          <div className="flex items-center gap-2">
            <GodotLogo className="w-8 h-8 text-godot-blue" />
            <span className="font-semibold text-white">Godot游戏开发智能助手</span>
          </div>
        )}
        <button
          onClick={() => setIsCollapsed(!isCollapsed)}
          className="p-2 hover:bg-godot-gray rounded-lg transition-colors"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
            className={`w-5 h-5 text-gray-400 transition-transform ${
              isCollapsed ? 'rotate-180' : ''
            }`}
          >
            <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
            <line x1="9" y1="3" x2="9" y2="21"></line>
          </svg>
        </button>
      </div>

      <div className="p-3">
        <button
          onClick={onNewConversation}
          className={`w-full flex items-center gap-2 px-3 py-2.5 bg-godot-blue hover:bg-blue-600 rounded-lg transition-colors text-white ${
            isCollapsed ? 'justify-center' : ''
          }`}
        >
          <PlusIcon className="w-5 h-5" />
          {!isCollapsed && <span>新对话</span>}
        </button>
      </div>

      <div className="flex-1 overflow-y-auto px-3 pb-3">
        {!isCollapsed && (
          <div className="text-xs text-gray-500 uppercase tracking-wider mb-2 px-2">
            对话历史
          </div>
        )}
        <div className="space-y-1">
          {conversations.map((conv) => {
            const isEditing = editingId === conv.id;
            const isActive = activeConversationId === conv.id;

            return (
              <div
                key={conv.id}
                className={`group flex items-center gap-2 px-3 py-2 rounded-lg transition-colors ${
                  isActive
                    ? 'bg-godot-gray text-white'
                    : 'hover:bg-godot-gray/50 text-gray-400'
                } ${isEditing ? 'cursor-default' : 'cursor-pointer'}`}
                onClick={() => {
                  if (!isEditing) onSelectConversation(conv.id);
                }}
              >
                <ChatIcon className="w-4 h-4 flex-shrink-0" />
                {!isCollapsed && (
                  <>
                    {isEditing ? (
                      <div className="flex-1 min-w-0">
                        <div className="relative">
                          <input
                            ref={editInputRef}
                            type="text"
                            value={editTitle}
                            onChange={(e) => {
                              setEditTitle(e.target.value);
                              setEditError(null);
                            }}
                            onKeyDown={handleEditKeyDown}
                            onBlur={saveEditing}
                            disabled={saving}
                            className={`w-full bg-godot-darker border rounded px-1.5 py-0.5 text-sm text-white focus:outline-none focus:ring-1 transition-colors ${
                              editError
                                ? 'border-red-500 focus:ring-red-500'
                                : saving
                                ? 'border-yellow-500 focus:ring-yellow-500'
                                : 'border-godot-blue focus:ring-godot-blue'
                            } ${saving ? 'opacity-75 cursor-not-allowed' : ''}`}
                            maxLength={50}
                          />
                          {saving && (
                            <div className="absolute right-2 top-1/2 -translate-y-1/2">
                              <div className="w-3.5 h-3.5 border-2 border-yellow-500 border-t-transparent rounded-full animate-spin" />
                            </div>
                          )}
                        </div>
                        {editError && (
                          <div className="text-xs text-red-400 mt-1">{editError}</div>
                        )}
                      </div>
                    ) : (
                      <>
                        <div className="flex-1 min-w-0">
                          <div className="truncate text-sm">{conv.title}</div>
                          <div className="text-xs text-gray-500">
                            {formatDate(conv.updated_at)} · {conv.message_count}条消息
                            {conv.has_summary && <span className="ml-1 text-yellow-500" title="已生成会话记忆摘要">🧠</span>}
                          </div>
                        </div>
                        <div className="flex items-center gap-0.5 opacity-0 group-hover:opacity-100 transition-all">
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              startEditing(conv);
                            }}
                            className="p-1 hover:bg-blue-500/20 rounded transition-all"
                            title="重命名"
                          >
                            <EditIcon className="w-3.5 h-3.5 text-gray-400 hover:text-blue-400" />
                          </button>
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              onDeleteConversation(conv.id);
                            }}
                            className="p-1 hover:bg-red-500/20 rounded transition-all"
                            title="删除"
                          >
                            <TrashIcon className="w-3.5 h-3.5 text-red-400" />
                          </button>
                        </div>
                      </>
                    )}
                  </>
                )}
              </div>
            );
          })}
        </div>
      </div>

      <div className="p-3 border-t border-gray-700 space-y-1">
        {user && !isCollapsed && (
          <div className="px-3 py-2 mb-1">
            <div className="flex items-center gap-2 mb-1">
              <div className="relative inline-flex items-center justify-center">
                {user.avatar_url ? (
                  <img
                    src={`${process.env.NEXT_PUBLIC_API_URL?.replace('/api', '') || 'http://localhost:8000'}${user.avatar_url}`}
                    alt="头像"
                    className="w-8 h-8 rounded-full object-cover border border-gray-600"
                  />
                ) : (
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold ${
                    user.is_member ? 'bg-yellow-500/20 text-yellow-400' : 'bg-godot-blue/20 text-godot-blue'
                  }`}>
                    {user.username[0]?.toUpperCase()}
                  </div>
                )}
                {user.is_member && (
                  <CrownIcon className="w-4 h-4 text-yellow-400 absolute -top-3 left-1/2 -translate-x-1/2" />
                )}
              </div>
              <span className="text-sm text-gray-300 truncate">{user.username}</span>
              {user.role === 'admin' && (
                <span className="px-1.5 py-0.5 text-xs bg-godot-blue/20 text-godot-blue rounded">管理员</span>
              )}
            </div>
            {user.is_member && user.membership_days_left !== null && (
              <div className="flex items-center gap-1.5 px-3 text-[11px]">
                <span className="text-yellow-400/80 font-medium">{user.membership_days_left} 天剩余</span>
                <span className="text-gray-600">·</span>
                <span className="text-gray-500">{user.membership_end_date ? new Date(user.membership_end_date).toLocaleDateString('zh-CN') + ' 到期' : ''}</span>
              </div>
            )}
            <div className="flex gap-2 mt-2 px-1">
              {onChangeAvatar && (
                <button onClick={onChangeAvatar}
                  className="text-[11px] text-gray-500 hover:text-godot-blue transition-colors underline">
                  更换头像
                </button>
              )}
              {onChangePassword && (
                <button onClick={onChangePassword}
                  className="text-[11px] text-gray-500 hover:text-godot-blue transition-colors underline">
                  修改密码
                </button>
              )}
            </div>
          </div>
        )}
        <button
          onClick={onOpenTokenUsage}
          className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-godot-gray transition-colors text-gray-400 hover:text-white ${
            isCollapsed ? 'justify-center' : ''
          }`}
          title="Token消耗统计"
        >
          <ZapIcon className="w-5 h-5" />
          {!isCollapsed && <span>Token统计</span>}
        </button>
        <button
          onClick={onOpenProjectUpload}
          className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-godot-gray transition-colors text-gray-400 hover:text-white ${
            isCollapsed ? 'justify-center' : ''
          }`}
          title="导入Godot项目提问"
        >
          <FolderIcon className="w-5 h-5" />
          {!isCollapsed && <span>导入Godot项目提问</span>}
        </button>
        <button
          onClick={onOpenKnowledge}
          className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-godot-gray transition-colors text-gray-400 hover:text-white ${
            isCollapsed ? 'justify-center' : ''
          }`}
        >
          <BookIcon className="w-5 h-5" />
          {!isCollapsed && <span>skill库</span>}
        </button>
        <button
          onClick={onOpenSettings}
          className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-godot-gray transition-colors text-gray-400 hover:text-white ${
            isCollapsed ? 'justify-center' : ''
          }`}
        >
          <SettingsIcon className="w-5 h-5" />
          {!isCollapsed && <span>设置</span>}
        </button>
        {onOpenFeedback && (
          <button
            onClick={onOpenFeedback}
            className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-godot-gray transition-colors text-gray-400 hover:text-white ${
              isCollapsed ? 'justify-center' : ''
            }`}
            title="问题反馈"
          >
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
            </svg>
            {!isCollapsed && <span>问题反馈</span>}
          </button>
        )}
        {onOpenNotifications && (
          <button
            onClick={onOpenNotifications}
            className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-godot-gray transition-colors text-gray-400 hover:text-white ${
              isCollapsed ? 'justify-center' : ''
            }`}
            title="通知"
          >
            <div className="relative">
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
              </svg>
              {(notificationCount || 0) > 0 && (
                <span className="absolute -top-1.5 -right-1.5 min-w-[16px] h-4 flex items-center justify-center px-1 text-[10px] font-bold bg-red-500 text-white rounded-full leading-none">
                  {notificationCount! > 99 ? '99+' : notificationCount}
                </span>
              )}
            </div>
            {!isCollapsed && <span>通知</span>}
          </button>
        )}
        {user && onLogout && (
          <button
            onClick={onLogout}
            className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-red-500/10 transition-colors text-gray-500 hover:text-red-400 ${
              isCollapsed ? 'justify-center' : ''
            }`}
            title="退出登录"
          >
            <LogoutIcon className="w-5 h-5" />
            {!isCollapsed && <span>退出登录</span>}
          </button>
        )}
      </div>
    </div>
  );
}