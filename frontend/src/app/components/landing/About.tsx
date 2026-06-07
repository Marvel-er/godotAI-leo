'use client';

import React from 'react';
import {
  Bot, Zap, Shield, Globe, Clock, Target,
  Gamepad2, GraduationCap, Users, Rocket,
} from 'lucide-react';
import { useScrollAnimation, useStaggerAnimation } from '@/hooks/useScrollAnimation';

/* ── 数据 ── */

const techHighlights = [
  { icon: Bot, title: '深度学习驱动', desc: '基于大语言模型与 Godot 引擎专有知识库深度融合，理解引擎架构、API 设计和最佳实践。' },
  { icon: Zap, title: '实时流式响应', desc: '采用 SSE 流式传输技术，回答逐字呈现，首字延迟低至 200ms，开发体验如对话般流畅。' },
  { icon: Shield, title: '上下文记忆', desc: '跨会话持久化记忆系统，助手能记住你的项目结构、技术偏好和历史问题，越用越懂你。' },
  { icon: Globe, title: '多模型架构', desc: '支持 OpenAI、DeepSeek 等多种大语言模型灵活切换，平衡效果与成本。' },
];

const useCases = [
  { icon: Gamepad2, title: '独立游戏开发者', desc: '快速解决 Godot 开发中的技术难题，从场景搭建到物理引擎，从 UI 设计到网络同步。' },
  { icon: GraduationCap, title: '游戏开发学习者', desc: '通过自然语言交互学习 Godot 引擎，获取个性化教程和代码示例，加速学习曲线。' },
  { icon: Users, title: '开发团队', desc: '团队成员共享项目上下文，统一技术方案，提升协作效率和代码质量。' },
  { icon: Rocket, title: '快速原型验证', desc: '从创意到可运行原型，AI 辅助生成代码框架，大幅缩短验证周期。' },
];

const advantages = [
  { number: '7×24', label: '全天候服务', desc: '随时提问，即刻获得专业回答' },
  { number: '200ms', label: '极速响应', desc: '流式输出，开发不中断' },
  { number: '100%', label: 'Godot 专注', desc: '专为 Godot 引擎深度优化' },
  { number: '∞', label: '持续更新', desc: '知识库紧跟引擎版本迭代' },
];

/* ── 组件 ── */

export default function About() {
  const headerAnim = useScrollAnimation();
  const techStagger = useStaggerAnimation(techHighlights.length, 100, 200);
  const useCaseStagger = useStaggerAnimation(useCases.length, 100, 200);
  const statsStagger = useStaggerAnimation(advantages.length, 120, 300);

  return (
    <section id="about" className="py-24 px-6 relative overflow-hidden">
      {/* 背景装饰 */}
      <div className="absolute top-0 left-1/4 w-[400px] h-[400px] bg-[#478cbf]/5 rounded-full blur-[100px] pointer-events-none" />
      <div className="absolute bottom-0 right-1/4 w-[300px] h-[300px] bg-[#478cbf]/5 rounded-full blur-[80px] pointer-events-none" />

      <div className="max-w-7xl mx-auto relative z-10">
        {/* ── 标题 ── */}
        <div
          ref={headerAnim.ref}
          className={`text-center mb-20 transition-all duration-700 ${
            headerAnim.isVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'
          }`}
        >
          <span className="inline-block px-3 py-1 rounded-full border border-[#478cbf]/30 bg-[#478cbf]/10 text-[#478cbf] text-sm mb-4">
            关于 GodotAI
          </span>
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-white mb-6">
            专为 Godot 开发者打造的
            <br />
            <span className="text-[#478cbf]">下一代 AI 编程助手</span>
          </h2>
          <p className="text-gray-400 max-w-3xl mx-auto text-lg leading-relaxed">
            GodotAI 是一款基于深度学习的智能游戏开发助手，深度集成 Godot 引擎知识体系。
            无论你是初学者还是资深开发者，只需用自然语言描述需求，
            即可获得精准的代码建议、场景配置方案和架构设计指导。
          </p>
        </div>

        {/* ── 核心技术特点 ── */}
        <div ref={techStagger.ref} className="mb-24">
          <h3 className="text-2xl font-bold text-white text-center mb-12">核心技术特点</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
            {techHighlights.map((item, i) => {
              const Icon = item.icon;
              return (
                <div
                  key={item.title}
                  className={`group relative bg-[#1a1d22] border border-gray-800 rounded-xl p-6 hover:border-[#478cbf]/40 transition-all duration-500 ${
                    techStagger.visibleItems[i] ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-6'
                  }`}
                >
                  <div className="w-12 h-12 rounded-xl bg-[#478cbf]/10 flex items-center justify-center mb-4 group-hover:bg-[#478cbf]/20 transition-colors">
                    <Icon size={24} className="text-[#478cbf]" />
                  </div>
                  <h4 className="text-white font-semibold mb-2">{item.title}</h4>
                  <p className="text-sm text-gray-400 leading-relaxed">{item.desc}</p>
                </div>
              );
            })}
          </div>
        </div>

        {/* ── 适用场景 ── */}
        <div ref={useCaseStagger.ref} className="mb-24">
          <h3 className="text-2xl font-bold text-white text-center mb-4">适用场景</h3>
          <p className="text-gray-400 text-center max-w-2xl mx-auto mb-12">
            从个人学习到团队协作，GodotAI 覆盖游戏开发全流程。
          </p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {useCases.map((item, i) => {
              const Icon = item.icon;
              return (
                <div
                  key={item.title}
                  className={`group flex gap-5 bg-[#1a1d22] border border-gray-800 rounded-xl p-6 hover:border-[#478cbf]/40 transition-all duration-500 ${
                    useCaseStagger.visibleItems[i] ? 'opacity-100 translate-x-0' : 'opacity-0 translate-x-8'
                  }`}
                >
                  <div className="w-12 h-12 rounded-xl bg-[#478cbf]/10 flex items-center justify-center flex-shrink-0 group-hover:bg-[#478cbf]/20 transition-colors">
                    <Icon size={24} className="text-[#478cbf]" />
                  </div>
                  <div>
                    <h4 className="text-white font-semibold mb-1">{item.title}</h4>
                    <p className="text-sm text-gray-400 leading-relaxed">{item.desc}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* ── 核心优势数据 ── */}
        <div ref={statsStagger.ref}>
          <div className="bg-[#1a1d22] border border-gray-800 rounded-2xl p-8 sm:p-12">
            <h3 className="text-2xl font-bold text-white text-center mb-12">为什么选择 GodotAI</h3>
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-8">
              {advantages.map((item, i) => (
                <div
                  key={item.label}
                  className={`text-center transition-all duration-500 ${
                    statsStagger.visibleItems[i] ? 'opacity-100 scale-100' : 'opacity-0 scale-90'
                  }`}
                >
                  <div className="text-3xl sm:text-4xl font-bold text-[#478cbf] mb-2">{item.number}</div>
                  <div className="text-white font-medium mb-1">{item.label}</div>
                  <div className="text-xs text-gray-500">{item.desc}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
