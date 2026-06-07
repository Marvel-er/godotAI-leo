'use client';

import React, { useState, useEffect, useRef } from 'react';
import { testModelConnection } from '@/lib/api';

interface SettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSave: (config: ModelConfig) => void;
  currentConfig?: ModelConfig;
}

interface ModelConfig {
  provider: string;
  api_key: string;
  api_base: string;
  model_name: string;
  temperature: number;
  max_tokens: number;
}

const defaultConfig: ModelConfig = {
  provider: 'openai',
  api_key: '',
  api_base: 'https://api.openai.com/v1',
  model_name: 'gpt-3.5-turbo',
  temperature: 0.7,
  max_tokens: 4096,
};

const providerPresets: Record<string, Partial<ModelConfig>> = {
  openai: {
    api_base: 'https://api.openai.com/v1',
    model_name: 'gpt-3.5-turbo',
  },
  deepseek: {
    api_base: 'https://api.deepseek.com/v1',
    model_name: 'deepseek-chat',
  },
  moonshot: {
    api_base: 'https://api.moonshot.cn/v1',
    model_name: 'moonshot-v1-8k',
  },
  zhipu: {
    api_base: 'https://open.bigmodel.cn/api/paas/v4',
    model_name: 'glm-4',
  },
  ollama: {
    api_base: 'http://localhost:11434/v1',
    model_name: 'llama3.2',
  },
  custom: {
    api_base: '',
    model_name: '',
  },
};

const providerModelLists: Record<string, string[]> = {
  openai: [
    'gpt-4.1',
    'gpt-4.1-mini',
    'gpt-4.1-nano',
    'gpt-4o',
    'gpt-4o-mini',
    'gpt-3.5-turbo',
    'gpt-4-turbo',
    'o1',
    'o1-mini',
    'o3-mini',
  ],
  deepseek: [
    'deepseek-chat',
    'deepseek-reasoner',
    'deepseek-coder',
  ],
  moonshot: [
    'moonshot-v1-8k',
    'moonshot-v1-32k',
    'moonshot-v1-128k',
  ],
  zhipu: [
    'glm-4',
    'glm-4-plus',
    'glm-4-air',
    'glm-4-airx',
    'glm-4-flash',
    'glm-4v',
    'glm-4-alltools',
    'chatglm_turbo',
  ],
  ollama: [
    'llama3.2',
    'llama3.1',
    'llama3',
    'mistral',
    'codellama',
    'phi3',
    'gemma2',
    'qwen2.5',
    'qwen2.5-coder',
  ],
};

const providerLabels: Record<string, string> = {
  openai: 'OpenAI',
  deepseek: 'DeepSeek',
  moonshot: 'Moonshot',
  zhipu: '智谱',
  ollama: 'Ollama',
  custom: '自定义',
};

export default function SettingsModal({ isOpen, onClose, onSave, currentConfig }: SettingsModalProps) {
  const [config, setConfig] = useState<ModelConfig>(defaultConfig);
  const [showApiKey, setShowApiKey] = useState(false);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [testResult, setTestResult] = useState<{ success: boolean; message: string } | null>(null);
  const [testing, setTesting] = useState(false);
  const [showModelDropdown, setShowModelDropdown] = useState(false);
  const [manualModelName, setManualModelName] = useState('');
  const [inputMode, setInputMode] = useState<'select' | 'manual'>('select');
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (isOpen) {
      const preset = providerPresets[currentConfig?.provider || 'openai'];
      setConfig({
        provider: currentConfig?.provider || 'openai',
        api_key: '',
        api_base: currentConfig?.api_base || preset?.api_base || 'https://api.openai.com/v1',
        model_name: currentConfig?.model_name || preset?.model_name || 'gpt-3.5-turbo',
        temperature: currentConfig?.temperature ?? 0.7,
        max_tokens: currentConfig?.max_tokens ?? 4096,
      });
      setManualModelName(currentConfig?.model_name || preset?.model_name || 'gpt-3.5-turbo');
      setShowApiKey(false);
      setErrors({});
      setTestResult(null);
      setTesting(false);
      setShowModelDropdown(false);
    }
  }, [isOpen, currentConfig]);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setShowModelDropdown(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  if (!isOpen) return null;

  const handleProviderChange = (provider: string) => {
    const preset = providerPresets[provider];
    const models = providerModelLists[provider];
    const defaultModel = models?.[0] || preset?.model_name || '';

    setConfig({
      ...config,
      provider,
      api_base: preset?.api_base || '',
      model_name: defaultModel,
    });
    setManualModelName(defaultModel);
    setInputMode('select');
    setErrors({});
    setTestResult(null);
  };

  const handleModelSelect = (model: string) => {
    setConfig({ ...config, model_name: model });
    setManualModelName(model);
    setInputMode('select');
    setShowModelDropdown(false);
  };

  const handleManualModelChange = (value: string) => {
    setManualModelName(value);
    setConfig({ ...config, model_name: value });
    setInputMode('manual');
  };

  const validate = (): boolean => {
    const newErrors: Record<string, string> = {};
    if (!config.api_key.trim()) {
      newErrors.api_key = '请输入API密钥';
    }
    if (!config.api_base.trim()) {
      newErrors.api_base = '请输入API基础URL';
    } else {
      try {
        new URL(config.api_base);
      } catch {
        newErrors.api_base = '请输入有效的URL';
      }
    }
    if (!config.model_name.trim()) {
      newErrors.model_name = '请输入或选择模型名称';
    }
    if (config.temperature < 0 || config.temperature > 2) {
      newErrors.temperature = '温度范围：0 - 2';
    }
    if (config.max_tokens < 1 || config.max_tokens > 128000) {
      newErrors.max_tokens = '最大Tokens范围：1 - 128000';
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const classifyError = (message: string): string => {
    if (message.includes('API key') || message.includes('apikey') || message.includes('API密钥') || message.includes('401')) {
      return 'API密钥无效，请检查密钥是否正确';
    }
    if (message.includes('connection') || message.includes('connect') || message.includes('ENOTFOUND') || message.includes('网络')) {
      return '网络连接失败，请检查API基础URL是否正确';
    }
    if (message.includes('404') || message.includes('not found')) {
      return 'API端点不存在，请检查URL是否正确';
    }
    if (message.includes('timeout') || message.includes('超时')) {
      return '请求超时，请检查网络连接或稍后重试';
    }
    if (message.includes('rate limit') || message.includes('429')) {
      return '请求频率过高，请稍后重试';
    }
    return message;
  };

  const handleTest = async () => {
    if (!validate()) return;
    setTesting(true);
    setTestResult(null);
    try {
      const result = await testModelConnection({
        provider: config.provider,
        api_key: config.api_key,
        api_base: config.api_base,
        model_name: config.model_name,
      });
      if (result.success) {
        setTestResult({ success: true, message: '连接成功！模型可用' });
      } else {
        const friendlyMessage = classifyError(result.message);
        setTestResult({ success: false, message: friendlyMessage });
      }
    } catch (err: any) {
      const rawMessage = err.message || '测试连接失败';
      const friendlyMessage = classifyError(rawMessage);
      setTestResult({ success: false, message: friendlyMessage });
    } finally {
      setTesting(false);
    }
  };

  const handleSave = () => {
    if (!validate()) return;
    onSave(config);
    onClose();
  };

  const currentModels = providerModelLists[config.provider] || [];
  const filteredModels = currentModels.filter(m =>
    m.toLowerCase().includes(manualModelName.toLowerCase())
  );

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" role="dialog" aria-modal="true" aria-label="模型设置">
      <div className="bg-godot-dark rounded-2xl w-full max-w-lg mx-4 overflow-hidden">
        <div className="flex items-center justify-between p-4 border-b border-gray-700">
          <h2 className="text-lg font-semibold text-white">模型设置</h2>
          <button
            onClick={onClose}
            aria-label="关闭"
            className="p-1 hover:bg-godot-gray rounded-lg transition-colors"
          >
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5 text-gray-400">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </button>
        </div>

        <div className="p-4 space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              模型提供商
            </label>
            <div className="grid grid-cols-3 gap-2">
              {Object.entries(providerLabels).map(([key, label]) => (
                <button
                  key={key}
                  onClick={() => handleProviderChange(key)}
                  className={`px-3 py-2 rounded-lg text-sm transition-colors ${
                    config.provider === key
                      ? 'bg-godot-blue text-white'
                      : 'bg-godot-gray text-gray-300 hover:bg-godot-light'
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              API密钥
            </label>
            <div className="relative">
              <input
                type={showApiKey ? 'text' : 'password'}
                value={config.api_key}
                onChange={(e) => setConfig({ ...config, api_key: e.target.value })}
                placeholder="输入API密钥"
                aria-label="API密钥"
                className={`w-full px-3 py-2 bg-godot-gray border rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-godot-blue ${
                  errors.api_key ? 'border-red-500' : 'border-gray-600'
                }`}
              />
              <button
                onClick={() => setShowApiKey(!showApiKey)}
                className="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 hover:text-white text-xs"
              >
                {showApiKey ? '隐藏' : '显示'}
              </button>
            </div>
            {errors.api_key && (
              <p className="mt-1 text-xs text-red-400">{errors.api_key}</p>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              API基础URL
            </label>
            <input
              type="text"
              value={config.api_base}
              onChange={(e) => setConfig({ ...config, api_base: e.target.value })}
              placeholder={config.provider === 'custom' ? 'https://api.your-provider.com/v1' : 'https://api.openai.com/v1'}
              aria-label="API基础URL"
              className={`w-full px-3 py-2 bg-godot-gray border rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-godot-blue ${
                errors.api_base ? 'border-red-500' : 'border-gray-600'
              }`}
            />
            {errors.api_base && (
              <p className="mt-1 text-xs text-red-400">{errors.api_base}</p>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              模型名称
            </label>
            <div className="relative" ref={dropdownRef}>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={manualModelName}
                  onChange={(e) => handleManualModelChange(e.target.value)}
                  onFocus={() => currentModels.length > 0 && setShowModelDropdown(true)}
                  placeholder={config.provider === 'custom' ? 'your-model-name' : '选择或输入模型名称'}
                  aria-label="模型名称"
                  className={`flex-1 px-3 py-2 bg-godot-gray border rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-godot-blue ${
                    errors.model_name ? 'border-red-500' : 'border-gray-600'
                  }`}
                />
                {currentModels.length > 0 && (
                  <button
                    onClick={() => setShowModelDropdown(!showModelDropdown)}
                    className="px-3 py-2 bg-godot-gray border border-gray-600 rounded-lg text-gray-400 hover:text-white hover:border-godot-blue transition-colors"
                    title="选择模型"
                  >
                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-4 h-4">
                      <polyline points="6 9 12 15 18 9"></polyline>
                    </svg>
                  </button>
                )}
              </div>
              {showModelDropdown && currentModels.length > 0 && (
                <div className="absolute z-10 w-full mt-1 bg-godot-dark border border-gray-600 rounded-lg shadow-xl max-h-48 overflow-y-auto">
                  {filteredModels.length > 0 ? (
                    filteredModels.map((model) => (
                      <button
                        key={model}
                        onClick={() => handleModelSelect(model)}
                        className={`w-full px-3 py-2 text-sm text-left hover:bg-godot-light transition-colors ${
                          config.model_name === model
                            ? 'text-godot-blue bg-godot-gray'
                            : 'text-gray-300'
                        }`}
                      >
                        {model}
                      </button>
                    ))
                  ) : (
                    <div className="px-3 py-2 text-sm text-gray-500">
                      无匹配模型，请手动输入
                    </div>
                  )}
                </div>
              )}
            </div>
            {errors.model_name && (
              <p className="mt-1 text-xs text-red-400">{errors.model_name}</p>
            )}
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                温度 (Temperature)
              </label>
              <input
                type="range"
                min="0"
                max="2"
                step="0.1"
                value={config.temperature}
                onChange={(e) => setConfig({ ...config, temperature: parseFloat(e.target.value) })}
                aria-label="温度"
                className="w-full accent-godot-blue"
              />
              <div className="flex justify-between text-xs text-gray-500 mt-1">
                <span>0 (精确)</span>
                <span className="text-godot-blue font-medium">{config.temperature.toFixed(1)}</span>
                <span>2 (创意)</span>
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                最大Tokens
              </label>
              <input
                type="number"
                min="1"
                max="128000"
                value={config.max_tokens}
                onChange={(e) => setConfig({ ...config, max_tokens: parseInt(e.target.value) || 0 })}
                aria-label="最大Tokens"
                className={`w-full px-3 py-2 bg-godot-gray border rounded-lg text-white focus:outline-none focus:border-godot-blue ${
                  errors.max_tokens ? 'border-red-500' : 'border-gray-600'
                }`}
              />
              {errors.max_tokens && (
                <p className="mt-1 text-xs text-red-400">{errors.max_tokens}</p>
              )}
            </div>
          </div>

          {testResult && (
            <div className={`p-3 rounded-lg text-sm flex items-center gap-2 ${
              testResult.success
                ? 'bg-green-900/30 text-green-400 border border-green-700'
                : 'bg-red-900/30 text-red-400 border border-red-700'
            }`}>
              <span className="text-lg">{testResult.success ? '✓' : '✗'}</span>
              <span>{testResult.message}</span>
            </div>
          )}
        </div>

        <div className="flex items-center justify-between p-4 border-t border-gray-700">
          <button
            onClick={handleTest}
            disabled={testing}
            className={`px-4 py-2 rounded-lg text-sm transition-colors ${
              testing
                ? 'bg-godot-gray text-gray-500 cursor-not-allowed'
                : testResult?.success
                  ? 'bg-green-600 text-white hover:bg-green-700'
                  : testResult
                    ? 'bg-red-600/20 text-red-400 hover:bg-red-600/30'
                    : 'bg-godot-gray text-gray-300 hover:bg-godot-light'
            }`}
          >
            {testing ? (
              <span className="flex items-center gap-2">
                <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                测试中...
              </span>
            ) : (
              '测试连接'
            )}
          </button>
          <div className="flex items-center gap-3">
            <button
              onClick={onClose}
              className="px-4 py-2 text-gray-300 hover:text-white transition-colors"
            >
              取消
            </button>
            <button
              onClick={handleSave}
              className="px-4 py-2 bg-godot-blue hover:bg-blue-600 text-white rounded-lg transition-colors"
            >
              保存
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
