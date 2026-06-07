'use client';

import React, { useEffect, useState } from 'react';

interface MembershipSuccessModalProps {
  isOpen: boolean;
  onClose: () => void;
  daysAdded?: number;
  endDate?: string;
}

export default function MembershipSuccessModal({ isOpen, onClose, daysAdded, endDate }: MembershipSuccessModalProps) {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    if (isOpen) {
      // 延迟一帧触发动画
      requestAnimationFrame(() => setVisible(true));
    } else {
      setVisible(false);
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const handleClose = () => {
    setVisible(false);
    setTimeout(onClose, 300);
  };

  return (
    <div
      className={`fixed inset-0 bg-black/60 flex items-center justify-center z-50 transition-opacity duration-300 ${visible ? 'opacity-100' : 'opacity-0'}`}
      onClick={handleClose}
    >
      <div
        className={`bg-godot-dark rounded-2xl p-8 w-full max-w-sm mx-4 border border-gray-700 text-center transition-all duration-300 ${visible ? 'scale-100 opacity-100 translate-y-0' : 'scale-90 opacity-0 translate-y-4'}`}
        onClick={(e) => e.stopPropagation()}
      >
        {/* 皇冠图标 */}
        <div className="mb-4">
          <div className="w-20 h-20 mx-auto rounded-full bg-yellow-500/10 flex items-center justify-center animate-pulse">
            <svg className="w-10 h-10 text-yellow-400" fill="currentColor" viewBox="0 0 24 24">
              <path d="M12 2L9.19 8.63L2 9.24L7.46 13.97L5.82 21L12 17.27L18.18 21L16.54 13.97L22 9.24L14.81 8.63L12 2Z" />
            </svg>
          </div>
        </div>

        {/* 恭喜文字 */}
        <h2 className="text-2xl font-bold text-white mb-2">恭喜成为会员</h2>
        <p className="text-gray-400 text-sm mb-4">您已成功激活会员权益</p>

        {/* 会员信息 */}
        <div className="bg-godot-darker rounded-xl p-4 mb-6 border border-gray-700">
          <div className="flex items-center justify-center gap-2 mb-2">
            <span className="text-yellow-400">✦</span>
            <span className="text-white font-medium">VIP 会员</span>
            <span className="text-yellow-400">✦</span>
          </div>
          {daysAdded && (
            <p className="text-sm text-gray-300">
              本次激活延长 <span className="text-godot-blue font-semibold">{daysAdded}</span> 天
            </p>
          )}
          {endDate && (
            <p className="text-xs text-gray-500 mt-1">
              有效期至 {new Date(endDate).toLocaleDateString('zh-CN')}
            </p>
          )}
        </div>

        {/* 权益列表 */}
        <div className="text-left mb-6 space-y-2">
          <div className="flex items-center gap-2 text-sm text-gray-300">
            <span className="text-green-400">✓</span>
            <span>无限次 AI 对话</span>
          </div>
          <div className="flex items-center gap-2 text-sm text-gray-300">
            <span className="text-green-400">✓</span>
            <span>项目管理与分析</span>
          </div>
          <div className="flex items-center gap-2 text-sm text-gray-300">
            <span className="text-green-400">✓</span>
            <span>技能库全部功能</span>
          </div>
        </div>

        {/* 关闭按钮 */}
        <button
          onClick={handleClose}
          className="w-full py-3 bg-godot-blue hover:bg-blue-600 text-white rounded-xl font-medium transition-colors"
        >
          开始使用
        </button>
      </div>
    </div>
  );
}
