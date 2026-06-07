'use client';

import React, { useState, useEffect } from 'react';
import { Megaphone, ChevronRight, X } from 'lucide-react';

interface AnnouncementItem {
  id: string;
  title: string;
  content: string;
  is_active: boolean;
  priority: string;
  author_name?: string;
  created_at: string;
  updated_at: string;
}

const PRIORITY_LABELS: Record<string, { label: string; color: string }> = {
  normal: { label: '普通', color: 'bg-gray-500/10 text-gray-400' },
  important: { label: '重要', color: 'bg-yellow-500/10 text-yellow-400' },
  urgent: { label: '紧急', color: 'bg-red-500/10 text-red-400' },
};

type Category = '全部' | '重要' | '紧急';

const categories: Category[] = ['全部', '重要', '紧急'];

export default function Announcements() {
  const [activeCategory, setActiveCategory] = useState<Category>('全部');
  const [selectedAnnouncement, setSelectedAnnouncement] = useState<AnnouncementItem | null>(null);
  const [announcements, setAnnouncements] = useState<AnnouncementItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchAnnouncements = async () => {
      try {
        const baseUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';
        const res = await fetch(`${baseUrl}/announcements/public`);
        if (!res.ok) throw new Error('获取公告失败');
        const data = await res.json();
        setAnnouncements(data.items || []);
      } catch (err) {
        setError(err instanceof Error ? err.message : '加载失败');
      } finally {
        setLoading(false);
      }
    };
    fetchAnnouncements();
  }, []);

  const filtered =
    activeCategory === '全部'
      ? announcements
      : announcements.filter((a) => {
          if (activeCategory === '重要') return a.priority === 'important';
          if (activeCategory === '紧急') return a.priority === 'urgent';
          return true;
        });

  const formatDate = (dateStr: string) => {
    try {
      return new Date(dateStr).toLocaleDateString('zh-CN');
    } catch {
      return dateStr;
    }
  };

  const getPriorityLabel = (priority: string) => {
    return PRIORITY_LABELS[priority] || PRIORITY_LABELS.normal;
  };

  return (
    <section id="announcements" className="py-24 px-6">
      <div className="max-w-7xl mx-auto">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-12">
          <div>
            <h2 className="text-3xl sm:text-4xl font-bold text-white mb-2">
              最新公告
            </h2>
            <p className="text-gray-400">了解 GodotAI 的最新动态与更新。</p>
          </div>
          {/* Category Tabs */}
          <div className="flex gap-2">
            {categories.map((cat) => (
              <button
                key={cat}
                onClick={() => setActiveCategory(cat)}
                className={`px-4 py-2 text-sm rounded-lg transition-colors ${
                  activeCategory === cat
                    ? 'bg-[#478cbf] text-white'
                    : 'bg-[#1a1d22] text-gray-400 hover:text-white border border-gray-800'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-16">
            <div className="w-8 h-8 border-2 border-[#478cbf] border-t-transparent rounded-full animate-spin" />
          </div>
        ) : error ? (
          <div className="text-center py-16">
            <p className="text-gray-500">{error}</p>
          </div>
        ) : filtered.length === 0 ? (
          <div className="text-center py-16">
            <Megaphone size={40} className="text-gray-600 mx-auto mb-3" />
            <p className="text-gray-500">暂无公告</p>
          </div>
        ) : (
          <div className="grid gap-4">
            {filtered.map((item) => {
              const priorityInfo = getPriorityLabel(item.priority);
              return (
                <button
                  key={item.id}
                  onClick={() => setSelectedAnnouncement(item)}
                  className="w-full text-left bg-[#1a1d22] border border-gray-800 rounded-xl p-5 hover:border-[#478cbf]/40 transition-colors group"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex items-start gap-4 min-w-0">
                      <div className="w-9 h-9 rounded-lg bg-[#478cbf]/10 flex items-center justify-center flex-shrink-0 mt-0.5">
                        <Megaphone size={16} className="text-[#478cbf]" />
                      </div>
                      <div className="min-w-0">
                        <div className="flex items-center gap-2 mb-1">
                          <span className={`text-xs px-2 py-0.5 rounded ${priorityInfo.color}`}>
                            {priorityInfo.label}
                          </span>
                          <span className="text-xs text-gray-500">{formatDate(item.created_at)}</span>
                          {item.author_name && (
                            <span className="text-xs text-gray-600">· {item.author_name}</span>
                          )}
                        </div>
                        <h3 className="text-white font-medium truncate">
                          {item.title}
                        </h3>
                        <p className="text-sm text-gray-400 mt-1 line-clamp-1">
                          {item.content}
                        </p>
                      </div>
                    </div>
                    <ChevronRight
                      size={18}
                      className="text-gray-600 group-hover:text-[#478cbf] transition-colors flex-shrink-0 mt-2"
                    />
                  </div>
                </button>
              );
            })}
          </div>
        )}

        {/* Detail Modal */}
        {selectedAnnouncement && (
          <div
            className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm px-4"
            onClick={() => setSelectedAnnouncement(null)}
          >
            <div
              className="bg-[#1a1d22] border border-gray-800 rounded-2xl max-w-lg w-full p-6 relative"
              onClick={(e) => e.stopPropagation()}
            >
              <button
                onClick={() => setSelectedAnnouncement(null)}
                className="absolute top-4 right-4 text-gray-500 hover:text-white transition-colors"
              >
                <X size={20} />
              </button>
              <div className="flex items-center gap-2 mb-3">
                <span className={`text-xs px-2 py-0.5 rounded ${getPriorityLabel(selectedAnnouncement.priority).color}`}>
                  {getPriorityLabel(selectedAnnouncement.priority).label}
                </span>
                <span className="text-xs text-gray-500">
                  {formatDate(selectedAnnouncement.created_at)}
                </span>
                {selectedAnnouncement.author_name && (
                  <span className="text-xs text-gray-600">· {selectedAnnouncement.author_name}</span>
                )}
              </div>
              <h3 className="text-xl font-bold text-white mb-4">
                {selectedAnnouncement.title}
              </h3>
              <p className="text-gray-400 leading-relaxed whitespace-pre-wrap">
                {selectedAnnouncement.content}
              </p>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
