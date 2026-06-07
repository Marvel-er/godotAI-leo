'use client';

import React from 'react';
import { Tag, Plus, Bug, Sparkles } from 'lucide-react';
import { useScrollAnimation, useStaggerAnimation } from '@/hooks/useScrollAnimation';

interface ChangelogEntry {
  version: string;
  date: string;
  changes: { type: 'feature' | 'fix' | 'improve'; text: string }[];
}

const changelog: ChangelogEntry[] = [
  {
    version: 'v1.2.0',
    date: '2026-06-01',
    changes: [
      { type: 'feature', text: '新增跨会话记忆系统' },
      { type: 'feature', text: '支持多模型切换（OpenAI / DeepSeek / 本地模型）' },
      { type: 'improve', text: '优化流式响应速度，延迟降低 40%' },
    ],
  },
  {
    version: 'v1.1.0',
    date: '2026-05-15',
    changes: [
      { type: 'feature', text: '新增项目文件上传与智能分析' },
      { type: 'feature', text: '知识库更新至 Godot 4.3' },
      { type: 'fix', text: '修复代码块渲染偶尔丢失格式的问题' },
    ],
  },
  {
    version: 'v1.0.0',
    date: '2026-04-20',
    changes: [
      { type: 'feature', text: '正式发布，支持基础智能问答' },
      { type: 'feature', text: '内置 Godot 4 文档知识库' },
      { type: 'feature', text: 'GDScript 代码生成与解释' },
    ],
  },
];

const typeConfig = {
  feature: { icon: Plus, color: 'text-green-400', bg: 'bg-green-400/10', label: '新增' },
  fix: { icon: Bug, color: 'text-red-400', bg: 'bg-red-400/10', label: '修复' },
  improve: { icon: Sparkles, color: 'text-yellow-400', bg: 'bg-yellow-400/10', label: '优化' },
};

export default function Changelog() {
  const headerAnim = useScrollAnimation();
  const entryStagger = useStaggerAnimation(changelog.length, 200, 200);

  return (
    <section id="changelog" className="py-24 px-6">
      <div className="max-w-7xl mx-auto">
        <div
          ref={headerAnim.ref}
          className={`text-center mb-16 transition-all duration-700 ${
            headerAnim.isVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'
          }`}
        >
          <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
            更新日志
          </h2>
          <p className="text-gray-400 max-w-2xl mx-auto">
            追踪 GodotAI 的每一次进步。
          </p>
        </div>

        <div ref={entryStagger.ref} className="relative max-w-2xl mx-auto">
          {/* Timeline Line */}
          <div className="absolute left-4 top-0 bottom-0 w-px bg-gray-800" />

          <div className="space-y-10">
            {changelog.map((entry, i) => (
              <div
                key={entry.version}
                className={`relative pl-12 transition-all duration-600 ${
                  entryStagger.visibleItems[i] ? 'opacity-100 translate-x-0' : 'opacity-0 -translate-x-6'
                }`}
              >
                {/* Dot */}
                <div className="absolute left-2.5 top-1 w-3 h-3 rounded-full bg-[#478cbf] border-2 border-[#0f1419]" />

                <div className="flex items-center gap-3 mb-3">
                  <div className="flex items-center gap-2 px-3 py-1 rounded-lg bg-[#478cbf]/10 border border-[#478cbf]/20">
                    <Tag size={12} className="text-[#478cbf]" />
                    <span className="text-sm font-mono text-[#478cbf]">
                      {entry.version}
                    </span>
                  </div>
                  <span className="text-sm text-gray-500">{entry.date}</span>
                </div>

                <ul className="space-y-2">
                  {entry.changes.map((change, j) => {
                    const config = typeConfig[change.type];
                    const Icon = config.icon;
                    return (
                      <li key={j} className="flex items-start gap-2">
                        <span
                          className={`mt-0.5 flex-shrink-0 w-5 h-5 rounded flex items-center justify-center ${config.bg}`}
                        >
                          <Icon size={12} className={config.color} />
                        </span>
                        <span className="text-sm text-gray-300">
                          {change.text}
                        </span>
                      </li>
                    );
                  })}
                </ul>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
