'use client';

import React from 'react';
import { Github, Users, ExternalLink } from 'lucide-react';
import { useStaggerAnimation } from '@/hooks/useScrollAnimation';

const links = [
  {
    icon: Github,
    title: 'GitHub',
    description: '查看源代码、提交 Issue、参与贡献。',
    href: 'https://github.com',
    cta: '访问仓库',
  },
  {
    icon: Users,
    title: '开发者社区',
    description: '加入社区讨论，分享开发经验，获取帮助。',
    href: '#',
    cta: '加入社区',
  },
];

export default function Community() {
  const stagger = useStaggerAnimation(links.length, 150, 200);

  return (
    <section id="community" className="py-24 px-6">
      <div className="max-w-7xl mx-auto">
        <div
          className={`text-center mb-16 transition-all duration-700 ${
            stagger.isVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'
          }`}
        >
          <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
            加入社区
          </h2>
          <p className="text-gray-400 max-w-2xl mx-auto">
            与全球 Godot 开发者一起交流、学习、共建。
          </p>
        </div>

        <div ref={stagger.ref} className="grid grid-cols-1 md:grid-cols-2 gap-6 max-w-3xl mx-auto">
          {links.map((item, i) => {
            const Icon = item.icon;
            return (
              <a
                key={item.title}
                href={item.href}
                target="_blank"
                rel="noopener noreferrer"
                className={`group bg-[#1a1d22] border border-gray-800 rounded-xl p-6 hover:border-[#478cbf]/40 transition-all duration-500 hover:-translate-y-1 hover:shadow-lg hover:shadow-[#478cbf]/5 ${
                  stagger.visibleItems[i] ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-6'
                }`}
              >
                <div className="w-12 h-12 rounded-lg bg-[#478cbf]/10 flex items-center justify-center mb-4 group-hover:bg-[#478cbf]/20 transition-colors">
                  <Icon size={24} className="text-[#478cbf]" />
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">
                  {item.title}
                </h3>
                <p className="text-sm text-gray-400 mb-4">{item.description}</p>
                <span className="inline-flex items-center gap-1 text-sm text-[#478cbf] group-hover:gap-2 transition-all">
                  {item.cta}
                  <ExternalLink size={14} />
                </span>
              </a>
            );
          })}
        </div>
      </div>
    </section>
  );
}
