"""
新手引导系统API
提供新手引导步骤、进度跟踪等功能
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import uuid
import logging
from datetime import datetime

from app.models.database import get_db
from app.core.errors import AppException, ErrorCode

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/onboarding", tags=["onboarding"])


# 引导步骤定义
ONBOARDING_STEPS = [
    {
        "id": "welcome",
        "title": "欢迎使用",
        "description": "欢迎来到Godot游戏开发智能助手！让我们一起开始探索之旅。",
        "order": 1,
        "category": "getting_started",
        "tips": ["本助手可以帮助您解决Godot开发中的各种问题", "您可以通过对话与AI助手交流"]
    },
    {
        "id": "configure_model",
        "title": "配置AI模型",
        "description": "首先，让我们配置一个AI模型。点击设置按钮，选择一个模型提供商并输入API密钥。",
        "order": 2,
        "category": "getting_started",
        "tips": ["支持OpenAI、DeepSeek、Moonshot等多种模型", "也可以使用本地Ollama模型"]
    },
    {
        "id": "first_chat",
        "title": "第一次对话",
        "description": "现在，尝试发送您的第一条消息！问问关于Godot的任何问题。",
        "order": 3,
        "category": "getting_started",
        "tips": ["可以问关于GDScript语法的问题", "也可以询问游戏开发的最佳实践"]
    },
    {
        "id": "explore_skills",
        "title": "探索技能库",
        "description": "技能库包含了各种专业领域的知识。查看可用的技能，了解它们的功能。",
        "order": 4,
        "category": "features",
        "tips": ["技能会自动匹配您的问题", "您也可以手动查看技能详情"]
    },
    {
        "id": "knowledge_base",
        "title": "知识库搜索",
        "description": "知识库包含了丰富的Godot开发资料。尝试搜索一个主题。",
        "order": 5,
        "category": "features",
        "tips": ["支持按分类浏览", "可以搜索特定主题"]
    },
    {
        "id": "code_snippets",
        "title": "代码片段管理",
        "description": "保存常用的代码片段，方便以后复用。",
        "order": 6,
        "category": "features",
        "tips": ["支持多种编程语言", "可以添加标签和分类"]
    },
    {
        "id": "export_chat",
        "title": "导出对话",
        "description": "将有价值的对话导出保存，支持多种格式。",
        "order": 7,
        "category": "features",
        "tips": ["支持Markdown、JSON、HTML等格式", "可以包含元数据和时间戳"]
    },
    {
        "id": "customize_settings",
        "title": "个性化设置",
        "description": "根据您的喜好调整设置，获得更好的使用体验。",
        "order": 8,
        "category": "advanced",
        "tips": ["可以调整模型参数", "可以切换不同的模型"]
    }
]


# 引导进度存储（内存中，实际应用应持久化）
_user_progress: Dict[str, Dict[str, Any]] = {}


class OnboardingStep(BaseModel):
    """引导步骤"""
    id: str
    title: str
    description: str
    order: int
    category: str
    tips: List[str] = []


class OnboardingProgress(BaseModel):
    """引导进度"""
    user_id: str
    completed_steps: List[str] = []
    current_step: Optional[str] = None
    is_completed: bool = False
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class CompleteStepRequest(BaseModel):
    """完成步骤请求"""
    step_id: str


class OnboardingStatus(BaseModel):
    """引导状态"""
    is_new_user: bool
    total_steps: int
    completed_steps: int
    progress_percentage: float
    current_step: Optional[OnboardingStep] = None
    next_step: Optional[OnboardingStep] = None
    steps: List[OnboardingStep]


@router.get("/steps", response_model=List[OnboardingStep])
async def get_onboarding_steps():
    """获取所有引导步骤"""
    return [OnboardingStep(**step) for step in ONBOARDING_STEPS]


@router.get("/status", response_model=OnboardingStatus)
async def get_onboarding_status(user_id: str = "default"):
    """获取引导状态"""
    progress = _user_progress.get(user_id, {
        "completed_steps": [],
        "current_step": None,
        "started_at": None,
        "completed_at": None
    })
    
    completed_steps = progress["completed_steps"]
    total_steps = len(ONBOARDING_STEPS)
    is_new_user = len(completed_steps) == 0
    
    # 找到当前步骤和下一步骤
    current_step = None
    next_step = None
    
    for step in ONBOARDING_STEPS:
        if step["id"] not in completed_steps:
            if current_step is None:
                current_step = OnboardingStep(**step)
            elif next_step is None:
                next_step = OnboardingStep(**step)
                break
    
    # 计算进度百分比
    progress_percentage = (len(completed_steps) / total_steps * 100) if total_steps > 0 else 0
    
    return OnboardingStatus(
        is_new_user=is_new_user,
        total_steps=total_steps,
        completed_steps=len(completed_steps),
        progress_percentage=progress_percentage,
        current_step=current_step,
        next_step=next_step,
        steps=[OnboardingStep(**step) for step in ONBOARDING_STEPS]
    )


@router.post("/complete-step", response_model=OnboardingProgress)
async def complete_step(
    request: CompleteStepRequest,
    user_id: str = "default"
):
    """完成一个引导步骤"""
    # 验证步骤是否存在
    step_exists = any(step["id"] == request.step_id for step in ONBOARDING_STEPS)
    if not step_exists:
        raise AppException(
            ErrorCode.NOT_FOUND,
            detail=f"引导步骤 {request.step_id} 不存在"
        )
    
    # 获取或初始化用户进度
    if user_id not in _user_progress:
        _user_progress[user_id] = {
            "completed_steps": [],
            "current_step": None,
            "started_at": datetime.now(),
            "completed_at": None
        }
    
    progress = _user_progress[user_id]
    
    # 添加完成的步骤
    if request.step_id not in progress["completed_steps"]:
        progress["completed_steps"].append(request.step_id)
    
    # 检查是否全部完成
    if len(progress["completed_steps"]) >= len(ONBOARDING_STEPS):
        progress["completed_at"] = datetime.now()
    
    return OnboardingProgress(
        user_id=user_id,
        completed_steps=progress["completed_steps"],
        current_step=request.step_id,
        is_completed=len(progress["completed_steps"]) >= len(ONBOARDING_STEPS),
        started_at=progress["started_at"],
        completed_at=progress["completed_at"]
    )


@router.post("/reset", response_model=OnboardingProgress)
async def reset_onboarding(user_id: str = "default"):
    """重置引导进度"""
    _user_progress[user_id] = {
        "completed_steps": [],
        "current_step": None,
        "started_at": datetime.now(),
        "completed_at": None
    }
    
    return OnboardingProgress(
        user_id=user_id,
        completed_steps=[],
        current_step=None,
        is_completed=False,
        started_at=_user_progress[user_id]["started_at"],
        completed_at=None
    )


@router.get("/progress", response_model=OnboardingProgress)
async def get_progress(user_id: str = "default"):
    """获取用户引导进度"""
    progress = _user_progress.get(user_id, {
        "completed_steps": [],
        "current_step": None,
        "started_at": None,
        "completed_at": None
    })
    
    return OnboardingProgress(
        user_id=user_id,
        completed_steps=progress["completed_steps"],
        current_step=progress["completed_steps"][-1] if progress["completed_steps"] else None,
        is_completed=len(progress["completed_steps"]) >= len(ONBOARDING_STEPS),
        started_at=progress["started_at"],
        completed_at=progress["completed_at"]
    )


@router.get("/tips/{step_id}")
async def get_step_tips(step_id: str):
    """获取步骤提示"""
    for step in ONBOARDING_STEPS:
        if step["id"] == step_id:
            return {
                "step_id": step_id,
                "tips": step.get("tips", [])
            }
    
    raise AppException(
        ErrorCode.NOT_FOUND,
        detail=f"引导步骤 {step_id} 不存在"
    )
