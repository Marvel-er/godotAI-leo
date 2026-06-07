'use client';

import React from 'react';
import { UserPlus, MessageCircle, FolderUp, Zap } from 'lucide-react';
import { useStaggerAnimation } from '@/hooks/useScrollAnimation';

const steps = [
  {
    icon: UserPlus,
    step: '01',
    title: '注册账号',
    description: '使用邮箱或第三方账号快速注册，获取免费使用额度。',
  },
  {
    icon: MessageCircle,
    step: '02',
    title: '发起对话',
    description: '在聊天界面输入你的 Godot 开发问题，支持自然语言描述。',
  },
  {
    icon: FolderUp,
    step: '03',
    title: '上传项目',
    description: '可选上传项目文件，助手将结合代码上下文给出更精准的建议。',
  },
  {
    icon: Zap,
    step: '04',
    title: '获取方案',
    description: '实时流式获取代码建议、配置指导和最佳实践方案。',
  },
];

export default function Tutorial() {
  const stagger = useStaggerAnimation(steps.length, 150, 200);

  return (
    <section id="tutorial" className="py-24 px-6">
      <div className="max-w-7xl mx-auto">
        <div
          className={`text-center mb-16 transition-all duration-700 ${
            stagger.isVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'
          }`}
        >
          <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
            如何开始使用
          </h2>
          <p className="text-gray-400 max-w-2xl mx-auto">
            简单四步，即可开始使用 GodotAI 智能助手提升你的开发效率。
          </p>
        </div>

        <div ref={stagger.ref} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 relative">
          {/* Connector Line (desktop) */}
          <div
            className={`hidden lg:block absolute top-12 left-[12.5%] right-[12.5%] h-px transition-all duration-1000 ${
              stagger.visibleItems[steps.length - 1]
                ? 'bg-gradient-to-r from-transparent via-[#478cbf]/40 to-transparent'
                : 'bg-gradient-to-r from-transparent via-gray-800 to-transparent'
            }`}
          />

          {steps.map((item, i) => {
            const Icon = item.icon;
            return (
              <div
                key={item.step}
                className={`relative bg-[#1a1d22] border border-gray-800 rounded-xl p-6 text-center hover:border-[#478cbf]/40 transition-all duration-500 hover:-translate-y-1 hover:shadow-lg hover:shadow-[#478cbf]/5 ${
                  stagger.visibleItems[i] ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'
                }`}
              >
                <div className="w-14 h-14 mx-auto rounded-full bg-[#478cbf]/10 flex items-center justify-center mb-4 relative z-10">
                  <Icon size={24} className="text-[#478cbf]" />
                </div>
                <span className="text-xs font-mono text-[#478cbf] mb-2 block">
                  STEP {item.step}
                </span>
                <h3 className="text-lg font-semibold text-white mb-2">
                  {item.title}
                </h3>
                <p className="text-sm text-gray-400 leading-relaxed">
                  {item.description}
                </p>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
