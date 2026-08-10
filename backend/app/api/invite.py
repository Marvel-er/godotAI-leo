"""邀请码API：管理员管理 + 用户激活 + 会员资格查询"""

import re
import uuid
import secrets
from datetime import datetime, timezone, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, delete

from app.models.database import User, InviteCode, Membership, ModelConfig, get_db
from app.models.schemas import (
    InviteCodeCreateRequest,
    InviteCodeApplyRequest,
)
from app.services.auth_service import (
    get_current_user,
    get_current_admin_user,
)

router = APIRouter(prefix="/invite", tags=["邀请码"])

EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')


def validate_email(email: str) -> bool:
    """验证邮箱格式"""
    return bool(EMAIL_REGEX.match(email))


def generate_invite_code() -> str:
    """生成随机邀请码"""
    return "GODOT-" + secrets.token_hex(4).upper()


def _utc_now():
    return datetime.now(timezone.utc)


# ====== 管理员 API ======

@router.post("/admin/generate")
async def create_invite_code(
    request: InviteCodeCreateRequest,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """管理员创建邀请码"""
    code = request.code.strip().upper() if request.code else generate_invite_code()

    # 检查邀请码是否已存在
    result = await db.execute(select(InviteCode).where(InviteCode.code == code))
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"邀请码 '{code}' 已存在",
        )

    invite = InviteCode(
        code=code,
        membership_days=request.membership_days,
        max_uses=request.max_uses,
        created_by=current_user.id,
    )
    db.add(invite)
    await db.commit()
    await db.refresh(invite)

    return {
        "id": invite.id,
        "code": invite.code,
        "membership_days": invite.membership_days,
        "max_uses": invite.max_uses,
        "used_count": invite.used_count,
        "is_active": invite.is_active,
        "created_at": invite.created_at,
    }


@router.post("/admin/batch-generate")
async def batch_create_invite_codes(
    count: int = Query(1, ge=1, le=100, description="生成数量"),
    membership_days: int = Query(30, ge=1, le=3650, description="会员有效天数"),
    max_uses: int = Query(1, ge=1, le=1000, description="每个码最大使用次数"),
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """管理员批量创建邀请码"""
    codes = []
    for _ in range(count):
        code = generate_invite_code()
        # 确保不会重复
        result = await db.execute(select(InviteCode).where(InviteCode.code == code))
        while result.scalar_one_or_none():
            code = generate_invite_code()
            result = await db.execute(select(InviteCode).where(InviteCode.code == code))

        invite = InviteCode(
            code=code,
            membership_days=membership_days,
            max_uses=max_uses,
            created_by=current_user.id,
        )
        db.add(invite)
        codes.append({"code": code, "membership_days": membership_days})

    await db.commit()

    return {
        "message": f"成功创建 {len(codes)} 个邀请码",
        "codes": codes,
    }


@router.get("/admin/list")
async def list_invite_codes(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    is_active: Optional[bool] = Query(None, description="按活跃状态筛选"),
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """管理员查询邀请码列表"""
    query = select(InviteCode)

    if is_active is not None:
        query = query.where(InviteCode.is_active == is_active)

    # 总数
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # 分页
    query = query.order_by(InviteCode.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    invites = result.scalars().all()

    return {
        "invite_codes": [
            {
                "id": inv.id,
                "code": inv.code,
                "membership_days": inv.membership_days,
                "max_uses": inv.max_uses,
                "used_count": inv.used_count,
                "is_active": inv.is_active,
                "created_by": inv.created_by,
                "created_at": inv.created_at,
                "updated_at": inv.updated_at,
            }
            for inv in invites
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.delete("/admin/{invite_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_invite_code(
    invite_id: str,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """管理员删除邀请码"""
    result = await db.execute(select(InviteCode).where(InviteCode.id == invite_id))
    invite = result.scalar_one_or_none()
    if not invite:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="邀请码不存在")

    await db.delete(invite)
    await db.commit()


@router.put("/admin/{invite_id}/toggle")
async def toggle_invite_code(
    invite_id: str,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """管理员切换邀请码启用/禁用状态"""
    result = await db.execute(select(InviteCode).where(InviteCode.id == invite_id))
    invite = result.scalar_one_or_none()
    if not invite:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="邀请码不存在")

    invite.is_active = not invite.is_active
    await db.commit()

    return {
        "id": invite.id,
        "code": invite.code,
        "is_active": invite.is_active,
    }


# ====== 会员使用记录查询 ======

@router.get("/admin/memberships")
async def list_memberships(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    is_active: Optional[bool] = Query(None, description="按活跃状态筛选"),
    search: Optional[str] = Query(None, description="搜索邀请码或用户名"),
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """管理员查询会员资格记录"""
    query = select(
        Membership, User.username, InviteCode.code, User.avatar_url
    ).join(
        User, Membership.user_id == User.id
    ).join(
        InviteCode, Membership.invite_code_id == InviteCode.id, isouter=True
    )

    if is_active is not None:
        query = query.where(Membership.is_active == is_active)

    if search:
        query = query.where(
            (Membership.invite_code_str.contains(search)) |
            (User.username.contains(search))
        )

    # 总数
    count_sub = query.subquery()
    count_result = await db.execute(select(func.count()).select_from(count_sub))
    total = count_result.scalar()

    # 分页
    query = query.order_by(Membership.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    rows = result.all()

    now = _utc_now()
    memberships = []
    for m, username, _, avatar_url in rows:
        # 计算剩余天数（使用与前端一致的向上取整逻辑）
        days_remaining = 0
        if m.end_date and m.is_active:
            end_dt = m.end_date.replace(tzinfo=timezone.utc)
            if end_dt > now:
                delta = end_dt - now
                days_remaining = delta.days + (1 if delta.seconds > 0 else 0)

        memberships.append({
            "id": m.id,
            "user_id": m.user_id,
            "username": username,
            "invite_code_str": m.invite_code_str,
            "start_date": m.start_date,
            "end_date": m.end_date,
            "is_active": m.is_active,
            "created_at": m.created_at,
            "days_remaining": days_remaining,
            "avatar_url": avatar_url,
        })

    return {
        "memberships": memberships,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.delete("/admin/memberships/{membership_id}")
async def delete_membership(
    membership_id: str,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """管理员删除会员记录"""
    result = await db.execute(
        select(Membership).where(Membership.id == membership_id)
    )
    membership = result.scalar_one_or_none()

    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会员记录不存在",
        )

    await db.delete(membership)
    await db.commit()

    return {"message": "会员记录已删除"}


# ====== 用户 API ======

@router.post("/apply")
async def apply_invite_code(
    request: InviteCodeApplyRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """用户使用邀请码激活/延长会员

    规则：
    - 非会员：使用邀请码激活会员
    - 会员：必须使用全新的（从未使用过的）邀请码来延长会员天数
    """
    code = request.invite_code.strip().upper()

    # 查找邀请码
    result = await db.execute(select(InviteCode).where(InviteCode.code == code))
    invite = result.scalar_one_or_none()

    if not invite:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="邀请码不存在",
        )

    if not invite.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该邀请码已被禁用",
        )

    if invite.used_count >= invite.max_uses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该邀请码已达最大使用次数",
        )

    now = _utc_now()

    # 检查该用户是否已使用过此邀请码（不论会员是否有效）
    result_used = await db.execute(
        select(Membership).where(
            and_(
                Membership.user_id == current_user.id,
                Membership.invite_code_str == code,
            )
        )
    )
    if result_used.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="该邀请码已被您使用过，请使用新的邀请码",
        )

    # 查找用户当前活跃的会员记录
    result2 = await db.execute(
        select(Membership).where(
            and_(
                Membership.user_id == current_user.id,
                Membership.is_active == True,
            )
        ).order_by(Membership.end_date.desc())
    )
    current_membership = result2.scalars().first()

    # 判断会员是否有效（未过期）
    is_member = (
        current_membership is not None
        and current_membership.end_date.replace(tzinfo=timezone.utc) > now
    )

    remaining_days = 0

    if is_member:
        # === 会员用户延长会员 ===
        remaining_days = (current_membership.end_date.replace(tzinfo=timezone.utc) - now).days
        new_end = current_membership.end_date.replace(tzinfo=timezone.utc) + timedelta(days=invite.membership_days)
        # 停用旧记录，创建新记录
        current_membership.is_active = False
        is_reuse = True
    else:
        # === 非会员激活 或 会员已过期重新激活 ===
        new_end = now + timedelta(days=invite.membership_days)
        is_reuse = False

    # 创建新的会员记录
    membership = Membership(
        user_id=current_user.id,
        invite_code_id=invite.id,
        invite_code_str=code,
        start_date=now,
        end_date=new_end,
        is_active=True,
    )
    db.add(membership)
    new_end_date = new_end

    # 更新邀请码使用次数
    invite.used_count += 1

    # 为新激活的会员用户自动创建默认模型配置（仅当用户没有任何模型配置时）
    if not is_reuse:
        from app.config import settings
        if settings.MEMBER_DEFAULT_MODEL_NAME and settings.MEMBER_DEFAULT_API_KEY:
            existing = await db.execute(
                select(ModelConfig).where(ModelConfig.owner_id == current_user.id)
            )
            if not existing.scalars().first():
                default_model = ModelConfig(
                    provider=settings.MEMBER_DEFAULT_MODEL_PROVIDER,
                    model_name=settings.MEMBER_DEFAULT_MODEL_NAME,
                    api_key=settings.MEMBER_DEFAULT_API_KEY,
                    api_base=settings.MEMBER_DEFAULT_API_BASE,
                    temperature=settings.MEMBER_DEFAULT_TEMPERATURE,
                    max_tokens=settings.MEMBER_DEFAULT_MAX_TOKENS,
                    is_active=True,
                    owner_id=current_user.id,
                )
                db.add(default_model)

    await db.commit()

    return {
        "message": "会员天数叠加成功" if is_reuse else "邀请码激活成功",
        "membership_end_date": new_end_date.isoformat(),
        "membership_days_added": invite.membership_days,
        "remaining_days_before": remaining_days if is_reuse else 0,
        "new_total_days": (remaining_days if is_reuse else 0) + invite.membership_days,
        "is_reuse": is_reuse,
    }


@router.get("/my-membership")
async def get_my_membership(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """查询当前用户的会员资格"""
    result = await db.execute(
        select(Membership).where(
            and_(
                Membership.user_id == current_user.id,
                Membership.is_active == True,
            )
        )
    )
    membership = result.scalar_one_or_none()

    now = _utc_now()
    if membership and membership.end_date.replace(tzinfo=timezone.utc) > now:
        end_dt = membership.end_date.replace(tzinfo=timezone.utc)
        delta = end_dt - now
        days_remaining = delta.days + (1 if delta.seconds > 0 else 0)
        return {
            "has_membership": True,
            "start_date": membership.start_date.isoformat() if membership.start_date else None,
            "end_date": end_dt.isoformat(),
            "days_remaining": days_remaining,
            "is_active": True,
        }
    else:
        return {
            "has_membership": False,
            "days_remaining": 0,
            "is_active": False,
        }


# ====== 工具函数 ======

async def check_membership_valid(user_id: str, db: AsyncSession) -> bool:
    """检查用户是否拥有有效会员资格（供其他模块调用）"""
    now = _utc_now()
    result = await db.execute(
        select(Membership).where(
            and_(
                Membership.user_id == user_id,
                Membership.is_active == True,
            )
        )
    )
    membership = result.scalar_one_or_none()
    if not membership:
        return False
    return membership.end_date.replace(tzinfo=timezone.utc) > now


async def get_membership_details(user_id: str, db: AsyncSession) -> dict:
    """获取会员详细信息（供 /auth/me 调用）"""
    now = _utc_now()
    result = await db.execute(
        select(Membership).where(
            and_(
                Membership.user_id == user_id,
                Membership.is_active == True,
            )
        ).order_by(Membership.end_date.desc())
    )
    membership = result.scalars().first()
    if not membership:
        return {
            "is_member": False,
            "membership_days_left": None,
            "membership_end_date": None,
        }

    end_date = membership.end_date.replace(tzinfo=timezone.utc)
    if end_date <= now:
        return {
            "is_member": False,
            "membership_days_left": 0,
            "membership_end_date": end_date.isoformat(),
        }

    # 使用向上取整，确保不足1天也显示为1天（与管理后台计算逻辑一致）
    delta = end_date - now
    days_left = delta.days + (1 if delta.seconds > 0 else 0)
    return {
        "is_member": True,
        "membership_days_left": days_left,
        "membership_end_date": end_date.isoformat(),
    }
