'use client';

import React from 'react';
import {
  MessageSquare,
  Code2,
  Brain,
  BookOpen,
  Layers,
  Cpu,
} from 'lucide-react';
import { useStaggerAnimation } from '@/hooks/useScrollAnimation';

const features = [
  {
    icon: MessageSquare,
    title: '智能问答',
    description: '基于 Godot 引擎深度知识库，精准回答开发中遇到的各类问题，支持上下文连续对话。',
    span: 'lg:col-span-2',
  },
  {
    icon: Code2,
    title: '代码生成',
    description: '根据自然语言描述自动生成 GDScript 代码片段，支持场景脚本、资源管理等常见场景。',
    span: '',
  },
  {
    icon: Brain,
    title: '记忆系统',
    description: '持久化对话记忆，跨会话保持上下文理解，让助手真正了解你的项目。',
    span: '',
  },
  {
    icon: BookOpen,
    title: '知识库',
    description: '内置 Godot 4 完整文档与社区最佳实践，持续更新，覆盖引擎全部模块。',
    span: 'lg:col-span-2',
  },
  {
    icon: Layers,
    title: '上下文理解',
    description: '支持上传项目文件，智能分析代码结构和场景层级，提供精准的上下文建议。',
    span: 'lg:col-span-2',
  },
  {
    icon: Cpu,
    title: '多模型支持',
    description: '灵活接入多种大语言模型，按需切换，平衡效果与成本。',
    span: '',
  },
];

export default function Features() {
  const stagger = useStaggerAnimation(features.length, 100, 150);

  return (
    <section id="features" className="py-24 px-6">
      <div className="max-w-7xl mx-auto">
        <div
          className={`text-center mb-16 transition-all duration-700 ${
            stagger.isVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'
          }`}
        >
          <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
            强大的核心功能
          </h2>
          <p className="text-gray-400 max-w-2xl mx-auto">
            专为 Godot 开发者打造的 AI 助手，从问答到代码生成，全方位提升开发效率。
          </p>
        </div>

        <div ref={stagger.ref} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {features.map((feature, i) => {
            const Icon = feature.icon;
            return (
              <div
                key={feature.title}
                className={`group relative bg-[#1a1d22] border border-gray-800 rounded-xl p-6 hover:border-[#478cbf]/40 transition-all duration-500 hover:-translate-y-1 hover:shadow-lg hover:shadow-[#478cbf]/5 ${feature.span} ${
                  stagger.visibleItems[i] ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-6'
                }`}
              >
                <div className="w-10 h-10 rounded-lg bg-[#478cbf]/10 flex items-center justify-center mb-4 group-hover:bg-[#478cbf]/20 transition-colors">
                  <Icon size={20} className="text-[#478cbf]" />
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">
                  {feature.title}
                </h3>
                <p className="text-sm text-gray-400 leading-relaxed">
                  {feature.description}
                </p>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
