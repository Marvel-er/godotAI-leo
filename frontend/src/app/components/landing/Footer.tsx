'use client';

import React from 'react';
import Link from 'next/link';
import { Github, Twitter, MessageCircle } from 'lucide-react';

const footerLinks = [
  {
    title: '产品',
    links: [
      { label: '功能介绍', href: '#features' },
      { label: '使用教程', href: '#tutorial' },
      { label: '更新日志', href: '#changelog' },
      { label: '定价方案', href: '#' },
    ],
  },
  {
    title: '社区',
    links: [
      { label: 'GitHub', href: 'https://github.com' },
      { label: '开发者论坛', href: '#' },
      { label: '贡献指南', href: '#' },
    ],
  },
  {
    title: '法律',
    links: [
      { label: '服务条款', href: '#' },
      { label: '隐私政策', href: '#' },
      { label: 'Cookie 政策', href: '#' },
    ],
  },
];

const socials = [
  { icon: Github, href: 'https://github.com', label: 'GitHub' },
  { icon: Twitter, href: '#', label: 'Twitter' },
  { icon: MessageCircle, href: '#', label: 'Discord' },
];

export default function Footer() {
  return (
    <footer className="border-t border-gray-800 bg-[#0f1419]">
      <div className="max-w-7xl mx-auto px-6 py-16">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-10">
          {/* Brand */}
          <div className="col-span-2 md:col-span-1">
            <Link href="/" className="inline-flex items-center gap-2 mb-4">
              <img
                src="/assets/godot-assistant-avatar.png"
                alt="GodotAI Logo"
                className="w-8 h-8 rounded-lg object-cover"
              />
              <div className="flex items-baseline gap-0.5">
                <span className="text-lg font-bold text-[#478cbf]">Godot</span>
                <span className="text-lg font-bold text-white">AI</span>
              </div>
            </Link>
            <p className="text-sm text-gray-500 leading-relaxed mb-6">
              专为 Godot 游戏引擎打造的 AI 智能助手，让开发更高效。
            </p>
            <div className="flex gap-3">
              {socials.map((s) => {
                const Icon = s.icon;
                return (
                  <a
                    key={s.label}
                    href={s.href}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="w-9 h-9 rounded-lg bg-[#1a1d22] border border-gray-800 flex items-center justify-center text-gray-500 hover:text-[#478cbf] hover:border-[#478cbf]/40 transition-colors"
                    aria-label={s.label}
                  >
                    <Icon size={16} />
                  </a>
                );
              })}
            </div>
          </div>

          {/* Link Columns */}
          {footerLinks.map((group) => (
            <div key={group.title}>
              <h4 className="text-sm font-semibold text-white mb-4">
                {group.title}
              </h4>
              <ul className="space-y-2.5">
                {group.links.map((link) => (
                  <li key={link.label}>
                    <a
                      href={link.href}
                      className="text-sm text-gray-500 hover:text-gray-300 transition-colors"
                    >
                      {link.label}
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        {/* Bottom Bar */}
        <div className="mt-12 pt-6 border-t border-gray-800 flex flex-col sm:flex-row justify-between items-center gap-4">
          <p className="text-xs text-gray-600">
            &copy; {new Date().getFullYear()} GodotAI. All rights reserved.
          </p>
          <p className="text-xs text-gray-600">
            GodotAI引擎商标归个人开发者Leo所有
          </p>
        </div>
      </div>
    </footer>
  );
}
