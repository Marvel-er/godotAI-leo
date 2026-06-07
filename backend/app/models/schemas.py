from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# ============ 认证相关 Schema ============

class UserRegisterRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=50, description="用户名")
    password: str = Field(..., min_length=6, max_length=128, description="密码")
    email: str = Field(..., min_length=5, max_length=100, description="邮箱（必填）")
    invite_code: str = Field(..., min_length=1, max_length=50, description="邀请码（必填）")


class UserLoginRequest(BaseModel):
    username: str = Field(..., min_length=1, description="用户名")
    password: str = Field(..., min_length=1, description="密码")


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(..., description="刷新Token")


class UserResponse(BaseModel):
    id: str
    username: str
    email: Optional[str] = None
    role: str
    is_active: bool
    is_verified: bool
    is_member: bool = False
    membership_days_left: Optional[int] = None
    membership_end_date: Optional[str] = None
    avatar_url: Optional[str] = None
    last_login: Optional[datetime] = None
    created_at: Optional[datetime] = None

    class Config:
        protected_namespaces = ()


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, description="当前密码")
    new_password: str = Field(..., min_length=8, max_length=128, description="新密码")


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    user: UserResponse


class UserUpdateRequest(BaseModel):
    email: Optional[str] = Field(None, max_length=100)
    password: Optional[str] = Field(None, min_length=6, max_length=128)


class UserAdminUpdateRequest(BaseModel):
    email: Optional[str] = Field(None, max_length=100)
    role: Optional[str] = Field(None, description="用户角色: user, admin")
    is_active: Optional[bool] = None
    is_verified: Optional[bool] = None
    password: Optional[str] = Field(None, min_length=6, max_length=128)


# ============ 聊天相关 Schema ============


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChatMessage(BaseModel):
    id: Optional[str] = None
    role: MessageRole
    content: str
    timestamp: Optional[datetime] = None


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=10000, description="用户消息")
    conversation_id: Optional[str] = Field(None, description="对话ID，为空则创建新对话")
    model_provider: Optional[str] = Field(None, description="模型提供商")
    model_name: Optional[str] = Field(None, description="模型名称")
    model_id: Optional[str] = Field(None, description="模型配置ID（精确指定使用哪个模型配置）")
    temperature: Optional[float] = Field(None, ge=0, le=2, description="温度参数")
    max_tokens: Optional[int] = Field(None, ge=1, description="最大token数")
    api_base: Optional[str] = Field(None, description="API基础URL")
    stream: bool = Field(True, description="是否流式返回")


class ChatResponse(BaseModel):
    message: str
    conversation_id: str
    sources: Optional[List[Dict[str, Any]]] = None


class ConversationCreate(BaseModel):
    title: Optional[str] = None
    model_provider: Optional[str] = None
    model_name: Optional[str] = None


class ConversationResponse(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int
    has_summary: bool = False
    model_provider: Optional[str] = None
    model_name: Optional[str] = None


class ConversationDetail(ConversationResponse):
    messages: List[ChatMessage]


class ModelProviderConfig(BaseModel):
    provider: str = Field(..., min_length=1, max_length=50, description="提供商名称")
    api_key: Optional[str] = Field(None, max_length=200, description="API密钥")
    api_base: Optional[str] = Field(None, max_length=500, description="API基础URL")
    model_name: str = Field(..., min_length=1, max_length=100, description="模型名称")
    temperature: float = Field(0.7, ge=0, le=2, description="温度参数，控制随机性")
    max_tokens: int = Field(2048, ge=1, le=128000, description="最大token数")


class ModelProviderResponse(BaseModel):
    id: Optional[str] = None
    provider: str
    model_name: str
    api_base: Optional[str] = None
    is_active: bool = False
    temperature: float = 0.7
    max_tokens: int = 2048
    
    class Config:
        protected_namespaces = ()


class KnowledgeSearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(5, ge=1, le=20)


class KnowledgeSearchResult(BaseModel):
    content: str
    metadata: Dict[str, Any]
    score: float


class ProjectAnalysisRequest(BaseModel):
    project_path: str = Field(..., description="Godot项目路径")


class ProjectAnalysisResponse(BaseModel):
    project_name: str
    engine_version: Optional[str] = None
    scenes: List[Dict[str, Any]] = []
    scripts: List[Dict[str, Any]] = []
    resources: List[Dict[str, Any]] = []
    structure: Dict[str, Any] = {}


class SkillCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="技能名称")
    description: str = Field(..., min_length=1, description="技能描述")
    instructions: Optional[str] = Field(None, description="技能指令")
    icon: str = Field("code", description="图标类型")
    category: str = Field("custom", description="分类")
    is_godot: bool = Field(False, description="是否为Godot技能")


class SkillUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, min_length=1)
    instructions: Optional[str] = None
    icon: Optional[str] = None
    category: Optional[str] = None
    is_godot: Optional[bool] = None


class SkillResponse(BaseModel):
    id: str
    name: str
    description: str
    instructions: Optional[str] = None
    icon: str
    category: str
    is_godot: bool
    is_system: bool
    owner_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class CodeSnippetCreate(BaseModel):
    """创建代码片段请求"""
    title: str = Field(..., min_length=1, max_length=200, description="代码片段标题")
    description: Optional[str] = Field(None, max_length=1000, description="代码片段描述")
    code: str = Field(..., min_length=1, description="代码内容")
    language: str = Field("gdscript", description="编程语言")
    category: str = Field("general", description="分类")
    tags: Optional[List[str]] = Field(None, description="标签列表")
    is_favorite: bool = Field(False, description="是否收藏")


class CodeSnippetUpdate(BaseModel):
    """更新代码片段请求"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    code: Optional[str] = Field(None, min_length=1)
    language: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    is_favorite: Optional[bool] = None


class CodeSnippetResponse(BaseModel):
    """代码片段响应"""
    id: str
    title: str
    description: Optional[str] = None
    code: str
    language: str
    category: str
    tags: Optional[List[str]] = None
    is_favorite: bool
    usage_count: int
    owner_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class CodeSnippetListResponse(BaseModel):
    """代码片段列表响应"""
    snippets: List[CodeSnippetResponse]
    total: int
    page: int
    page_size: int


class ExportFormat(str, Enum):
    """导出格式"""
    TEXT = "text"
    JSON = "json"
    MARKDOWN = "markdown"
    HTML = "html"


class ExportRequest(BaseModel):
    """导出请求"""
    conversation_id: str = Field(..., description="对话ID")
    format: ExportFormat = Field(ExportFormat.MARKDOWN, description="导出格式")
    include_metadata: bool = Field(True, description="是否包含元数据")
    include_timestamps: bool = Field(True, description="是否包含时间戳")


class ExportResponse(BaseModel):
    """导出响应"""
    format: str
    filename: str
    content: str
    content_type: str
    size: int


# ============ 邀请码相关 Schema ============

class InviteCodeCreateRequest(BaseModel):
    """管理员创建邀请码"""
    code: Optional[str] = Field(None, min_length=1, max_length=50, description="自定义邀请码，为空则自动生成")
    membership_days: int = Field(30, ge=1, le=3650, description="会员有效天数")
    max_uses: int = Field(1, ge=1, le=1000, description="最大使用次数")


class InviteCodeResponse(BaseModel):
    """邀请码响应"""
    id: str
    code: str
    membership_days: int
    max_uses: int
    used_count: int
    is_active: bool
    created_by: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class InviteCodeListResponse(BaseModel):
    """邀请码列表响应"""
    invite_codes: List[InviteCodeResponse]
    total: int
    page: int
    page_size: int


class MembershipResponse(BaseModel):
    """会员资格响应"""
    id: str
    user_id: str
    username: Optional[str] = None
    invite_code_str: str
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_active: bool
    created_at: Optional[datetime] = None


class MembershipListResponse(BaseModel):
    """会员资格列表响应"""
    memberships: List[MembershipResponse]
    total: int
    page: int
    page_size: int


class InviteCodeApplyRequest(BaseModel):
    """用户使用邀请码"""
    invite_code: str = Field(..., min_length=1, max_length=50, description="邀请码")


# ============ 问题反馈相关 Schema ============

class FeedbackCreateRequest(BaseModel):
    """用户提交反馈"""
    feedback_type: str = Field("other", max_length=50, description="反馈类型: bug, ui, suggestion, other")
    content: str = Field(..., min_length=5, max_length=2000, description="问题描述")

class FeedbackResponse(BaseModel):
    """反馈响应"""
    id: str
    user_id: str
    username: Optional[str] = None
    feedback_type: str
    content: str
    status: str
    admin_reply: Optional[str] = None
    replied_by: Optional[str] = None
    replied_by_name: Optional[str] = None
    replied_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

class FeedbackListResponse(BaseModel):
    """反馈列表响应"""
    items: List[FeedbackResponse]
    total: int
    page: int
    page_size: int

class FeedbackReplyRequest(BaseModel):
    """管理员回复反馈"""
    reply: str = Field(..., min_length=1, max_length=2000, description="回复内容")


# ============ 通知相关 Schema ============

class NotificationResponse(BaseModel):
    """通知响应"""
    id: str
    title: str
    content: str
    type: str
    reference_id: Optional[str] = None
    is_read: bool
    created_at: datetime

class NotificationListResponse(BaseModel):
    """通知列表响应"""
    items: List[NotificationResponse]
    total: int
    unread_count: int


# ============ 公告相关 Schema ============

class AnnouncementCreateRequest(BaseModel):
    """创建公告"""
    title: str = Field(..., min_length=1, max_length=200, description="公告标题")
    content: str = Field(..., min_length=1, max_length=10000, description="公告内容")
    is_active: bool = Field(True, description="是否发布")
    priority: str = Field("normal", description="优先级: normal, important, urgent")


class AnnouncementUpdateRequest(BaseModel):
    """更新公告"""
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="公告标题")
    content: Optional[str] = Field(None, min_length=1, max_length=10000, description="公告内容")
    is_active: Optional[bool] = Field(None, description="是否发布")
    priority: Optional[str] = Field(None, description="优先级: normal, important, urgent")


class AnnouncementResponse(BaseModel):
    """公告响应"""
    id: str
    title: str
    content: str
    is_active: bool
    priority: str
    created_by: Optional[str] = None
    author_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class AnnouncementListResponse(BaseModel):
    """公告列表响应"""
    items: List[AnnouncementResponse]
    total: int
    page: int
    page_size: int
