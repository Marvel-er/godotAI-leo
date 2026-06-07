'use client';

import React from 'react';

interface MembershipGuardProps {
  /** Whether the user is a member */
  isMember: boolean;
  /** User role - admins bypass membership check */
  userRole?: string;
  /** The protected content */
  children: React.ReactNode;
  /** Callback to open invite code modal */
  onUpgrade?: () => void;
  /** Display mode */
  mode?: 'overlay' | 'block';
  /** Custom message */
  message?: string;
}

export default function MembershipGuard({ isMember, userRole, children, onUpgrade, mode = 'overlay', message }: MembershipGuardProps) {
  // Admins bypass membership check
  if (userRole === 'admin' || isMember) {
    return <>{children}</>;
  }

  if (mode === 'block') {
    return (
      <div className="flex flex-col items-center justify-center py-12 px-6 text-center">
        <div className="w-16 h-16 rounded-full bg-yellow-500/10 flex items-center justify-center mb-4">
          <svg className="w-8 h-8 text-yellow-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
          </svg>
        </div>
        <h3 className="text-lg font-semibold text-white mb-2">会员专属功能</h3>
        <p className="text-sm text-gray-400 mb-4 max-w-xs">
          {message || '此功能仅对会员用户开放，请先激活会员'}
        </p>
        {onUpgrade && (
          <button
            onClick={onUpgrade}
            className="px-6 py-2.5 bg-godot-blue hover:bg-blue-600 text-white rounded-lg text-sm font-medium transition-colors"
          >
            立即开通会员
          </button>
        )}
      </div>
    );
  }

  return (
    <div className="relative">
      <div className="blur-[1px] opacity-50 pointer-events-none select-none">
        {children}
      </div>
      <div className="absolute inset-0 flex flex-col items-center justify-center bg-godot-dark/80 backdrop-blur-sm rounded-xl">
        <div className="w-12 h-12 rounded-full bg-yellow-500/10 flex items-center justify-center mb-3">
          <svg className="w-6 h-6 text-yellow-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
          </svg>
        </div>
        <p className="text-sm text-white mb-3">
          {message || '会员专属功能'}
        </p>
        {onUpgrade && (
          <button
            onClick={onUpgrade}
            className="px-5 py-2 bg-godot-blue hover:bg-blue-600 text-white rounded-lg text-sm font-medium transition-colors"
          >
            开通会员
          </button>
        )}
      </div>
    </div>
  );
}
