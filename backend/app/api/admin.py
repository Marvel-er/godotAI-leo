"""管理员API：用户管理、仪表盘统计"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from typing import Optional
import logging

from app.models.database import User, Conversation, Message, ModelConfig, Skill, CodeSnippet, TokenUsage, InviteCode, Membership, get_db
from app.models.schemas import (
    UserResponse,
    UserAdminUpdateRequest,
)
from app.services.auth_service import (
    get_current_admin_user,
    hash_password,
    validate_password_strength,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/admin", tags=["管理后台"])

SORT_COLUMNS = {
    "username": User.username,
    "email": User.email,
    "role": User.role,
    "is_active": User.is_active,
    "created_at": User.created_at,
    "last_login": User.last_login,
}

def _log_admin_action(action: str, admin_user: User, target_desc: str, details: Optional[dict] = None):
    """记录管理员操作审计日志"""
    log_data = {
        "action": action,
        "admin_id": admin_user.id,
        "admin_name": admin_user.username,
        "target": target_desc,
    }
    if details:
        log_data.update(details)
    logger.warning(f"[AUDIT] {log_data}")


@router.get("/dashboard")
async def get_dashboard(
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """仪表盘统计"""
    user_count_result = await db.execute(select(func.count()).select_from(User))
    user_count = user_count_result.scalar()

    conversation_count_result = await db.execute(select(func.count()).select_from(Conversation))
    conversation_count = conversation_count_result.scalar()

    message_count_result = await db.execute(select(func.count()).select_from(Message))
    message_count = message_count_result.scalar()

    model_count_result = await db.execute(select(func.count()).select_from(ModelConfig))
    model_count = model_count_result.scalar()

    active_user_result = await db.execute(
        select(func.count()).select_from(User).where(User.is_active == True)
    )
    active_user_count = active_user_result.scalar()

    # 在线用户：最近 5 分钟内有 TokenUsage 记录（即发起过 API 调用）的用户
    from datetime import datetime, timezone, timedelta
    five_min_ago = datetime.now(timezone.utc) - timedelta(minutes=5)
    online_user_result = await db.execute(
        select(func.count(func.distinct(TokenUsage.user_id)))
        .where(TokenUsage.usage_date >= five_min_ago.replace(tzinfo=None))
    )
    online_user_count = online_user_result.scalar()

    # 今日新增用户
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    new_today_result = await db.execute(
        select(func.count()).select_from(User).where(User.created_at >= today_start)
    )
    new_user_today = new_today_result.scalar()

    # 最近注册的用户
    recent_result = await db.execute(
        select(User).order_by(User.created_at.desc()).limit(5)
    )
    recent_users = [
        {
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "role": u.role,
            "is_active": u.is_active,
            "avatar_url": u.avatar_url,
            "created_at": u.created_at,
        }
        for u in recent_result.scalars().all()
    ]

    return {
        "stats": {
            "user_count": user_count,
            "active_user_count": active_user_count,
            "online_user_count": online_user_count,
            "new_user_today": new_user_today,
            "conversation_count": conversation_count,
            "message_count": message_count,
            "model_count": model_count,
        },
        "recent_users": recent_users,
    }


@router.get("/users")
async def list_users(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索用户名"),
    role: Optional[str] = Query(None, description="按角色筛选"),
    sort_by: Optional[str] = Query("created_at", description="排序字段: username, email, role, is_active, created_at, last_login"),
    sort_order: Optional[str] = Query("desc", description="排序方向: asc, desc"),
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """用户列表（含每个用户的对话数/消息数）"""
    query = select(User)

    if search:
        query = query.where(User.username.contains(search))
    if role:
        query = query.where(User.role == role)

    # 排序
    sort_col = SORT_COLUMNS.get(sort_by, User.created_at)
    if sort_order == "asc":
        query = query.order_by(sort_col.asc())
    else:
        query = query.order_by(sort_col.desc())

    # 总数
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # 分页
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    users = result.scalars().all()

    # 批量查询每个用户的对话数、消息数和请求次数（TokenUsage记录数）
    user_ids = [u.id for u in users]
    conv_counts = {}
    msg_counts = {}
    request_counts = {}
    if user_ids:
        conv_result = await db.execute(
            select(Conversation.owner_id, func.count(Conversation.id))
            .where(Conversation.owner_id.in_(user_ids))
            .group_by(Conversation.owner_id)
        )
        conv_counts = {row[0]: row[1] for row in conv_result.all()}

        msg_result = await db.execute(
            select(Conversation.owner_id, func.count(Message.id))
            .join(Message, Message.conversation_id == Conversation.id)
            .where(Conversation.owner_id.in_(user_ids))
            .group_by(Conversation.owner_id)
        )
        msg_counts = {row[0]: row[1] for row in msg_result.all()}

        # 查询每个用户的 TokenUsage 记录数（即请求次数）
        req_result = await db.execute(
            select(TokenUsage.user_id, func.count(TokenUsage.id))
            .where(TokenUsage.user_id.in_(user_ids))
            .group_by(TokenUsage.user_id)
        )
        request_counts = {row[0]: row[1] for row in req_result.all()}

    return {
        "users": [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "role": u.role,
                "is_active": u.is_active,
                "is_verified": u.is_verified,
                "avatar_url": u.avatar_url,
                "last_login": u.last_login,
                "created_at": u.created_at,
                "conversation_count": conv_counts.get(u.id, 0),
                "message_count": msg_counts.get(u.id, 0),
                "request_count": request_counts.get(u.id, 0),
            }
            for u in users
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/users/{user_id}")
async def get_user(
    user_id: str,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """获取用户详情"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    # 获取用户统计数据
    conv_count_result = await db.execute(
        select(func.count(Conversation.id)).where(Conversation.owner_id == user_id)
    )
    conversation_count = conv_count_result.scalar()

    msg_count_result = await db.execute(
        select(func.count(Message.id))
        .join(Conversation, Message.conversation_id == Conversation.id)
        .where(Conversation.owner_id == user_id)
    )
    message_count = msg_count_result.scalar()

    model_count_result = await db.execute(
        select(func.count(ModelConfig.id)).where(ModelConfig.owner_id == user_id)
    )
    model_count = model_count_result.scalar()

    # 请求次数（TokenUsage 记录数）
    request_count_result = await db.execute(
        select(func.count(TokenUsage.id)).where(TokenUsage.user_id == user_id)
    )
    request_count = request_count_result.scalar()

    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
        "is_active": user.is_active,
        "is_verified": user.is_verified,
        "avatar_url": user.avatar_url,
        "last_login": user.last_login,
        "created_at": user.created_at,
        "updated_at": user.updated_at,
        "conversation_count": conversation_count,
        "message_count": message_count,
        "model_count": model_count,
        "request_count": request_count,
    }


@router.put("/users/{user_id}")
async def update_user(
    user_id: str,
    request: UserAdminUpdateRequest,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """更新用户信息"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    changes = {}

    if request.email is not None:
        new_email = request.email.strip().lower() if request.email else None
        if user.email != new_email:
            changes["email"] = f"{user.email!r} -> {new_email!r}"
            user.email = new_email

    if request.role is not None:
        if request.role not in ("user", "admin"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="无效的角色")
        if user.role != request.role:
            changes["role"] = f"{user.role!r} -> {request.role!r}"
            user.role = request.role

    if request.is_active is not None:
        if user.is_active != request.is_active:
            changes["is_active"] = f"{user.is_active} -> {request.is_active}"
            user.is_active = request.is_active

    if request.is_verified is not None:
        if user.is_verified != request.is_verified:
            changes["is_verified"] = f"{user.is_verified} -> {request.is_verified}"
            user.is_verified = request.is_verified

    if request.password is not None:
        is_valid, error_msg = validate_password_strength(request.password)
        if not is_valid:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error_msg)
        user.hashed_password = hash_password(request.password)
        changes["password"] = "changed"

    if changes:
        _log_admin_action("update_user", current_user, user.username, changes)

    await db.commit()
    await db.refresh(user)

    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
        "is_active": user.is_active,
        "is_verified": user.is_verified,
        "avatar_url": user.avatar_url,
    }


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """删除用户（级联删除其所有数据）"""
    if current_user.id == user_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="不能删除自己的账户")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    username = user.username

    # 级联删除：先删 TokenUsage（FK 到 conversations）
    conv_ids_result = await db.execute(
        select(Conversation.id).where(Conversation.owner_id == user_id)
    )
    conv_ids = [row[0] for row in conv_ids_result.all()]

    if conv_ids:
        # 删除对话中的消息
        await db.execute(
            delete(Message).where(Message.conversation_id.in_(conv_ids))
        )
        # 删除 token 使用记录
        await db.execute(
            delete(TokenUsage).where(TokenUsage.user_id == user_id)
        )

    # 删除对话
    await db.execute(
        delete(Conversation).where(Conversation.owner_id == user_id)
    )

    # 删除模型配置
    await db.execute(
        delete(ModelConfig).where(ModelConfig.owner_id == user_id)
    )

    # 删除技能
    await db.execute(
        delete(Skill).where(Skill.owner_id == user_id)
    )

    # 删除代码片段
    await db.execute(
        delete(CodeSnippet).where(CodeSnippet.owner_id == user_id)
    )

    # 删除会员资格
    await db.execute(
        delete(Membership).where(Membership.user_id == user_id)
    )

    # 最后删除用户
    await db.delete(user)

    _log_admin_action("delete_user", current_user, username, {"user_id": user_id})

    await db.commit()


@router.get("/user-models")
async def get_user_model_configs(
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """获取所有用户的模型配置列表（按用户分组）"""
    result = await db.execute(
        select(User.username, ModelConfig.model_name, ModelConfig.provider, ModelConfig.is_active)
        .join(ModelConfig, ModelConfig.owner_id == User.id)
        .order_by(User.username, ModelConfig.model_name)
    )
    rows = result.all()

    user_models: dict[str, dict] = {}
    for username, model_name, provider, is_active in rows:
        if username not in user_models:
            user_models[username] = {"username": username, "models": []}
        user_models[username]["models"].append({
            "model_name": model_name,
            "provider": provider,
            "is_active": is_active,
        })

    return {"user_models": list(user_models.values())}
