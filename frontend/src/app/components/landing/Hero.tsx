'use client';

import React, { useState, useEffect, useRef } from 'react';
import { useRouter } from 'next/navigation';
import { ArrowRight, Sparkles } from 'lucide-react';

interface HeroProps {
  isLoggedIn?: boolean;
  onRegister?: () => void;
}

/* 打字机效果 */
function useTypewriter(texts: string[], typingSpeed = 80, deletingSpeed = 40, pauseMs = 2000) {
  const [display, setDisplay] = useState('');
  const [index, setIndex] = useState(0);
  const [isDeleting, setIsDeleting] = useState(false);

  useEffect(() => {
    const current = texts[index];
    let timer: ReturnType<typeof setTimeout>;

    if (!isDeleting && display === current) {
      timer = setTimeout(() => setIsDeleting(true), pauseMs);
    } else if (isDeleting && display === '') {
      setIsDeleting(false);
      setIndex((i) => (i + 1) % texts.length);
    } else {
      const delta = isDeleting ? deletingSpeed : typingSpeed;
      timer = setTimeout(() => {
        setDisplay(isDeleting ? current.slice(0, display.length - 1) : current.slice(0, display.length + 1));
      }, delta);
    }

    return () => clearTimeout(timer);
  }, [display, isDeleting, index, texts, typingSpeed, deletingSpeed, pauseMs]);

  return display;
}

/* 浮动粒子背景 */
function Particles() {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animId: number;
    const particles: { x: number; y: number; vx: number; vy: number; r: number; a: number }[] = [];

    const resize = () => {
      canvas.width = canvas.offsetWidth;
      canvas.height = canvas.offsetHeight;
    };
    resize();
    window.addEventListener('resize', resize);

    // 生成粒子
    for (let i = 0; i < 40; i++) {
      particles.push({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        vx: (Math.random() - 0.5) * 0.3,
        vy: (Math.random() - 0.5) * 0.3,
        r: Math.random() * 2 + 0.5,
        a: Math.random() * 0.3 + 0.05,
      });
    }

    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      for (const p of particles) {
        p.x += p.vx;
        p.y += p.vy;
        if (p.x < 0 || p.x > canvas.width) p.vx *= -1;
        if (p.y < 0 || p.y > canvas.height) p.vy *= -1;

        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(71, 140, 191, ${p.a})`;
        ctx.fill();
      }

      // 连线
      for (let i = 0; i < particles.length; i++) {
        for (let j = i + 1; j < particles.length; j++) {
          const dx = particles[i].x - particles[j].x;
          const dy = particles[i].y - particles[j].y;
          const dist = Math.sqrt(dx * dx + dy * dy);
          if (dist < 120) {
            ctx.beginPath();
            ctx.moveTo(particles[i].x, particles[i].y);
            ctx.lineTo(particles[j].x, particles[j].y);
            ctx.strokeStyle = `rgba(71, 140, 191, ${0.06 * (1 - dist / 120)})`;
            ctx.lineWidth = 0.5;
            ctx.stroke();
          }
        }
      }

      animId = requestAnimationFrame(draw);
    };
    draw();

    return () => {
      cancelAnimationFrame(animId);
      window.removeEventListener('resize', resize);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      className="absolute inset-0 w-full h-full pointer-events-none"
      style={{ opacity: 0.6 }}
    />
  );
}

const chatQuestions = [
  '如何在 Godot 4 中实现角色跳跃？',
  '怎样给敌人添加 AI 寻路行为？',
  '如何优化大型场景的渲染性能？',
  '怎么实现物品栏背包系统？',
];

export default function Hero({ isLoggedIn = false, onRegister }: HeroProps) {
  const router = useRouter();
  const typedText = useTypewriter(chatQuestions, 60, 30, 2500);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setMounted(true), 100);
    return () => clearTimeout(timer);
  }, []);

  return (
    <section className="relative min-h-screen flex items-center overflow-hidden pt-16">
      {/* 背景光效 */}
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-[600px] h-[600px] bg-[#478cbf]/10 rounded-full blur-[120px] pointer-events-none" />

      {/* 粒子 */}
      <Particles />

      <div className="max-w-7xl mx-auto px-6 w-full grid lg:grid-cols-2 gap-12 items-center relative z-10">
        {/* 左侧文案 */}
        <div className="flex flex-col gap-6">
          <div
            className={`inline-flex items-center gap-2 w-fit px-3 py-1 rounded-full border border-[#478cbf]/30 bg-[#478cbf]/10 text-[#478cbf] text-sm transition-all duration-700 ${
              mounted ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-4'
            }`}
          >
            <Sparkles size={14} className="animate-pulse" />
            <span>AI 驱动的 Godot 开发体验</span>
          </div>

          <h1
            className={`text-4xl sm:text-5xl lg:text-6xl font-bold text-white leading-tight transition-all duration-700 delay-100 ${
              mounted ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-6'
            }`}
          >
            智能助手，让
            <span className="text-[#478cbf]"> Godot </span>
            <br />
            开发更高效
          </h1>

          <p
            className={`text-lg text-gray-400 max-w-lg transition-all duration-700 delay-200 ${
              mounted ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-6'
            }`}
          >
            基于深度学习的 Godot 游戏开发智能问答系统，为你提供精准的代码建议、场景配置指导和最佳实践方案。
          </p>

          <div
            className={`flex flex-wrap gap-4 pt-2 transition-all duration-700 delay-300 ${
              mounted ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-6'
            }`}
          >
            {isLoggedIn ? (
              <button
                onClick={() => router.push('/chat')}
                className="inline-flex items-center gap-2 px-6 py-3 bg-[#478cbf] hover:bg-[#3a7aab] text-white font-medium rounded-xl transition-all hover:shadow-lg hover:shadow-[#478cbf]/20 hover:-translate-y-0.5"
              >
                进入应用
                <ArrowRight size={18} />
              </button>
            ) : (
              <button
                onClick={onRegister}
                className="inline-flex items-center gap-2 px-6 py-3 bg-[#478cbf] hover:bg-[#3a7aab] text-white font-medium rounded-xl transition-all hover:shadow-lg hover:shadow-[#478cbf]/20 hover:-translate-y-0.5"
              >
                开始使用
                <ArrowRight size={18} />
              </button>
            )}
            <a
              href="#about"
              className="inline-flex items-center gap-2 px-6 py-3 border border-gray-700 hover:border-gray-500 text-gray-300 hover:text-white font-medium rounded-xl transition-all hover:-translate-y-0.5"
            >
              了解更多
            </a>
          </div>

          <div
            className={`flex items-center gap-6 pt-4 text-sm text-gray-500 transition-all duration-700 delay-500 ${
              mounted ? 'opacity-100' : 'opacity-0'
            }`}
          >
            <span>✓ 免费注册</span>
            <span>✓ 无需信用卡</span>
            <span>✓ 即刻体验</span>
          </div>
        </div>

        {/* 右侧产品预览 */}
        <div
          className={`relative hidden lg:block transition-all duration-1000 delay-300 ${
            mounted ? 'opacity-100 translate-x-0' : 'opacity-0 translate-x-12'
          }`}
        >
          <div className="relative rounded-2xl border border-gray-800 bg-[#1a1d22] overflow-hidden shadow-2xl shadow-[#478cbf]/5">
            {/* 标题栏 */}
            <div className="flex items-center gap-2 px-4 py-3 border-b border-gray-800">
              <div className="w-3 h-3 rounded-full bg-red-500/60" />
              <div className="w-3 h-3 rounded-full bg-yellow-500/60" />
              <div className="w-3 h-3 rounded-full bg-green-500/60" />
              <span className="ml-3 text-xs text-gray-500">GodotAI 助手</span>
            </div>
            {/* 聊天预览 */}
            <div className="p-6 space-y-4">
              <div className="flex justify-end">
                <div className="bg-[#478cbf]/20 border border-[#478cbf]/30 rounded-xl rounded-br-sm px-4 py-2 max-w-[80%]">
                  <p className="text-sm text-gray-200">
                    {typedText}
                    <span className="inline-block w-0.5 h-4 bg-[#478cbf] ml-0.5 animate-pulse align-middle" />
                  </p>
                </div>
              </div>
              <div className="flex justify-start">
                <div className="bg-[#1e2128] border border-gray-800 rounded-xl rounded-bl-sm px-4 py-3 max-w-[80%]">
                  <p className="text-sm text-gray-300 mb-2">在 CharacterBody2D 的脚本中添加：</p>
                  <div className="bg-[#0f1419] rounded-lg p-3 font-mono text-xs text-[#478cbf]">
                    <span className="text-purple-400">func</span>{' '}
                    <span className="text-yellow-300">_physics_process</span>(delta):
                    <br />
                    {'  '}<span className="text-purple-400">if</span> is_on_floor(){' '}
                    <span className="text-purple-400">and</span> Input.is_action_just_pressed(&quot;jump&quot;):
                    <br />
                    {'    '}velocity.y = <span className="text-orange-300">-jump_force</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
          {/* 浮动徽章 */}
          <div className="absolute -bottom-4 -left-4 bg-[#1a1d22] border border-gray-800 rounded-xl px-4 py-3 shadow-lg animate-float">
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
              <span className="text-sm text-gray-300">实时流式回答</span>
            </div>
          </div>
          {/* 浮动徽章2 */}
          <div className="absolute -top-3 -right-3 bg-[#1a1d22] border border-gray-800 rounded-xl px-4 py-3 shadow-lg animate-float-delayed">
            <div className="flex items-center gap-2">
              <Sparkles size={14} className="text-[#478cbf]" />
              <span className="text-sm text-gray-300">AI 驱动</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
