"""认证API：用户注册、登录、刷新Token、用户信息"""

import re
import os
import uuid
import io
from datetime import datetime, timezone, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from PIL import Image

from app.models.database import User, InviteCode, Membership, get_db
from app.api.invite import get_membership_details
from app.models.schemas import (
    UserRegisterRequest,
    UserLoginRequest,
    UserResponse,
    TokenResponse,
    RefreshTokenRequest,
    ChangePasswordRequest,
)
from app.services.auth_service import (
    hash_password,
    verify_password,
    create_tokens,
    decode_token,
    get_current_user,
    security,
    validate_password_strength,
)
from app.core.security_logger import log_login_failure

router = APIRouter(prefix="/auth", tags=["认证"])

AVATARS_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'avatars')
os.makedirs(AVATARS_DIR, exist_ok=True)

EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')


def _utc_now():
    return datetime.now(timezone.utc)


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(request: UserRegisterRequest, db: AsyncSession = Depends(get_db)):
    """用户注册"""
    username = request.username.strip()
    email = request.email.strip().lower()
    invite_code_str = request.invite_code.strip().upper()

    # 验证邮箱格式
    if not EMAIL_REGEX.match(email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱格式不正确，请输入有效的邮箱地址",
        )

    # 验证密码强度
    is_valid, error_msg = validate_password_strength(request.password)
    if not is_valid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error_msg)

    # 检查用户名是否已存在
    result = await db.execute(select(User).where(User.username == username))
    existing_user = result.scalar_one_or_none()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="用户名已被注册",
        )

    # 检查邮箱是否已存在
    result = await db.execute(select(User).where(User.email == email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="邮箱已被注册",
        )

    # 验证邀请码
    result = await db.execute(select(InviteCode).where(InviteCode.code == invite_code_str))
    invite = result.scalar_one_or_none()

    if not invite:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邀请码无效，请输入有效的邀请码",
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

    # 创建用户
    user = User(
        username=username,
        email=email,
        hashed_password=hash_password(request.password),
        role="user",
        is_active=True,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    # 创建会员资格
    now = _utc_now()
    membership = Membership(
        user_id=user.id,
        invite_code_id=invite.id,
        invite_code_str=invite_code_str,
        start_date=now,
        end_date=now + timedelta(days=invite.membership_days),
        is_active=True,
    )
    db.add(membership)
    invite.used_count += 1

    tokens = create_tokens(user.id, user.username, user.role)
    user.last_login = _utc_now()
    membership_info = await get_membership_details(user.id, db)
    await db.commit()

    return {
        **tokens,
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active,
            "is_verified": user.is_verified,
            "is_member": membership_info["is_member"],
            "membership_days_left": membership_info["membership_days_left"],
            "membership_end_date": membership_info["membership_end_date"],
            "avatar_url": user.avatar_url,
        },
    }


@router.post("/login", response_model=TokenResponse)
async def login(request: UserLoginRequest, db: AsyncSession = Depends(get_db)):
    """用户登录"""
    username = request.username.strip()

    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(request.password, user.hashed_password):
        log_login_failure(username, "unknown", "密码错误")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账户已被禁用，请联系管理员",
        )

    tokens = create_tokens(user.id, user.username, user.role)
    user.last_login = _utc_now()
    membership_info = await get_membership_details(user.id, db)
    await db.commit()

    return {
        **tokens,
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active,
            "is_verified": user.is_verified,
            "is_member": membership_info["is_member"],
            "membership_days_left": membership_info["membership_days_left"],
            "membership_end_date": membership_info["membership_end_date"],
            "avatar_url": user.avatar_url,
        },
    }


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(request: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    """刷新Token"""
    try:
        payload = decode_token(request.refresh_token)
    except HTTPException:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新Token",
        )

    token_type = payload.get("type", "")
    if token_type != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的Token类型",
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的Token",
        )

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在或已被禁用",
        )

    tokens = create_tokens(user.id, user.username, user.role)
    membership_info = await get_membership_details(user.id, db)
    return {
        **tokens,
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active,
            "is_verified": user.is_verified,
            "is_member": membership_info["is_member"],
            "membership_days_left": membership_info["membership_days_left"],
            "membership_end_date": membership_info["membership_end_date"],
            "avatar_url": user.avatar_url,
        },
    }


@router.put("/password")
async def change_password(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """修改密码"""
    # Verify current password
    if not verify_password(request.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前密码不正确",
        )
    
    # Validate new password strength
    is_valid, error_msg = validate_password_strength(request.new_password)
    if not is_valid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error_msg)
    
    # Check new password is different from current
    if verify_password(request.new_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="新密码不能与当前密码相同",
        )
    
    # Update password
    current_user.hashed_password = hash_password(request.new_password)
    await db.commit()
    
    return {"message": "密码修改成功"}


@router.post("/avatar")
async def upload_avatar(
    file: UploadFile = File(..., description="头像图片"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """上传头像"""
    # Validate file type
    allowed_types = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="仅支持 JPG、PNG、WEBP 格式的图片",
        )
    
    # Read and validate file size (5MB max)
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="图片大小不能超过 5MB",
        )
    
    # Process image: resize to square and compress
    try:
        img = Image.open(io.BytesIO(content))
        img = img.convert("RGB")
        
        # Crop to square (center crop)
        w, h = img.size
        size = min(w, h)
        left = (w - size) // 2
        top = (h - size) // 2
        img = img.crop((left, top, left + size, top + size))
        
        # Resize to 256x256
        img = img.resize((256, 256), Image.LANCZOS)
        
        # Save as JPEG with compression
        filename = f"{uuid.uuid4().hex}.jpg"
        filepath = os.path.join(AVATARS_DIR, filename)
        img.save(filepath, "JPEG", quality=85)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="图片处理失败，请尝试其他图片",
        )
    
    # Delete old avatar file if exists
    if current_user.avatar_url:
        old_path = os.path.join(os.path.dirname(AVATARS_DIR), current_user.avatar_url.lstrip("/uploads/"))
        if os.path.exists(old_path):
            try:
                os.remove(old_path)
            except OSError:
                pass
    
    # Update user avatar URL
    avatar_url = f"/uploads/avatars/{filename}"
    current_user.avatar_url = avatar_url
    await db.commit()
    
    return {"message": "头像上传成功", "avatar_url": avatar_url}


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """获取当前用户信息"""
    membership_info = await get_membership_details(current_user.id, db)
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "role": current_user.role,
        "is_active": current_user.is_active,
        "is_verified": current_user.is_verified,
        "last_login": current_user.last_login,
        "created_at": current_user.created_at,
        "is_member": membership_info["is_member"],
        "membership_days_left": membership_info["membership_days_left"],
        "membership_end_date": membership_info["membership_end_date"],
        "avatar_url": current_user.avatar_url,
    }


@router.post("/logout")
async def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: User = Depends(get_current_user),
):
    """用户登出（客户端删除Token即可，此处为占位）"""
    return {"message": "已成功登出"}
