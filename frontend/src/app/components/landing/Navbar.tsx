'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { Menu, X, User, LogOut } from 'lucide-react';

const navLinks = [
  { label: '关于', href: '#about' },
  { label: '功能', href: '#features' },
  { label: '公告', href: '#announcements' },
  { label: '教程', href: '#tutorial' },
  { label: '社区', href: '#community' },
];

interface NavbarProps {
  isLoggedIn?: boolean;
  username?: string;
  onLogin?: () => void;
  onRegister?: () => void;
  onLogout?: () => void;
}

export default function Navbar({
  isLoggedIn = false,
  username,
  onLogin,
  onRegister,
  onLogout,
}: NavbarProps) {
  const [scrolled, setScrolled] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const router = useRouter();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 10);
    window.addEventListener('scroll', onScroll);
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  return (
    <nav
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${
        scrolled
          ? 'bg-[#0f1419]/90 backdrop-blur-md border-b border-gray-800'
          : 'bg-transparent'
      }`}
    >
      <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
        {/* Logo */}
        <Link href="/" className="flex items-center gap-2.5">
          <img
            src="/assets/godot-assistant-avatar.png"
            alt="GodotAI Logo"
            className="w-9 h-9 rounded-lg object-cover"
          />
          <div className="flex items-baseline gap-0.5">
            <span className="text-xl font-bold text-[#478cbf]">Godot</span>
            <span className="text-xl font-bold text-white">AI</span>
          </div>
        </Link>

        {/* Desktop Nav */}
        <div className="hidden md:flex items-center gap-8">
          {navLinks.map((link) => (
            <a
              key={link.href}
              href={link.href}
              className="text-gray-400 hover:text-white transition-colors text-sm"
            >
              {link.label}
            </a>
          ))}
        </div>

        {/* Desktop Auth */}
        <div className="hidden md:flex items-center gap-3">
          {isLoggedIn ? (
            <>
              <div className="flex items-center gap-2 px-3 py-1.5 text-sm text-gray-300">
                <User size={16} className="text-[#478cbf]" />
                <span>{username || '用户'}</span>
              </div>
              <button
                onClick={() => router.push('/chat')}
                className="px-4 py-2 text-sm bg-[#478cbf] hover:bg-[#3a7aab] text-white rounded-lg transition-colors"
              >
                进入应用
              </button>
              <button
                onClick={onLogout}
                className="p-2 text-gray-400 hover:text-white transition-colors"
                title="退出登录"
              >
                <LogOut size={16} />
              </button>
            </>
          ) : (
            <>
              <button
                onClick={onLogin}
                className="px-4 py-2 text-sm text-gray-300 hover:text-white transition-colors"
              >
                登录
              </button>
              <button
                onClick={onRegister}
                className="px-4 py-2 text-sm bg-[#478cbf] hover:bg-[#3a7aab] text-white rounded-lg transition-colors"
              >
                注册
              </button>
            </>
          )}
        </div>

        {/* Mobile Toggle */}
        <button
          className="md:hidden text-gray-400 hover:text-white"
          onClick={() => setMobileOpen(!mobileOpen)}
        >
          {mobileOpen ? <X size={24} /> : <Menu size={24} />}
        </button>
      </div>

      {/* Mobile Menu */}
      {mobileOpen && (
        <div className="md:hidden bg-[#0f1419]/95 backdrop-blur-md border-b border-gray-800">
          <div className="px-6 py-4 flex flex-col gap-4">
            {navLinks.map((link) => (
              <a
                key={link.href}
                href={link.href}
                className="text-gray-400 hover:text-white transition-colors"
                onClick={() => setMobileOpen(false)}
              >
                {link.label}
              </a>
            ))}
            <hr className="border-gray-800" />
            {isLoggedIn ? (
              <>
                <div className="flex items-center gap-2 text-sm text-gray-300">
                  <User size={16} className="text-[#478cbf]" />
                  <span>{username || '用户'}</span>
                </div>
                <button
                  onClick={() => { setMobileOpen(false); router.push('/chat'); }}
                  className="px-4 py-2 bg-[#478cbf] hover:bg-[#3a7aab] text-white rounded-lg text-center transition-colors"
                >
                  进入应用
                </button>
                <button
                  onClick={() => { setMobileOpen(false); onLogout?.(); }}
                  className="flex items-center gap-2 text-gray-400 hover:text-white transition-colors"
                >
                  <LogOut size={16} />
                  <span>退出登录</span>
                </button>
              </>
            ) : (
              <>
                <button
                  onClick={() => { setMobileOpen(false); onLogin?.(); }}
                  className="text-gray-300 hover:text-white transition-colors text-left"
                >
                  登录
                </button>
                <button
                  onClick={() => { setMobileOpen(false); onRegister?.(); }}
                  className="px-4 py-2 bg-[#478cbf] hover:bg-[#3a7aab] text-white rounded-lg text-center transition-colors"
                >
                  注册
                </button>
              </>
            )}
          </div>
        </div>
      )}
    </nav>
  );
}
