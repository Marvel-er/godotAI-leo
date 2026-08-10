import { refreshAuth, clearAuth } from './auth';

export const API_BASE = '/api/proxy';

function getAuthHeaders(): Record<string, string> {
  if (typeof window === 'undefined') return {};
  const token = localStorage.getItem('auth_token');
  if (token) {
    return { Authorization: `Bearer ${token}` };
  }
  return {};
}

let isRefreshing = false;
let refreshSubscribers: Array<() => void> = [];

function subscribeTokenRefresh(cb: () => void) {
  refreshSubscribers.push(cb);
}

function onTokenRefreshed() {
  refreshSubscribers.forEach(cb => cb());
  refreshSubscribers = [];
}

async function fetchWithRetry(url: string, options: RequestInit): Promise<Response> {
  let response = await fetch(url, options);

  if (response.status === 401) {
    if (!isRefreshing) {
      isRefreshing = true;
      try {
        await refreshAuth();
        onTokenRefreshed();
      } catch {
        clearAuth();
        if (typeof window !== 'undefined') {
          window.location.href = '/login';
        }
        throw new Error('登录已过期，请重新登录');
      } finally {
        isRefreshing = false;
      }
    } else {
      await new Promise<void>(resolve => subscribeTokenRefresh(resolve));
    }

    const newHeaders = { ...(options.headers as Record<string, string>) };
    const newToken = localStorage.getItem('auth_token');
    if (newToken) {
      newHeaders['Authorization'] = `Bearer ${newToken}`;
    }
    response = await fetch(url, { ...options, headers: newHeaders });
  }

  return response;
}

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp?: string;
}

export interface Conversation {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
  has_summary?: boolean;
  model_provider?: string;
  model_name?: string;
}

export interface ConversationDetail extends Conversation {
  messages: ChatMessage[];
}

export interface KnowledgeSearchResult {
  content: string;
  metadata: {
    id?: string;
    category?: string;
    title?: string;
    keywords?: string;
  };
  score: number;
}

export interface ModelConfig {
  id?: string;
  provider: string;
  model_name: string;
  api_base?: string;
  is_active: boolean;
  temperature: number;
  max_tokens: number;
}

export interface SkillItem {
  id: string;
  name: string;
  description: string;
  instructions?: string;
  icon: string;
  category: string;
  is_godot: boolean;
  is_system: boolean;
  owner_id?: string;
  created_at: string;
  updated_at: string;
}

export interface SkillCreateData {
  name: string;
  description: string;
  instructions?: string;
  icon?: string;
  category?: string;
  is_godot?: boolean;
}

export interface SkillUpdateData {
  name?: string;
  description?: string;
  instructions?: string;
  icon?: string;
  category?: string;
  is_godot?: boolean;
}

export async function fetchConversations(): Promise<Conversation[]> {
  const response = await fetchWithRetry(`${API_BASE}/chat/conversations`, {
    headers: { ...getAuthHeaders() },
  });
  if (!response.ok) throw new Error(`获取对话列表失败 (${response.status})`);
  return response.json();
}

export async function fetchConversation(id: string): Promise<ConversationDetail> {
  const response = await fetchWithRetry(`${API_BASE}/chat/conversations/${id}`, {
    headers: { ...getAuthHeaders() },
  });
  if (!response.ok) throw new Error(`获取对话详情失败 (${response.status})`);
  return response.json();
}

export async function deleteConversation(id: string): Promise<void> {
  const response = await fetchWithRetry(`${API_BASE}/chat/conversations/${id}`, {
    method: 'DELETE',
    headers: { ...getAuthHeaders() },
  });
  if (!response.ok) throw new Error(`删除对话失败 (${response.status})`);
}

export async function renameConversation(id: string, title: string): Promise<Conversation> {
  const response = await fetchWithRetry(`${API_BASE}/chat/conversations/${id}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
    body: JSON.stringify({ title }),
  });
  if (!response.ok) throw new Error(`重命名对话失败 (${response.status})`);
  return response.json();
}

export interface ExportResult {
  blob: Blob;
  filename: string;
}

function decodeFilename(disposition: string | null): string | null {
  if (!disposition) return null;
  const utf8Match = disposition.match(/filename\*=UTF-8''([^;]+)/i);
  if (utf8Match) {
    try { return decodeURIComponent(utf8Match[1]); } catch {}
  }
  const simpleMatch = disposition.match(/filename="?([^";]+)"?/i);
  if (simpleMatch) return simpleMatch[1];
  return null;
}

export async function exportMessage(messageId: string, format: 'pdf' | 'md'): Promise<ExportResult> {
  const response = await fetchWithRetry(`${API_BASE}/export/message`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
    body: JSON.stringify({ message_id: messageId, format }),
  });
  if (!response.ok) {
    const err = await response.text();
    throw new Error(`导出失败: ${err}`);
  }
  const blob = await response.blob();
  const filename = decodeFilename(response.headers.get('Content-Disposition'))
    || `GodotAI_${new Date().toISOString().slice(0, 10)}.${format}`;
  return { blob, filename };
}

export async function* streamChat(
  message: string,
  conversationId?: string,
  modelProvider?: string,
  modelName?: string,
  temperature?: number,
  maxTokens?: number,
  apiBase?: string,
  signal?: AbortSignal,
  modelId?: string
): AsyncGenerator<string> {
  const buildBody = () => JSON.stringify({
    message,
    conversation_id: conversationId,
    model_provider: modelProvider,
    model_name: modelName,
    model_id: modelId,
    temperature,
    max_tokens: maxTokens,
    api_base: apiBase,
    stream: true,
  });

  let response: Response;
  try {
    response = await fetchWithRetry(`${API_BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
      body: buildBody(),
      signal,
    });
  } catch (fetchErr) {
    if (fetchErr instanceof Error && fetchErr.message.includes('登录已过期')) {
      throw fetchErr;
    }
    try {
      response = await fetchWithRetry(`${API_BASE}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
        body: buildBody(),
        signal,
      });
    } catch (retryErr) {
      throw new Error(`无法连接到服务器，请检查网络后重试: ${retryErr instanceof Error ? retryErr.message : String(retryErr)}`);
    }
  }

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`聊天请求失败 (${response.status}): ${errorText}`);
  }

  const reader = response.body?.getReader();
  if (!reader) throw new Error('无法获取响应流读取器');

  const decoder = new TextDecoder();
  let buffer = '';

  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        const trimmed = line.trim();
        if (!trimmed) continue;
        if (trimmed.startsWith('data: ')) {
          const data = trimmed.slice(6).trim();
          if (data === '[DONE]') return;
          if (data) yield data;
        } else if (trimmed.startsWith(':')) {
          continue;
        }
      }
    }

    if (buffer.trim()) {
      const trimmed = buffer.trim();
      if (trimmed.startsWith('data: ')) {
        const data = trimmed.slice(6).trim();
        if (data === '[DONE]') return;
        if (data) yield data;
      }
    }
  } catch (streamErr) {
    if (streamErr instanceof DOMException && streamErr.name === 'AbortError') {
      return;
    }
    throw new Error(`流式响应中断: ${streamErr instanceof Error ? streamErr.message : String(streamErr)}`);
  }
}

export async function searchKnowledge(query: string, topK: number = 5): Promise<KnowledgeSearchResult[]> {
  const response = await fetch(`${API_BASE}/knowledge/search`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, top_k: topK }),
  });
  if (!response.ok) throw new Error(`搜索知识库失败 (${response.status})`);
  return response.json();
}

export async function getKnowledgeCategories(): Promise<string[]> {
  const response = await fetch(`${API_BASE}/knowledge/categories`);
  if (!response.ok) throw new Error(`获取知识分类失败 (${response.status})`);
  return response.json();
}

export async function getCodePatterns(): Promise<string[]> {
  const response = await fetch(`${API_BASE}/knowledge/code-patterns`);
  if (!response.ok) throw new Error(`获取代码模式列表失败 (${response.status})`);
  return response.json();
}

export async function getCodePattern(name: string): Promise<{ name: string; code: string }> {
  const response = await fetch(`${API_BASE}/knowledge/code-pattern/${name}`);
  if (!response.ok) throw new Error(`获取代码模式失败 (${response.status})`);
  return response.json();
}

export async function fetchModels(): Promise<ModelConfig[]> {
  const response = await fetchWithRetry(`${API_BASE}/models`, {
    headers: { ...getAuthHeaders() },
  });
  if (!response.ok) throw new Error(`获取模型列表失败 (${response.status})`);
  return response.json();
}

export async function addModel(config: {
  provider: string;
  api_key: string;
  api_base?: string;
  model_name: string;
  temperature?: number;
  max_tokens?: number;
}): Promise<ModelConfig> {
  const response = await fetchWithRetry(`${API_BASE}/models`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
    body: JSON.stringify(config),
  });
  if (!response.ok) throw new Error(`添加模型失败 (${response.status})`);
  return response.json();
}

export async function deleteModelById(modelId: string): Promise<void> {
  const response = await fetchWithRetry(`${API_BASE}/models/by-id/${modelId}`, {
    method: 'DELETE',
    headers: { ...getAuthHeaders() },
  });
  if (!response.ok) throw new Error(`删除模型失败 (${response.status})`);
}

export async function testModelConnection(config: {
  provider: string;
  api_key: string;
  api_base?: string;
  model_name: string;
  temperature?: number;
  max_tokens?: number;
}): Promise<{ success: boolean; message: string; model?: string }> {
  const response = await fetch(`${API_BASE}/models/test`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(config),
  });
  if (!response.ok) throw new Error(`测试模型连接失败 (${response.status})`);
  return response.json();
}

export async function fetchSkills(): Promise<SkillItem[]> {
  const response = await fetch(`${API_BASE}/skills`);
  if (!response.ok) throw new Error(`获取技能列表失败 (${response.status})`);
  return response.json();
}

export async function createSkill(data: SkillCreateData): Promise<SkillItem> {
  const response = await fetch(`${API_BASE}/skills`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || `创建技能失败 (${response.status})`);
  }
  return response.json();
}

export async function updateSkill(id: string, data: SkillUpdateData): Promise<SkillItem> {
  const response = await fetch(`${API_BASE}/skills/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || `更新技能失败 (${response.status})`);
  }
  return response.json();
}

export async function deleteSkill(id: string): Promise<void> {
  const response = await fetch(`${API_BASE}/skills/${id}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || `删除技能失败 (${response.status})`);
  }
}

// ============ 通知系统 ============

export interface NotificationItem {
  id: string;
  title: string;
  content: string;
  type: string;
  reference_id?: string;
  is_read: boolean;
  created_at: string;
}

export async function fetchNotifications(page: number = 1, pageSize: number = 20): Promise<{
  items: NotificationItem[];
  total: number;
  unread_count: number;
}> {
  const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) });
  const res = await fetchWithRetry(`${API_BASE}/notifications?${params}`, {
    headers: { ...getAuthHeaders() },
  });
  if (!res.ok) throw new Error('获取通知失败');
  return res.json();
}

export async function fetchUnreadCount(): Promise<number> {
  const res = await fetchWithRetry(`${API_BASE}/notifications/unread-count`, {
    headers: { ...getAuthHeaders() },
  });
  if (!res.ok) return 0;
  const data = await res.json();
  return data.unread_count || 0;
}

export async function markNotificationRead(id: string): Promise<void> {
  await fetchWithRetry(`${API_BASE}/notifications/${id}/read`, {
    method: 'POST',
    headers: { ...getAuthHeaders() },
  });
}

export async function markAllNotificationsRead(): Promise<void> {
  await fetchWithRetry(`${API_BASE}/notifications/read-all`, {
    method: 'POST',
    headers: { ...getAuthHeaders() },
  });
}
