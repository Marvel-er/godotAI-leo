import { API_BASE } from './api';

function getAuthHeaders(): Record<string, string> {
  const token = localStorage.getItem('auth_token');
  const headers: Record<string, string> = {};
  if (token) headers['Authorization'] = `Bearer ${token}`;
  return headers;
}

export interface GodotProject {
  project_id: string;
  name: string;
  description: string;
  engine_version: string;
  file_count: number;
  scene_count: number;
  script_count: number;
  resource_count: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectScene {
  id: string;
  file_path: string;
  scene_name: string;
  root_node_type: string;
  node_count: number;
}

export interface ProjectScript {
  id: string;
  file_path: string;
  script_name: string;
  class_name: string;
  extends: string;
  function_count: number;
  variable_count: number;
  signal_count: number;
}

export async function uploadProject(file: File, project_name?: string, description?: string): Promise<any> {
  const formData = new FormData();
  formData.append('file', file);
  if (project_name) formData.append('project_name', project_name);
  if (description) formData.append('description', description);

  const token = localStorage.getItem('auth_token');
  const headers: Record<string, string> = {};
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const response = await fetch(`${API_BASE}/projects/upload`, {
    method: 'POST',
    headers,
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || '项目上传失败');
  }

  return response.json();
}

export async function listProjects(): Promise<GodotProject[]> {
  const response = await fetch(`${API_BASE}/projects`, {
    headers: getAuthHeaders(),
  });
  if (!response.ok) throw new Error('获取项目列表失败');
  const data = await response.json();
  return data.projects;
}

export async function getProject(projectId: string): Promise<GodotProject> {
  const response = await fetch(`${API_BASE}/projects/${projectId}`, {
    headers: getAuthHeaders(),
  });
  if (!response.ok) throw new Error('获取项目详情失败');
  return response.json();
}

export async function deleteProject(projectId: string): Promise<void> {
  const response = await fetch(`${API_BASE}/projects/${projectId}`, {
    method: 'DELETE',
    headers: getAuthHeaders(),
  });
  if (!response.ok) throw new Error('删除项目失败');
}

export async function getProjectScenes(projectId: string): Promise<ProjectScene[]> {
  const response = await fetch(`${API_BASE}/projects/${projectId}/scenes`, {
    headers: getAuthHeaders(),
  });
  if (!response.ok) throw new Error('获取场景列表失败');
  const data = await response.json();
  return data.scenes;
}

export async function getProjectScripts(projectId: string): Promise<ProjectScript[]> {
  const response = await fetch(`${API_BASE}/projects/${projectId}/scripts`, {
    headers: getAuthHeaders(),
  });
  if (!response.ok) throw new Error('获取脚本列表失败');
  const data = await response.json();
  return data.scripts;
}

export interface ProjectChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp?: string;
}

export async function getProjectContext(projectId: string, question: string): Promise<string> {
  const token = localStorage.getItem('auth_token');
  const headers: Record<string, string> = {};
  if (token) headers['Authorization'] = `Bearer ${token}`;
  
  const response = await fetch(`${API_BASE}/projects/${projectId}/context?question=${encodeURIComponent(question)}`, {
    headers
  });
  if (!response.ok) throw new Error('获取项目上下文失败');
  const data = await response.json();
  return data.context;
}

export interface ProjectChatResult {
  content: string;
  truncated: boolean;
}

export async function* streamProjectChat(
  projectId: string,
  message: string,
  history?: Array<{ role: 'user' | 'assistant'; content: string }>,
  modelProvider?: string,
  modelName?: string,
  temperature?: number,
  maxTokens?: number,
  apiBase?: string,
  modelId?: string
): AsyncGenerator<{ content?: string; done?: boolean; truncated?: boolean; error?: string }> {
  const token = localStorage.getItem('auth_token');
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  };
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 300000); // 5分钟超时

  try {
    const response = await fetch(`${API_BASE}/projects/${projectId}/chat`, {
      method: 'POST',
      headers,
      body: JSON.stringify({
        message,
        history: history || [],
        model_provider: modelProvider,
        model_name: modelName,
        model_id: modelId,
        temperature,
        max_tokens: maxTokens,
        api_base: apiBase
      }),
      signal: controller.signal
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: '请求失败' }));
      throw new Error(error.detail || '项目问答失败');
    }

    const reader = response.body?.getReader();
    if (!reader) throw new Error('无法读取响应流');

    const decoder = new TextDecoder();
    let buffer = '';
    let receivedDone = false;

    while (true) {
      const { done, value } = await reader.read();

      if (value) {
        buffer += decoder.decode(value, { stream: true });
      }

      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6));
            if (data.error) {
              yield { error: data.error };
              return;
            }
            if (data.content) {
              yield { content: data.content };
            }
            if (data.done) {
              receivedDone = true;
              yield { done: true, truncated: data.truncated || false };
              return;
            }
          } catch (e) {
            if (e instanceof SyntaxError) continue;
            throw e;
          }
        }
      }

      if (done) {
        // 流结束但未收到 done 事件 - 可能是连接中断
        // 处理缓冲区中剩余的内容
        if (buffer.startsWith('data: ')) {
          try {
            const data = JSON.parse(buffer.slice(6));
            if (data.content) yield { content: data.content };
            if (data.done) {
              yield { done: true, truncated: data.truncated || false };
              return;
            }
          } catch (e) {
            // 忽略解析错误
          }
        }
        if (!receivedDone) {
          // 连接意外中断
          yield { done: true, truncated: true };
        }
        return;
      }
    }
  } catch (e) {
    if (e instanceof Error && e.name === 'AbortError') {
      throw new Error('请求超时（5分钟），请尝试缩短问题或减少对话历史');
    }
    throw e;
  } finally {
    clearTimeout(timeoutId);
  }
}

// ==================== 项目问答历史记录 API ====================

export interface ProjectChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  model_name?: string;
  created_at?: string;
}

export interface ProjectChatHistoryResponse {
  total: number;
  offset: number;
  limit: number;
  messages: ProjectChatMessage[];
}

export async function fetchProjectChatHistory(
  projectId: string,
  limit = 100,
  offset = 0,
  search?: string
): Promise<ProjectChatHistoryResponse> {
  const params = new URLSearchParams({ limit: String(limit), offset: String(offset) });
  if (search) params.set('search', search);

  const response = await fetch(`${API_BASE}/projects/${projectId}/chat/history?${params}`, {
    headers: getAuthHeaders(),
  });
  if (!response.ok) throw new Error('获取历史记录失败');
  return response.json();
}

export async function clearProjectChatHistory(projectId: string): Promise<{ deleted: number }> {
  const response = await fetch(`${API_BASE}/projects/${projectId}/chat/history`, {
    method: 'DELETE',
    headers: getAuthHeaders(),
  });
  if (!response.ok) throw new Error('清空历史记录失败');
  return response.json();
}

// 项目图谱
export interface GraphNode {
  data: {
    id: string;
    label: string;
    nodeType: string;
    icon?: string;
    [key: string]: any;
  };
}

export interface GraphEdge {
  data: {
    id: string;
    source: string;
    target: string;
    edgeType: string;
    [key: string]: any;
  };
}

export interface ProjectSummary {
  fileTypes: { scenes: number; scripts: number; resources: number };
  avgComplexity: number;
  totalNodes: number;
  totalFunctions: number;
  totalVariables: number;
  totalSignals: number;
  topScripts: { name: string; complexity: number; functions: number }[];
  engineVersion: string;
}

export interface SceneTreeNode {
  id: string;
  name: string;
  type: string;
  hasScript: boolean;
  children: SceneTreeNode[];
  childCount: number;
}

export interface SceneTreeItem {
  sceneId: string;
  sceneName: string;
  filePath: string;
  rootType: string;
  nodeCount: number;
  children: SceneTreeNode[];
}

export interface ProjectGraphData {
  project_id: string;
  project_name: string;
  graph_type: string;
  stats: {
    scenes: number;
    scripts: number;
    nodes: number;
    edges: number;
  };
  elements: {
    nodes: GraphNode[];
    edges: GraphEdge[];
  };
  summary?: ProjectSummary;
  tree?: SceneTreeItem[];
}

export async function fetchProjectGraph(projectId: string, graphType: string = 'overview'): Promise<ProjectGraphData> {
  const res = await fetch(`${API_BASE}/projects/${projectId}/graph?graph_type=${graphType}`, {
    headers: getAuthHeaders(),
  });
  if (!res.ok) throw new Error('获取项目图谱失败');
  return res.json();
}
