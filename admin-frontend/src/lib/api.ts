export const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

export interface AdminUser {
  id: string;
  username: string;
  email?: string;
  role: string;
  is_active: boolean;
  is_verified: boolean;
  last_login?: string;
  created_at: string;
  avatar_url?: string | null;
  conversation_count?: number;
  message_count?: number;
  request_count?: number;
}

export interface RecentUser {
  id: string;
  username: string;
  email?: string;
  role: string;
  is_active: boolean;
  created_at: string;
}

export interface DashboardStats {
  user_count: number;
  active_user_count: number;
  online_user_count: number;
  new_user_today: number;
  conversation_count: number;
  message_count: number;
  model_count: number;
}

export interface DashboardData {
  stats: DashboardStats;
  recent_users: RecentUser[];
}

function getToken(): string | null {
  if (typeof window === 'undefined') return null;
  return localStorage.getItem('admin_token');
}

export async function adminLogin(username: string, password: string): Promise<void> {
  const response = await fetch(`${API_BASE}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || '登录失败');
  }

  const data = await response.json();
  if (data.user.role !== 'admin') {
    throw new Error('需要管理员权限');
  }

  localStorage.setItem('admin_token', data.access_token);
  localStorage.setItem('admin_user', JSON.stringify(data.user));
}

export function adminLogout(): void {
  localStorage.removeItem('admin_token');
  localStorage.removeItem('admin_user');
  if (typeof window !== 'undefined') {
    window.location.href = '/login';
  }
}

export function getAdminUser() {
  if (typeof window === 'undefined') return null;
  try {
    const user = localStorage.getItem('admin_user');
    return user ? JSON.parse(user) : null;
  } catch {
    localStorage.removeItem('admin_user');
    return null;
  }
}

export function isAdminAuthenticated(): boolean {
  return !!getToken();
}

async function authFetch(url: string, options: RequestInit = {}): Promise<Response> {
  const token = getToken();
  const isFormData = options.body instanceof FormData;
  const headers: Record<string, string> = {
    ...(!isFormData ? { 'Content-Type': 'application/json' } : {}),
    ...(options.headers as Record<string, string> || {}),
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const response = await fetch(url, { ...options, headers });

  if (response.status === 401) {
    adminLogout();
    throw new Error('认证已过期，请重新登录');
  }

  return response;
}

export async function fetchDashboard(): Promise<DashboardData> {
  const response = await authFetch(`${API_BASE}/admin/dashboard`);
  if (!response.ok) throw new Error('获取仪表盘数据失败');
  return await response.json();
}

// ============ 公告管理 ============

export interface AnnouncementItem {
  id: string;
  title: string;
  content: string;
  is_active: boolean;
  priority: string;
  created_by?: string;
  author_name?: string;
  created_at: string;
  updated_at: string;
}

export async function fetchAnnouncements(
  page: number = 1,
  pageSize: number = 20,
  isActive?: boolean,
  priority?: string,
  search?: string
): Promise<{ items: AnnouncementItem[]; total: number }> {
  const params = new URLSearchParams();
  params.set('page', String(page));
  params.set('page_size', String(pageSize));
  if (isActive !== undefined) params.set('is_active', String(isActive));
  if (priority) params.set('priority', priority);
  if (search) params.set('search', search);

  const response = await authFetch(`${API_BASE}/announcements?${params}`);
  if (!response.ok) throw new Error('获取公告列表失败');
  return await response.json();
}

export async function createAnnouncement(data: {
  title: string;
  content: string;
  is_active: boolean;
  priority: string;
}): Promise<AnnouncementItem> {
  const response = await authFetch(`${API_BASE}/announcements`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.detail || '创建公告失败');
  }
  return await response.json();
}

export async function updateAnnouncement(id: string, data: {
  title?: string;
  content?: string;
  is_active?: boolean;
  priority?: string;
}): Promise<AnnouncementItem> {
  const response = await authFetch(`${API_BASE}/announcements/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.detail || '更新公告失败');
  }
  return await response.json();
}

export async function deleteAnnouncement(id: string): Promise<void> {
  const response = await authFetch(`${API_BASE}/announcements/${id}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.detail || '删除公告失败');
  }
}

export async function fetchUsers(
  page: number = 1,
  pageSize: number = 20,
  search?: string,
  role?: string,
  sortBy?: string,
  sortOrder?: string
): Promise<{ users: AdminUser[]; total: number }> {
  const params = new URLSearchParams();
  params.set('page', String(page));
  params.set('page_size', String(pageSize));
  if (search) params.set('search', search);
  if (role) params.set('role', role);
  if (sortBy) params.set('sort_by', sortBy);
  if (sortOrder) params.set('sort_order', sortOrder);

  const response = await authFetch(`${API_BASE}/admin/users?${params}`);
  if (!response.ok) throw new Error('获取用户列表失败');
  return await response.json();
}

export async function getUserDetail(userId: string): Promise<AdminUser & { conversation_count: number; message_count: number; model_count: number; request_count: number }> {
  const response = await authFetch(`${API_BASE}/admin/users/${userId}`);
  if (!response.ok) throw new Error('获取用户详情失败');
  return await response.json();
}

export async function updateUser(userId: string, data: Record<string, unknown>): Promise<void> {
  const response = await authFetch(`${API_BASE}/admin/users/${userId}`, {
    method: 'PUT',
    body: JSON.stringify(data),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || '更新失败');
  }
}

export async function deleteUser(userId: string): Promise<void> {
  const response = await authFetch(`${API_BASE}/admin/users/${userId}`, {
    method: 'DELETE',
  });
  if (!response.ok) throw new Error('删除失败');
}

// ====== 邀请码管理 ======

export interface InviteCode {
  id: string;
  code: string;
  membership_days: number;
  max_uses: number;
  used_count: number;
  is_active: boolean;
  created_by?: string;
  created_at?: string;
}

export async function fetchInviteCodes(
  page: number = 1,
  pageSize: number = 20,
  isActive?: boolean
): Promise<{ invite_codes: InviteCode[]; total: number }> {
  const params = new URLSearchParams();
  params.set('page', String(page));
  params.set('page_size', String(pageSize));
  if (isActive !== undefined) params.set('is_active', String(isActive));

  const response = await authFetch(`${API_BASE}/invite/admin/list?${params}`);
  if (!response.ok) throw new Error('获取邀请码列表失败');
  return await response.json();
}

export async function createInviteCode(data: {
  code?: string;
  membership_days: number;
  max_uses: number;
}): Promise<InviteCode> {
  const response = await authFetch(`${API_BASE}/invite/admin/generate`, {
    method: 'POST',
    body: JSON.stringify(data),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || '创建失败');
  }
  return await response.json();
}

export async function batchCreateInviteCodes(
  count: number,
  membershipDays: number,
  maxUses: number
): Promise<{ message: string; codes: { code: string; membership_days: number }[] }> {
  const response = await authFetch(
    `${API_BASE}/invite/admin/batch-generate?count=${count}&membership_days=${membershipDays}&max_uses=${maxUses}`,
    { method: 'POST' }
  );
  if (!response.ok) throw new Error('批量创建失败');
  return await response.json();
}

export async function toggleInviteCode(inviteId: string): Promise<{ id: string; code: string; is_active: boolean }> {
  const response = await authFetch(`${API_BASE}/invite/admin/${inviteId}/toggle`, { method: 'PUT' });
  if (!response.ok) throw new Error('切换状态失败');
  return await response.json();
}

export async function deleteInviteCode(inviteId: string): Promise<void> {
  const response = await authFetch(`${API_BASE}/invite/admin/${inviteId}`, { method: 'DELETE' });
  if (!response.ok) throw new Error('删除失败');
}

// ====== 会员记录管理 ======

export interface MembershipRecord {
  id: string;
  user_id: string;
  username: string;
  invite_code_str: string;
  start_date?: string;
  end_date?: string;
  is_active: boolean;
  created_at?: string;
  days_remaining?: number;
  avatar_url?: string | null;
}

export async function fetchMemberships(
  page: number = 1,
  pageSize: number = 20,
  isActive?: boolean,
  search?: string
): Promise<{ memberships: MembershipRecord[]; total: number }> {
  const params = new URLSearchParams();
  params.set('page', String(page));
  params.set('page_size', String(pageSize));
  if (isActive !== undefined) params.set('is_active', String(isActive));
  if (search) params.set('search', search);

  const response = await authFetch(`${API_BASE}/invite/admin/memberships?${params}`);
  if (!response.ok) throw new Error('获取会员记录失败');
  return await response.json();
}

export async function deleteMembership(membershipId: string): Promise<void> {
  const response = await authFetch(`${API_BASE}/invite/admin/memberships/${membershipId}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.detail || '删除会员记录失败');
  }
}

// ====== 账户管理 ======

export async function changePassword(currentPassword: string, newPassword: string): Promise<void> {
  const response = await authFetch(`${API_BASE}/auth/password`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ current_password: currentPassword, new_password: newPassword }),
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    const msg = Array.isArray(err.detail) ? err.detail.map((d: any) => d.msg || d).join(', ') : (err.detail || '密码修改失败');
    throw new Error(msg);
  }
}

export async function uploadAvatar(file: File): Promise<string> {
  const formData = new FormData();
  formData.append('file', file);
  const response = await authFetch(`${API_BASE}/auth/avatar`, {
    method: 'POST',
    body: formData,
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    const msg = Array.isArray(err.detail) ? err.detail.map((d: any) => d.msg || d).join(', ') : (err.detail || '头像上传失败');
    throw new Error(msg);
  }
  const data = await response.json();
  return data.avatar_url;
}

// ====== 用户模型配置 ======

export interface UserModelConfig {
  username: string;
  models: { model_name: string; provider: string; is_active: boolean }[];
}

export async function fetchUserModels(): Promise<{ user_models: UserModelConfig[] }> {
  const response = await authFetch(`${API_BASE}/admin/user-models`);
  if (!response.ok) throw new Error('获取用户模型配置失败');
  return await response.json();
}

// ============ 问题反馈管理 ============

export interface FeedbackItem {
  id: string;
  user_id: string;
  username?: string;
  feedback_type: string;
  content: string;
  status: string;
  admin_reply?: string;
  replied_by?: string;
  replied_by_name?: string;
  replied_at?: string;
  created_at: string;
  updated_at?: string;
}

export interface FeedbackListData {
  items: FeedbackItem[];
  total: number;
  page: number;
  page_size: number;
}

export async function fetchFeedbacks(
  page: number = 1,
  pageSize: number = 20,
  statusFilter?: string,
  typeFilter?: string,
): Promise<FeedbackListData> {
  const params = new URLSearchParams();
  params.set('page', String(page));
  params.set('page_size', String(pageSize));
  if (statusFilter) params.set('status', statusFilter);
  if (typeFilter) params.set('type', typeFilter);

  const response = await authFetch(`${API_BASE}/admin/feedbacks?${params}`);
  if (!response.ok) throw new Error('获取反馈列表失败');
  return await response.json();
}

export async function fetchFeedbackDetail(id: string): Promise<FeedbackItem> {
  const response = await authFetch(`${API_BASE}/admin/feedbacks/${id}`);
  if (!response.ok) throw new Error('获取反馈详情失败');
  return await response.json();
}

export async function deleteFeedback(id: string): Promise<void> {
  const response = await authFetch(`${API_BASE}/admin/feedbacks/${id}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || '删除失败');
  }
}

export async function replyFeedback(id: string, reply: string): Promise<FeedbackItem> {
  const response = await authFetch(`${API_BASE}/admin/feedbacks/${id}/reply`, {
    method: 'POST',
    body: JSON.stringify({ reply }),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || '回复失败');
  }
  return await response.json();
}
