'use client';

import React, { useState, useRef, useCallback, useEffect } from 'react';

interface AvatarUploadModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: (avatarUrl: string) => void;
  currentAvatarUrl?: string | null;
  username?: string;
}

export default function AvatarUploadModal({ isOpen, onClose, onSuccess, currentAvatarUrl, username }: AvatarUploadModalProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (isOpen) {
      setSelectedFile(null);
      setPreview(null);
      setError('');
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError('');

    // Validate type
    const allowed = ['image/jpeg', 'image/png', 'image/webp'];
    if (!allowed.includes(file.type)) {
      setError('仅支持 JPG、PNG、WEBP 格式');
      return;
    }
    // Validate size
    if (file.size > 5 * 1024 * 1024) {
      setError('图片大小不能超过 5MB');
      return;
    }

    setSelectedFile(file);
    const reader = new FileReader();
    reader.onload = (e) => setPreview(e.target?.result as string);
    reader.readAsDataURL(file);
  };

  const handleUpload = async () => {
    if (!selectedFile) return;
    setLoading(true);
    setError('');

    try {
      const formData = new FormData();
      formData.append('file', selectedFile);

      const token = localStorage.getItem('auth_token');
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api'}/auth/avatar`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` },
        body: formData,
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || '上传失败');

      onSuccess(data.avatar_url);
      setTimeout(() => onClose(), 500);
    } catch (err) {
      setError(err instanceof Error ? err.message : '上传失败');
    } finally {
      setLoading(false);
    }
  };

  const getInitial = () => username?.[0]?.toUpperCase() || 'U';

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm" onClick={() => !loading && onClose()}>
      <div className="bg-godot-card border border-gray-700 rounded-xl shadow-2xl w-full max-w-sm p-6 mx-4" onClick={e => e.stopPropagation()}>
        <div className="flex items-center justify-between mb-5">
          <h3 className="text-lg font-semibold text-white">更换头像</h3>
          <button onClick={onClose} disabled={loading} className="text-gray-400 hover:text-white transition-colors">
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <div className="flex flex-col items-center gap-4">
          {/* Preview area */}
          <div className="w-28 h-28 rounded-full overflow-hidden border-2 border-gray-600 bg-godot-dark flex items-center justify-center">
            {preview ? (
              <img src={preview} alt="预览" className="w-full h-full object-cover" />
            ) : currentAvatarUrl ? (
              <img src={`${process.env.NEXT_PUBLIC_API_URL?.replace('/api', '') || 'http://localhost:8000'}${currentAvatarUrl}`} alt="头像" className="w-full h-full object-cover" />
            ) : (
              <span className="text-3xl font-bold text-godot-blue">{getInitial()}</span>
            )}
          </div>

          {/* Select button */}
          <input ref={fileInputRef} type="file" accept="image/jpeg,image/png,image/webp" onChange={handleFileSelect} className="hidden" />
          <button onClick={() => fileInputRef.current?.click()}
            className="px-4 py-2 text-sm text-gray-300 hover:text-white bg-godot-dark border border-gray-600 rounded-lg transition-colors">
            选择图片
          </button>

          <p className="text-xs text-gray-500">支持 JPG、PNG、WEBP，最大 5MB</p>

          {selectedFile && (
            <p className="text-xs text-gray-400">已选择: {selectedFile.name}</p>
          )}

          {error && (
            <div className="w-full bg-red-500/10 border border-red-500/30 rounded-lg px-3 py-2 text-sm text-red-400 text-center">{error}</div>
          )}

          {/* Upload button */}
          <div className="flex gap-3 w-full">
            <button onClick={onClose} disabled={loading}
              className="flex-1 px-4 py-2 text-sm text-gray-400 hover:text-white bg-godot-dark border border-gray-600 rounded-lg transition-colors disabled:opacity-50">
              取消
            </button>
            <button onClick={handleUpload} disabled={loading || !selectedFile}
              className="flex-1 px-4 py-2 text-sm text-white bg-godot-blue hover:bg-blue-600 rounded-lg transition-colors disabled:opacity-50 flex items-center justify-center gap-2">
              {loading && <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />}
              {loading ? '上传中...' : '上传头像'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
