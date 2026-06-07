"""
问题反馈 API
"""
import logging
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_db, Feedback, User
from app.models.schemas import (
    FeedbackCreateRequest, FeedbackResponse, FeedbackListResponse, FeedbackReplyRequest,
)
from app.services.auth_service import get_current_user, get_current_admin_user
from app.services.email_service import send_feedback_reply_email

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/feedback", tags=["问题反馈"])


def _build_feedback_response(fb: Feedback, user: Optional[User] = None, replied_by_user: Optional[User] = None) -> dict:
    return {
        "id": fb.id,
        "user_id": fb.user_id,
        "username": user.username if user else None,
        "feedback_type": fb.feedback_type,
        "content": fb.content,
        "status": fb.status,
        "admin_reply": fb.admin_reply,
        "replied_by": fb.replied_by,
        "replied_by_name": replied_by_user.username if replied_by_user else None,
        "replied_at": fb.replied_at,
        "created_at": fb.created_at,
        "updated_at": fb.updated_at,
    }


@router.post("", status_code=status.HTTP_201_CREATED)
async def submit_feedback(
    request: FeedbackCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """用户提交问题反馈"""
    valid_types = {"bug", "ui", "suggestion", "other"}
    if request.feedback_type not in valid_types:
        raise HTTPException(status_code=400, detail=f"无效的反馈类型，支持: {', '.join(sorted(valid_types))}")

    feedback = Feedback(
        user_id=current_user.id,
        feedback_type=request.feedback_type,
        content=request.content.strip(),
    )
    db.add(feedback)
    await db.commit()
    await db.refresh(feedback)

    logger.info(f"用户 {current_user.username} 提交反馈: {feedback.id}")
    return _build_feedback_response(feedback, user=current_user)


@router.get("")
async def list_my_feedbacks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取当前用户的反馈列表"""
    total_result = await db.execute(
        select(func.count(Feedback.id)).where(Feedback.user_id == current_user.id)
    )
    total = total_result.scalar() or 0

    result = await db.execute(
        select(Feedback)
        .where(Feedback.user_id == current_user.id)
        .order_by(Feedback.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    feedbacks = result.scalars().all()

    items = [_build_feedback_response(fb, user=current_user) for fb in feedbacks]
    return {"items": items, "total": total, "page": page, "page_size": page_size}
