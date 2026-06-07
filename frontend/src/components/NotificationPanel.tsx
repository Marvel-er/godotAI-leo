'use client';

import React, { useState, useEffect, useCallback } from 'react';
import { fetchNotifications, markNotificationRead, markAllNotificationsRead, NotificationItem } from '@/lib/api';

interface NotificationPanelProps {
  isOpen: boolean;
  onClose: () => void;
  onNavigateToFeedback?: (feedbackId: string) => void;
  onRefreshUnread?: () => void;
}

export default function NotificationPanel({ isOpen, onClose, onNavigateToFeedback, onRefreshUnread }: NotificationPanelProps) {
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [unreadCount, setUnreadCount] = useState(0);

  const loadNotifications = useCallback(async () => {
    setLoading(true);
    try {
      const data = await fetchNotifications(1, 50);
      setNotifications(data.items);
      setUnreadCount(data.unread_count);
    } catch {}
    setLoading(false);
  }, []);

  useEffect(() => {
    if (isOpen) {
      loadNotifications();
    }
  }, [isOpen, loadNotifications]);

  const handleMarkRead = async (id: string) => {
    await markNotificationRead(id);
    setNotifications((prev) => prev.map((n) => n.id === id ? { ...n, is_read: true } : n));
    setUnreadCount((prev) => Math.max(0, prev - 1));
    onRefreshUnread?.();
  };

  const handleMarkAllRead = async () => {
    await markAllNotificationsRead();
    setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
    setUnreadCount(0);
    onRefreshUnread?.();
  };

  const handleClickNotification = async (n: NotificationItem) => {
    if (!n.is_read) {
      await handleMarkRead(n.id);
    }
    if (n.reference_id && onNavigateToFeedback) {
      onNavigateToFeedback(n.reference_id);
      onClose();
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/60 z-50" onClick={onClose}>
      <div
        className="absolute right-0 top-0 h-full w-full max-w-md bg-godot-dark border-l border-gray-700 flex flex-col"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between px-4 py-3 border-b border-gray-700">
          <div className="flex items-center gap-2">
            <h3 className="text-white font-medium">通知</h3>
            {unreadCount > 0 && (
              <span className="px-1.5 py-0.5 text-xs bg-red-500/20 text-red-400 rounded-full">
                {unreadCount} 条未读
              </span>
            )}
          </div>
          <div className="flex items-center gap-2">
            {unreadCount > 0 && (
              <button
                onClick={handleMarkAllRead}
                className="text-xs text-godot-blue hover:text-blue-400 transition-colors"
              >
                全部已读
              </button>
            )}
            <button onClick={onClose} className="p-1 hover:bg-godot-gray rounded-lg transition-colors text-gray-400 hover:text-white">
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        </div>

        {/* Notification List */}
        <div className="flex-1 overflow-y-auto">
          {loading ? (
            <div className="flex items-center justify-center h-32">
              <div className="w-6 h-6 border-2 border-godot-blue border-t-transparent rounded-full animate-spin" />
            </div>
          ) : notifications.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-32 text-gray-500 text-sm">
              <svg className="w-8 h-8 mb-2 text-gray-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
              </svg>
              暂无通知
            </div>
          ) : (
            <div>
              {notifications.map((n) => (
                <div
                  key={n.id}
                  onClick={() => handleClickNotification(n)}
                  className={`px-4 py-3 border-b border-gray-700/50 cursor-pointer transition-colors hover:bg-godot-gray/50 ${
                    !n.is_read ? 'bg-godot-blue/5 border-l-2 border-l-godot-blue' : ''
                  }`}
                >
                  <div className="flex items-start justify-between mb-1">
                    <h4 className={`text-sm ${!n.is_read ? 'text-white font-medium' : 'text-gray-300'}`}>
                      {n.title}
                    </h4>
                    {!n.is_read && (
                      <span className="w-2 h-2 bg-godot-blue rounded-full flex-shrink-0 mt-1.5 ml-2" />
                    )}
                  </div>
                  <p className="text-xs text-gray-400 line-clamp-2 mb-1">{n.content}</p>
                  <span className="text-[11px] text-gray-600">
                    {new Date(n.created_at).toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
