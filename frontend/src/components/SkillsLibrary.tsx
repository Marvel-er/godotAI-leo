'use client';

import React, { useState, useEffect, useCallback } from 'react';
import { SkillItem, fetchSkills, createSkill, updateSkill, deleteSkill } from '@/lib/api';
import { PlusIcon, EditIcon, TrashIcon, LoadingIcon, CloseIcon } from '@/components/Icons';

interface SkillFormProps {
  isOpen: boolean;
  editingSkill: SkillItem | null;
  onClose: () => void;
  onSubmit: (data: { name: string; description: string; instructions: string; icon: string; category: string; is_godot: boolean }) => Promise<void>;
}

function SkillForm({ isOpen, editingSkill, onClose, onSubmit }: SkillFormProps) {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [instructions, setInstructions] = useState('');
  const [icon, setIcon] = useState('code');
  const [category, setCategory] = useState('custom');
  const [isGodot, setIsGodot] = useState(false);
  const [errors, setErrors] = useState<{ name?: string; description?: string }>({});
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    if (isOpen) {
      if (editingSkill) {
        setName(editingSkill.name);
        setDescription(editingSkill.description);
        setInstructions(editingSkill.instructions || '');
        setIcon(editingSkill.icon);
        setCategory(editingSkill.category);
        setIsGodot(editingSkill.is_godot);
      } else {
        setName('');
        setDescription('');
        setInstructions('');
        setIcon('code');
        setCategory('custom');
        setIsGodot(false);
      }
      setErrors({});
    }
  }, [isOpen, editingSkill]);

  const validate = (): boolean => {
    const newErrors: { name?: string; description?: string } = {};
    if (!name.trim()) newErrors.name = '请输入技能名称';
    else if (name.length > 100) newErrors.name = '技能名称不能超过100个字符';
    if (!description.trim()) newErrors.description = '请输入技能描述';
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async () => {
    if (!validate()) return;
    setSubmitting(true);
    try {
      await onSubmit({
        name: name.trim(),
        description: description.trim(),
        instructions: instructions.trim(),
        icon,
        category,
        is_godot: isGodot,
      });
      onClose();
    } catch (error) {
      const message = error instanceof Error ? error.message : '操作失败';
      if (message.includes('已存在')) {
        setErrors({ name: '技能名称已存在，请使用其他名称' });
      } else {
        alert(message);
      }
    } finally {
      setSubmitting(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && e.ctrlKey) {
      e.preventDefault();
      handleSubmit();
    } else if (e.key === 'Escape') {
      onClose();
    }
  };

  if (!isOpen) return null;

  const iconOptions = [
    { value: 'code', label: '代码' },
    { value: 'cube', label: '3D' },
    { value: 'zap', label: '性能' },
    { value: 'layout', label: 'UI' },
    { value: 'animation', label: '动画' },
    { value: 'network', label: '网络' },
    { value: 'palette', label: '着色器' },
    { value: 'puzzle', label: '插件' },
    { value: 'terminal', label: '终端' },
    { value: 'team', label: '团队' },
    { value: 'rocket', label: '工作流' },
    { value: 'image', label: '图像' },
  ];

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-[60]" onKeyDown={handleKeyDown}>
      <div className="bg-godot-dark rounded-xl w-full max-w-2xl mx-4 max-h-[90vh] overflow-hidden flex flex-col shadow-2xl">
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-700">
          <h3 className="text-lg font-semibold text-white">
            {editingSkill ? '编辑技能' : '创建技能'}
          </h3>
          <button
            onClick={onClose}
            className="p-1.5 hover:bg-godot-gray rounded-lg transition-colors"
          >
            <CloseIcon className="w-5 h-5 text-gray-400" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto px-6 py-4 space-y-5">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1.5">
              <span className="text-red-400 mr-1">*</span>技能名称
            </label>
            <input
              type="text"
              value={name}
              onChange={(e) => { setName(e.target.value); setErrors(prev => ({ ...prev, name: undefined })); }}
              placeholder="为该技能起一个简短、易识别的名称（例如 codemap）"
              className={`w-full bg-godot-darker border rounded-lg px-3 py-2.5 text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-godot-blue/50 transition-colors ${errors.name ? 'border-red-500' : 'border-gray-600'}`}
              maxLength={100}
            />
            {errors.name && <p className="text-xs text-red-400 mt-1">{errors.name}</p>}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1.5">
              <span className="text-red-400 mr-1">*</span>描述
            </label>
            <textarea
              value={description}
              onChange={(e) => { setDescription(e.target.value); setErrors(prev => ({ ...prev, description: undefined })); }}
              placeholder="该技能应该在何时使用？例如：当用户询问项目结构或文件关系时"
              rows={3}
              className={`w-full bg-godot-darker border rounded-lg px-3 py-2.5 text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-godot-blue/50 transition-colors resize-none ${errors.description ? 'border-red-500' : 'border-gray-600'}`}
            />
            {errors.description && <p className="text-xs text-red-400 mt-1">{errors.description}</p>}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1.5">
              <span className="text-red-400 mr-1">*</span>指令
            </label>
            <textarea
              value={instructions}
              onChange={(e) => setInstructions(e.target.value)}
              placeholder={`定义该技能激活时模型应如何行为。例如：\n# codemap\n## Commands\n## When to Use\n## Output Interpretation\n## Examples`}
              rows={8}
              className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2.5 text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-godot-blue/50 transition-colors resize-none font-mono"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-1.5">图标</label>
              <select
                value={icon}
                onChange={(e) => setIcon(e.target.value)}
                className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2.5 text-sm text-white focus:outline-none focus:ring-2 focus:ring-godot-blue/50 transition-colors appearance-none cursor-pointer"
              >
                {iconOptions.map(opt => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-300 mb-1.5">分类</label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full bg-godot-darker border border-gray-600 rounded-lg px-3 py-2.5 text-sm text-white focus:outline-none focus:ring-2 focus:ring-godot-blue/50 transition-colors appearance-none cursor-pointer"
              >
                <option value="custom">自定义</option>
                <option value="godot">Godot</option>
                <option value="cli">CLI工具</option>
                <option value="web">Web开发</option>
                <option value="design">设计</option>
                <option value="workflow">工作流</option>
              </select>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <label className="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                checked={isGodot}
                onChange={(e) => setIsGodot(e.target.checked)}
                className="sr-only peer"
              />
              <div className="w-9 h-5 bg-gray-600 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-4 after:w-4 after:transition-all peer-checked:bg-godot-blue"></div>
            </label>
            <span className="text-sm text-gray-300">标记为 Godot 相关技能</span>
          </div>
        </div>

        <div className="flex items-center justify-end gap-3 px-6 py-4 border-t border-gray-700">
          <button
            onClick={onClose}
            disabled={submitting}
            className="px-4 py-2 text-sm text-gray-400 hover:text-white hover:bg-godot-gray rounded-lg transition-colors disabled:opacity-50"
          >
            取消
          </button>
          <button
            onClick={handleSubmit}
            disabled={submitting}
            className="px-5 py-2 text-sm bg-godot-blue hover:bg-blue-600 text-white rounded-lg transition-colors disabled:opacity-50 flex items-center gap-2"
          >
            {submitting && <LoadingIcon className="w-4 h-4" />}
            {editingSkill ? '确认修改' : '确认创建'}
          </button>
        </div>
      </div>
    </div>
  );
}

const getIconElement = (icon: string) => {
  switch (icon) {
    case 'code':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <polyline points="16 18 22 12 16 6"></polyline>
          <polyline points="8 6 2 12 8 18"></polyline>
        </svg>
      );
    case 'cube':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path>
          <polyline points="3.27 6.96 12 12.01 20.73 6.96"></polyline>
          <line x1="12" y1="22.08" x2="12" y2="12"></line>
        </svg>
      );
    case 'zap':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
        </svg>
      );
    case 'layout':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
          <line x1="3" y1="9" x2="21" y2="9"></line>
          <line x1="9" y1="21" x2="9" y2="9"></line>
        </svg>
      );
    case 'animation':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <rect x="2" y="2" width="20" height="20" rx="2.18" ry="2.18"></rect>
          <line x1="7" y1="2" x2="7" y2="22"></line>
          <line x1="17" y1="2" x2="17" y2="22"></line>
          <line x1="2" y1="12" x2="22" y2="12"></line>
          <line x1="2" y1="7" x2="7" y2="7"></line>
          <line x1="2" y1="17" x2="7" y2="17"></line>
          <line x1="17" y1="7" x2="22" y2="7"></line>
          <line x1="17" y1="17" x2="22" y2="17"></line>
        </svg>
      );
    case 'network':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <circle cx="12" cy="12" r="10"></circle>
          <line x1="2" y1="12" x2="22" y2="12"></line>
          <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path>
        </svg>
      );
    case 'palette':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <circle cx="13.5" cy="6.5" r=".5"></circle>
          <circle cx="17.5" cy="10.5" r=".5"></circle>
          <circle cx="8.5" cy="7.5" r=".5"></circle>
          <circle cx="6.5" cy="12.5" r=".5"></circle>
          <path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2z"></path>
        </svg>
      );
    case 'puzzle':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <path d="M19.439 7.85c-.049.322.059.648.289.878l1.568 1.568c.47.47.706 1.087.706 1.704s-.235 1.233-.706 1.704l-1.611 1.611a.98.98 0 0 1-.837.276c-.47-.07-.802-.48-.968-.925a2.501 2.501 0 1 0-3.214 3.214c.446.166.855.497.925.968a.979.979 0 0 1-.276.837l-1.61 1.61a2.404 2.404 0 0 1-1.705.707 2.402 2.402 0 0 1-1.704-.706l-1.568-1.568a1.026 1.026 0 0 0-.877-.29c-.493.074-.84.504-1.02.968a2.5 2.5 0 1 1-3.237-3.237c.464-.18.894-.527.967-1.02a1.026 1.026 0 0 0-.289-.877l-1.568-1.568A2.402 2.402 0 0 1 1.998 12c0-.617.236-1.234.706-1.704L4.23 8.77c.24-.24.581-.353.917-.303.515.077.877.528 1.073 1.01a2.5 2.5 0 1 0 3.259-3.259c-.482-.196-.933-.558-1.01-1.073-.05-.336.062-.676.303-.917l1.525-1.525A2.402 2.402 0 0 1 12 1.998c.617 0 1.234.236 1.704.706l1.568 1.568c.23.23.556.338.877.29.493-.074.84-.504 1.02-.968a2.5 2.5 0 1 1 3.237 3.237c-.464.18-.894.527-.967 1.02Z"></path>
        </svg>
      );
    case 'book':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path>
          <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path>
          <line x1="8" y1="7" x2="16" y2="7"></line>
          <line x1="8" y1="11" x2="14" y2="11"></line>
        </svg>
      );
    case 'book-open':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"></path>
          <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"></path>
        </svg>
      );
    case 'cpu':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <rect x="4" y="4" width="16" height="16" rx="2" ry="2"></rect>
          <rect x="9" y="9" width="6" height="6"></rect>
          <line x1="9" y1="1" x2="9" y2="4"></line>
          <line x1="15" y1="1" x2="15" y2="4"></line>
          <line x1="9" y1="20" x2="9" y2="23"></line>
          <line x1="15" y1="20" x2="15" y2="23"></line>
          <line x1="20" y1="9" x2="23" y2="9"></line>
          <line x1="20" y1="14" x2="23" y2="14"></line>
          <line x1="1" y1="9" x2="4" y2="9"></line>
          <line x1="1" y1="14" x2="4" y2="14"></line>
        </svg>
      );
    case 'terminal':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <polyline points="4 17 10 11 4 5"></polyline>
          <line x1="12" y1="19" x2="20" y2="19"></line>
        </svg>
      );
    case 'team':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
          <circle cx="9" cy="7" r="4"></circle>
          <path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>
          <path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
        </svg>
      );
    case 'rocket':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"></path>
          <path d="M12 15l-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"></path>
          <path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"></path>
          <path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"></path>
        </svg>
      );
    case 'image':
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
          <circle cx="8.5" cy="8.5" r="1.5"></circle>
          <polyline points="21 15 16 10 5 21"></polyline>
        </svg>
      );
    default:
      return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5">
          <polyline points="16 18 22 12 16 6"></polyline>
          <polyline points="8 6 2 12 8 18"></polyline>
        </svg>
      );
  }
};

export default function SkillsLibrary() {
  const [skills, setSkills] = useState<SkillItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingSkill, setEditingSkill] = useState<SkillItem | null>(null);
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null);

  const loadSkills = useCallback(async () => {
    try {
      setLoading(true);
      const data = await fetchSkills();
      setSkills(data);
    } catch (error) {
      setToast({ message: '加载技能列表失败', type: 'error' });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadSkills();
  }, [loadSkills]);

  useEffect(() => {
    if (toast) {
      const timer = setTimeout(() => setToast(null), 3000);
      return () => clearTimeout(timer);
    }
  }, [toast]);

  const handleCreate = async (data: { name: string; description: string; instructions: string; icon: string; category: string; is_godot: boolean }) => {
    try {
      await createSkill(data);
      await loadSkills();
      setToast({ message: '技能创建成功', type: 'success' });
    } catch (error) {
      const message = error instanceof Error ? error.message : '创建技能失败';
      setToast({ message, type: 'error' });
      throw error;
    }
  };

  const handleUpdate = async (data: { name: string; description: string; instructions: string; icon: string; category: string; is_godot: boolean }) => {
    if (!editingSkill) return;
    await updateSkill(editingSkill.id, data);
    await loadSkills();
    setEditingSkill(null);
    setToast({ message: '技能更新成功', type: 'success' });
  };

  const handleDelete = async (skill: SkillItem) => {
    if (!confirm(`确定要删除技能 "${skill.name}" 吗？此操作不可撤销。`)) return;
    try {
      await deleteSkill(skill.id);
      await loadSkills();
      setToast({ message: '技能已删除', type: 'success' });
    } catch (error) {
      const message = error instanceof Error ? error.message : '删除失败';
      setToast({ message, type: 'error' });
    }
  };

  const handleEdit = (skill: SkillItem) => {
    setEditingSkill(skill);
    setShowForm(true);
  };

  const handleCloseForm = () => {
    setShowForm(false);
    setEditingSkill(null);
  };

  const godotSkills = skills.filter(s => s.is_godot);
  const otherSkills = skills.filter(s => !s.is_godot);

  const renderSkillItem = (skill: SkillItem) => (
    <div
      key={skill.id}
      className="group flex items-start gap-3 px-3 py-2.5 bg-godot-darker rounded-lg border border-gray-700/50 hover:border-gray-600/80 transition-colors"
    >
      <div className="w-9 h-9 rounded-lg bg-godot-blue/10 flex items-center justify-center flex-shrink-0 text-godot-blue mt-0.5">
        {getIconElement(skill.icon)}
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-1.5 flex-wrap">
          <span className="text-sm font-medium text-white truncate">{skill.name}</span>
          {skill.is_godot && (
            <span className="px-1.5 py-0.5 text-xs rounded bg-godot-blue/20 text-godot-blue flex-shrink-0">Godot</span>
          )}
          {skill.is_system && (
            <span className="px-1.5 py-0.5 text-xs rounded bg-gray-700 text-gray-400 flex-shrink-0">系统</span>
          )}
        </div>
        <p className="text-xs text-gray-400 mt-0.5 line-clamp-2">{skill.description}</p>
      </div>
      {!skill.is_system && (
        <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0">
          <button
            onClick={() => handleEdit(skill)}
            className="p-1.5 hover:bg-blue-500/20 rounded-lg transition-colors"
            title="编辑"
          >
            <EditIcon className="w-3.5 h-3.5 text-gray-400 hover:text-blue-400" />
          </button>
          <button
            onClick={() => handleDelete(skill)}
            className="p-1.5 hover:bg-red-500/20 rounded-lg transition-colors"
            title="删除"
          >
            <TrashIcon className="w-3.5 h-3.5 text-gray-400 hover:text-red-400" />
          </button>
        </div>
      )}
    </div>
  );

  return (
    <div className="flex flex-col h-full bg-godot-dark overflow-hidden">
      <div className="px-6 py-3 border-b border-gray-700 flex items-center justify-between flex-shrink-0">
        <h3 className="text-sm font-medium text-gray-300">可用技能</h3>
        <button
          onClick={() => { setEditingSkill(null); setShowForm(true); }}
          className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-white bg-godot-blue hover:bg-blue-600 rounded-lg transition-colors flex-shrink-0"
        >
          <PlusIcon className="w-3.5 h-3.5" />
          新增技能
        </button>
      </div>

      <div className="flex-1 min-h-0 overflow-y-auto skills-scroll px-3 py-2 pr-4 scroll-smooth">
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <LoadingIcon className="w-6 h-6 text-godot-blue" />
          </div>
        ) : (
          <div className="space-y-3 pb-2">
            {godotSkills.length > 0 && (
              <div className="space-y-1.5">
                <div className="text-xs text-gray-500 font-medium px-3 pt-1">Godot 专业技能</div>
                {godotSkills.map(renderSkillItem)}
              </div>
            )}
            {otherSkills.length > 0 && (
              <div className="space-y-1.5">
                <div className="text-xs text-gray-500 font-medium px-3 pt-1">其他技能</div>
                {otherSkills.map(renderSkillItem)}
              </div>
            )}
            {skills.length === 0 && (
              <div className="text-center py-12">
                <p className="text-sm text-gray-500">暂无技能</p>
                <p className="text-xs text-gray-600 mt-1">点击"新增技能"开始创建</p>
              </div>
            )}
          </div>
        )}
      </div>

      <SkillForm
        isOpen={showForm}
        editingSkill={editingSkill}
        onClose={handleCloseForm}
        onSubmit={editingSkill ? handleUpdate : handleCreate}
      />

      {toast && (
        <div className={`fixed bottom-6 left-1/2 -translate-x-1/2 px-4 py-2.5 rounded-lg text-sm font-medium shadow-lg z-[70] transition-all ${toast.type === 'success' ? 'bg-green-600 text-white' : 'bg-red-600 text-white'}`}>
          {toast.message}
        </div>
      )}
    </div>
  );
}
