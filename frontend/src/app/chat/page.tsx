'use client';

import React, { useState, useRef, useEffect, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import Sidebar from '@/components/Sidebar';
import ChatMessage, { TypingIndicator, WelcomeMessage } from '@/components/ChatMessage';
import ChatInput from '@/components/ChatInput';
import SettingsModal from '@/components/SettingsModal';
import KnowledgePanel from '@/components/KnowledgePanel';
import TokenUsagePanel from '@/components/TokenUsagePanel';
import ProjectUploadModal from '@/components/ProjectUploadModal';
import ProjectQAChat from '@/components/ProjectQAChat';
import ProjectGraph from '@/components/ProjectGraph';
import InviteCodeModal from '@/components/InviteCodeModal';
import FeedbackModal from '@/components/FeedbackModal';
import MembershipSuccessModal from '@/components/MembershipSuccessModal';
import MembershipGuard from '@/components/MembershipGuard';
import NotificationPanel from '@/components/NotificationPanel';
import ChangePasswordModal from '@/components/ChangePasswordModal';
import AvatarUploadModal from '@/components/AvatarUploadModal';
import { streamChat, fetchConversations, fetchConversation, deleteConversation, addModel, fetchModels, deleteModelById, renameConversation, fetchUnreadCount } from '@/lib/api';
import { GodotProject } from '@/lib/projects';
import { useAuth } from '@/contexts/AuthContext';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp?: string;
}

interface Conversation {
  id: string;
  title: string;
  updated_at: string;
  message_count: number;
}

export default function ChatPage() {
  const { user, isLoading: authLoading, isLoggedIn, logout } = useAuth();
  const router = useRouter();

  // 认证保护：未登录跳转到首页
  useEffect(() => {
    if (!authLoading && !isLoggedIn) {
      router.push('/');
    }
  }, [authLoading, isLoggedIn, router]);

  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [showKnowledge, setShowKnowledge] = useState(false);
  const [showTokenUsage, setShowTokenUsage] = useState(false);
  const [showProjectUpload, setShowProjectUpload] = useState(false);
  const [showFeedback, setShowFeedback] = useState(false);
  const [activeProject, setActiveProject] = useState<GodotProject | null>(null);
  const [modelProvider, setModelProvider] = useState<string | null>(null);
  const [activeConfig, setActiveConfig] = useState<any>(null);
  const [availableModels, setAvailableModels] = useState<any[]>([]);
  const [tokenUsage, setTokenUsage] = useState({ input_tokens: 0, output_tokens: 0, total_tokens: 0 });
  const [showInvite, setShowInvite] = useState(false);
  const [showGraph, setShowGraph] = useState(false);
  const [showNotifications, setShowNotifications] = useState(false);
  const [notificationCount, setNotificationCount] = useState(0);
  const [showMemberSuccess, setShowMemberSuccess] = useState(false);
  const [memberSuccessData, setMemberSuccessData] = useState<{ daysAdded?: number; endDate?: string }>({});
  const [showChangePassword, setShowChangePassword] = useState(false);
  const [showAvatarUpload, setShowAvatarUpload] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const streamControllerRef = useRef<AbortController | null>(null);

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    if (isLoggedIn) {
      loadConversations();
      loadModels();
    } else if (!authLoading) {
      setConversations([]);
      setActiveConversationId(null);
      setMessages([]);
    }
  }, [isLoggedIn, authLoading]);

  // 轮询未读通知数
  useEffect(() => {
    if (isLoggedIn) {
      const fetchCount = async () => {
        try {
          const count = await fetchUnreadCount();
          setNotificationCount(count);
        } catch {}
      };
      fetchCount();
      const interval = setInterval(fetchCount, 60000);
      return () => clearInterval(interval);
    }
  }, [isLoggedIn]);

  const loadModels = async () => {
    try {
      const models = await fetchModels();
      if (models && models.length > 0) {
        setAvailableModels(models);
        const savedModel = localStorage.getItem('selectedModel');
        let targetModel = null;
        if (savedModel) {
          try {
            const parsed = JSON.parse(savedModel);
            targetModel = models.find(m => m.provider === parsed.provider && m.model_name === parsed.model_name);
          } catch {
            localStorage.removeItem('selectedModel');
          }
        }
        if (!targetModel) {
          targetModel = models.find(m => m.is_active) || models[0];
        }
        setModelProvider(targetModel.provider);
        setActiveConfig({
          id: targetModel.id,
          provider: targetModel.provider,
          model_name: targetModel.model_name,
          api_base: targetModel.api_base,
          temperature: targetModel.temperature,
          max_tokens: targetModel.max_tokens,
        });
      }
    } catch (error) {
      console.error('加载模型列表失败:', error);
      const errorMsg = error instanceof Error ? error.message : '未知错误';
      console.warn(`加载模型列表失败：${errorMsg}`);
    }
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, scrollToBottom]);

  const loadConversations = async () => {
    try {
      const data = await fetchConversations();
      setConversations(data);
      if (data.length > 0 && !activeConversationId) {
        // 自动选第一个对话
        loadConversation(data[0].id);
      }
    } catch (error) {
      console.error('加载对话列表失败:', error);
      const errorMsg = error instanceof Error ? error.message : '未知错误';
      console.warn(`加载对话列表失败：${errorMsg}`);
    }
  };

  const loadConversation = async (id: string) => {
    try {
      setIsLoading(true);
      const data = await fetchConversation(id);
      setActiveConversationId(id);
      setMessages(
        data.messages.map((msg: any, index: number) => ({
          id: msg.id || `${id}-${index}`,
          role: msg.role as 'user' | 'assistant',
          content: msg.content,
          timestamp: msg.timestamp,
        }))
      );
    } catch (error) {
      console.error('加载对话失败:', error);
      const errorMsg = error instanceof Error ? error.message : '未知错误';
      console.warn(`加载对话失败：${errorMsg}`);
    } finally {
      setIsLoading(false);
    }
  };

  const handleNewConversation = () => {
    setActiveConversationId(null);
    setMessages([]);
  };

  const handleDeleteConversation = async (id: string) => {
    try {
      await deleteConversation(id);
      setConversations(conversations.filter(c => c.id !== id));
      if (activeConversationId === id) {
        handleNewConversation();
      }
    } catch (error) {
      console.error('删除对话失败:', error);
      const errorMsg = error instanceof Error ? error.message : '未知错误';
      console.warn(`删除对话失败：${errorMsg}`);
    }
  };

  const handleRenameConversation = async (id: string, newTitle: string) => {
    try {
      await renameConversation(id, newTitle);
      setConversations(prev =>
        prev.map(c => c.id === id ? { ...c, title: newTitle } : c)
      );
    } catch (error) {
      console.error('重命名失败:', error);
      const errorMsg = error instanceof Error ? error.message : '未知错误';
      console.warn(`重命名失败：${errorMsg}`);
    }
  };

  const estimateTokens = (text: string): number => {
    return Math.ceil(text.length / 4);
  };

  const updateTokenUsage = (inputText: string, outputText: string) => {
    setTokenUsage({
      input_tokens: estimateTokens(inputText),
      output_tokens: estimateTokens(outputText),
      total_tokens: estimateTokens(inputText) + estimateTokens(outputText),
    });
  };

  const handleSendMessage = async (content: string) => {
    if (!user?.is_member && user?.role !== 'admin') {
      setShowInvite(true);
      return;
    }
    const userMessage: Message = {
      id: `user-${Date.now()}`,
      role: 'user',
      content,
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setIsStreaming(true);

    const assistantMessage: Message = {
      id: `assistant-${Date.now()}`,
      role: 'assistant',
      content: '',
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, assistantMessage]);

    try {
      const stream = streamChat(
        content, 
        activeConversationId || undefined, 
        modelProvider || undefined,
        activeConfig?.model_name,
        activeConfig?.temperature,
        activeConfig?.max_tokens,
        activeConfig?.api_base,
        undefined,
        activeConfig?.id
      );
      let fullContent = '';

      for await (const chunk of stream) {
        fullContent += chunk;
        setMessages(prev => {
          const newMessages = [...prev];
          const lastMsg = newMessages[newMessages.length - 1];
          if (lastMsg.role === 'assistant') {
            lastMsg.content = fullContent;
          }
          return newMessages;
        });
      }

      updateTokenUsage(content, fullContent);
      await loadConversations();

      // 处理新会话：设置 activeConversationId
      let currentConvId = activeConversationId;
      if (!currentConvId) {
        const updatedConversations = await fetchConversations();
        if (updatedConversations.length > 0) {
          currentConvId = updatedConversations[0].id;
          setActiveConversationId(currentConvId);
        }
      }

      // 重新加载当前会话以获取真实 message ID（用于导出功能）
      if (currentConvId) {
        try {
          const updatedConv = await fetchConversation(currentConvId);
          setMessages(updatedConv.messages.map((msg: any) => ({
            id: msg.id,
            role: msg.role as 'user' | 'assistant',
            content: msg.content,
            timestamp: msg.timestamp,
          })));
        } catch {
          // 静默失败，导出功能将不可用但对话不受影响
        }
      }
    } catch (error) {
      console.error('发送消息失败:', error);
      const errorMsg = error instanceof Error ? error.message : '未知错误';
      setMessages(prev => {
        const newMessages = [...prev];
        const lastMsg = newMessages[newMessages.length - 1];
        if (lastMsg.role === 'assistant') {
          lastMsg.content = `抱歉，发生了错误：${errorMsg}。请检查网络连接和API配置后重试。`;
        }
        return newMessages;
      });
    } finally {
      setIsStreaming(false);
    }
  };

  const handleApplyInviteCode = async (code: string) => {
    const token = localStorage.getItem('auth_token');
    // 激活前检查用户是否已是会员
    const userBefore = JSON.parse(localStorage.getItem('auth_user') || '{}');
    const wasMember = userBefore.is_member === true;

    const response = await fetch('http://localhost:8000/api/invite/apply', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
      body: JSON.stringify({ invite_code: code }),
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || '邀请码无效');
    }
    const result = await response.json();

    // 如果之前不是会员，关闭邀请码弹窗并弹出恭喜弹窗
    if (!wasMember) {
      setShowInvite(false);
      setMemberSuccessData({
        daysAdded: result.membership_days_added,
        endDate: result.membership_end_date,
      });
      setShowMemberSuccess(true);
    }

    // 更新本地用户信息
    try {
      const meRes = await fetch('http://localhost:8000/api/auth/me', {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (meRes.ok) {
        const userData = await meRes.json();
        localStorage.setItem('auth_user', JSON.stringify(userData));
      }
    } catch {}

    return result;
  };

  const handleSettingsSave = async (config: any) => {
    try {
      const savedModel = await addModel({
        provider: config.provider,
        api_key: config.api_key,
        api_base: config.api_base,
        model_name: config.model_name,
        temperature: config.temperature,
        max_tokens: config.max_tokens,
      });
      
      const models = await fetchModels();
      setAvailableModels(models);
      
      setModelProvider(config.provider);
      setActiveConfig({
        ...savedModel,
        api_key: config.api_key,
      });
    } catch (error) {
      console.error('保存模型配置失败:', error);
      const errorMsg = error instanceof Error ? error.message : '未知错误';
      alert(`保存模型配置失败：${errorMsg}，请重试`);
    }
  };

  const handleDeleteModel = async (modelId: string) => {
    try {
      await deleteModelById(modelId);
      const models = await fetchModels();
      setAvailableModels(models);

      const isDeletedActive = activeConfig?.id && String(activeConfig.id) === modelId;
      if (isDeletedActive) {
        if (models.length > 0) {
          const fallback = models[0];
          setModelProvider(fallback.provider);
          setActiveConfig(fallback);
        } else {
          setModelProvider(null);
          setActiveConfig(null);
        }
      }
    } catch (error) {
      console.error('删除模型失败:', error);
      const errorMsg = error instanceof Error ? error.message : '未知错误';
      console.warn(`删除模型失败：${errorMsg}`);
    }
  };

  return (
    <div className="flex h-screen overflow-hidden">
      {authLoading ? (
        <div className="flex-1 flex items-center justify-center">
          <div className="w-8 h-8 border-2 border-godot-blue border-t-transparent rounded-full animate-spin" />
        </div>
      ) : (
        <>
      <Sidebar
        conversations={conversations}
        activeConversationId={activeConversationId}
        onSelectConversation={loadConversation}
        onNewConversation={handleNewConversation}
        onDeleteConversation={handleDeleteConversation}
        onOpenSettings={() => setShowSettings(true)}
        onOpenKnowledge={() => setShowKnowledge(true)}
        onOpenTokenUsage={() => setShowTokenUsage(true)}
        onOpenProjectUpload={user?.is_member || user?.role === 'admin' ? () => setShowProjectUpload(true) : () => setShowInvite(true)}
        onOpenFeedback={() => setShowFeedback(true)}
        onOpenNotifications={() => setShowNotifications(true)}
        notificationCount={notificationCount}
        onRenameConversation={handleRenameConversation}
        user={user}
        onLogout={logout}
        onChangePassword={() => setShowChangePassword(true)}
        onChangeAvatar={() => setShowAvatarUpload(true)}
      />

      <div className="flex-1 flex flex-col min-w-0">
        {activeProject ? (
          <ProjectQAChat
            project={activeProject}
            onBack={() => setActiveProject(null)}
            onOpenGraph={() => setShowGraph(true)}
            modelProvider={modelProvider || undefined}
            activeConfig={activeConfig}
            availableModels={availableModels}
            tokenUsage={tokenUsage}
            onModelChange={async (provider, modelName) => {
              setModelProvider(provider);
              localStorage.setItem('selectedModel', JSON.stringify({ provider, model_name: modelName }));
              const model = availableModels.find(m => m.provider === provider && m.model_name === modelName);
              if (model) {
                setActiveConfig(model);
              }
            }}
            onTokenUpdate={setTokenUsage}
          />
        ) : (
          <>
          <div className="flex-1 overflow-y-auto px-4">
          {messages.length === 0 ? (
            <WelcomeMessage />
          ) : (
            <div className="max-w-4xl mx-auto py-4">
              {messages.map((msg, index) => {
                if (isStreaming && msg.role === 'assistant' && msg.content === '') {
                  return null;
                }
                const isLastAssistantMessage = msg.role === 'assistant' && index === messages.length - 1;
                return (
                  <ChatMessage
                    key={msg.id}
                    role={msg.role}
                    content={msg.content}
                    timestamp={msg.timestamp}
                    isStreaming={isLastAssistantMessage ? isStreaming : undefined}
                    messageId={msg.id}
                  />
                );
              })}
              {isStreaming && messages[messages.length - 1]?.content === '' && (
                <TypingIndicator />
              )}
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        <MembershipGuard
          isMember={user?.is_member === true}
          userRole={user?.role}
          onUpgrade={() => setShowInvite(true)}
          mode="overlay"
          message="AI对话功能仅对会员用户开放"
        >
          <ChatInput
            onSend={handleSendMessage}
            isLoading={isStreaming}
            disabled={isLoading}
            modelProvider={modelProvider}
            activeConfig={activeConfig}
            availableModels={availableModels}
            tokenUsage={tokenUsage}
            onModelChange={async (provider, modelName) => {
              setModelProvider(provider);
              localStorage.setItem('selectedModel', JSON.stringify({ provider, model_name: modelName }));
              const model = availableModels.find(m => m.provider === provider && m.model_name === modelName);
              if (model) {
                setActiveConfig(model);
              }
            }}
            onAddModel={() => setShowSettings(true)}
            onDeleteModel={handleDeleteModel}
            onOpenInvite={() => setShowInvite(true)}
          />
        </MembershipGuard>
          </>
          )}
      </div>

      <SettingsModal
        isOpen={showSettings}
        onClose={() => setShowSettings(false)}
        onSave={handleSettingsSave}
        currentConfig={activeConfig}
      />

      <KnowledgePanel
        isOpen={showKnowledge}
        onClose={() => setShowKnowledge(false)}
        onInsertCode={(code) => {
          navigator.clipboard.writeText(code);
          setShowKnowledge(false);
        }}
      />

      <TokenUsagePanel
        isOpen={showTokenUsage}
        onClose={() => setShowTokenUsage(false)}
      />

      <ProjectUploadModal
        isOpen={showProjectUpload}
        onClose={() => setShowProjectUpload(false)}
        onSelectProject={(project) => {
          setActiveProject(project);
          setShowProjectUpload(false);
        }}
      />

      <InviteCodeModal
        isOpen={showInvite}
        onClose={() => setShowInvite(false)}
        onApply={handleApplyInviteCode}
      />

      <FeedbackModal isOpen={showFeedback} onClose={() => setShowFeedback(false)} />

      <NotificationPanel
        isOpen={showNotifications}
        onClose={() => setShowNotifications(false)}
        onRefreshUnread={async () => {
          try {
            const count = await fetchUnreadCount();
            setNotificationCount(count);
          } catch {}
        }}
      />

      <MembershipSuccessModal
        isOpen={showMemberSuccess}
        onClose={() => setShowMemberSuccess(false)}
        daysAdded={memberSuccessData.daysAdded}
        endDate={memberSuccessData.endDate}
      />

      {activeProject && (
        <ProjectGraph
          isOpen={showGraph}
          onClose={() => setShowGraph(false)}
          projectId={activeProject.project_id}
          projectName={activeProject.name}
        />
      )}

      <ChangePasswordModal
        isOpen={showChangePassword}
        onClose={() => setShowChangePassword(false)}
        onSuccess={() => {}}
      />

      <AvatarUploadModal
        isOpen={showAvatarUpload}
        onClose={() => setShowAvatarUpload(false)}
        onSuccess={(avatarUrl) => {
          // Update user info in localStorage
          if (user) {
            const updatedUser = { ...user, avatar_url: avatarUrl };
            localStorage.setItem('auth_user', JSON.stringify(updatedUser));
            // Force page refresh to update sidebar
            window.location.reload();
          }
        }}
        currentAvatarUrl={user?.avatar_url}
        username={user?.username}
      />
        </>
      )}
    </div>
  );
}
