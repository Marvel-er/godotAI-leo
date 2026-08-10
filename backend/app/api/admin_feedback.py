"""
管理员反馈管理 API
"""
import logging
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.database import get_db, Feedback, User
from app.models.schemas import FeedbackResponse, FeedbackListResponse, FeedbackReplyRequest
from app.services.auth_service import get_current_admin_user
from app.services.email_service import send_feedback_reply_email

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/admin/feedbacks", tags=["管理员-反馈管理"])


async def _build_feedback_detail(fb: Feedback, db: AsyncSession) -> dict:
    """构建反馈详情，包含用户名信息"""
    # 获取提交者用户名
    user_result = await db.execute(select(User.username).where(User.id == fb.user_id))
    username = user_result.scalar()

    # 获取回复者用户名
    replied_by_name = None
    if fb.replied_by:
        reply_user_result = await db.execute(select(User.username).where(User.id == fb.replied_by))
        replied_by_name = reply_user_result.scalar()

    return {
        "id": fb.id,
        "user_id": fb.user_id,
        "username": username,
        "feedback_type": fb.feedback_type,
        "content": fb.content,
        "status": fb.status,
        "admin_reply": fb.admin_reply,
        "replied_by": fb.replied_by,
        "replied_by_name": replied_by_name,
        "replied_at": fb.replied_at,
        "created_at": fb.created_at,
        "updated_at": fb.updated_at,
    }


@router.get("")
async def list_feedbacks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status_filter: Optional[str] = Query(None, alias="status", description="筛选状态: pending, replied, closed"),
    type_filter: Optional[str] = Query(None, alias="type", description="筛选类型: bug, ui, suggestion, other"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """获取所有反馈列表"""
    query = select(Feedback)
    count_query = select(func.count(Feedback.id))

    if status_filter:
        query = query.where(Feedback.status == status_filter)
        count_query = count_query.where(Feedback.status == status_filter)
    if type_filter:
        query = query.where(Feedback.feedback_type == type_filter)
        count_query = count_query.where(Feedback.feedback_type == type_filter)

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    result = await db.execute(
        query.order_by(Feedback.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    feedbacks = result.scalars().all()

    items = []
    for fb in feedbacks:
        items.append(await _build_feedback_detail(fb, db))

    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/{feedback_id}")
async def get_feedback_detail(
    feedback_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """获取反馈详情"""
    result = await db.execute(select(Feedback).where(Feedback.id == feedback_id))
    feedback = result.scalar_one_or_none()
    if not feedback:
        raise HTTPException(status_code=404, detail="反馈不存在")

    return await _build_feedback_detail(feedback, db)


@router.delete("/{feedback_id}")
async def delete_feedback(
    feedback_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """删除反馈"""
    result = await db.execute(select(Feedback).where(Feedback.id == feedback_id))
    feedback = result.scalar_one_or_none()
    if not feedback:
        raise HTTPException(status_code=404, detail="反馈不存在")

    await db.delete(feedback)
    await db.commit()
    logger.info(f"管理员 {current_user.username} 删除反馈 {feedback_id}")
    return {"message": "删除成功", "id": feedback_id}


@router.post("/{feedback_id}/reply")
async def reply_feedback(
    feedback_id: str,
    request: FeedbackReplyRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """管理员回复反馈"""
    from app.models.database import Notification

    result = await db.execute(select(Feedback).where(Feedback.id == feedback_id))
    feedback = result.scalar_one_or_none()
    if not feedback:
        raise HTTPException(status_code=404, detail="反馈不存在")

    feedback.admin_reply = request.reply.strip()
    feedback.replied_by = current_user.id
    feedback.replied_at = datetime.now(timezone.utc)
    feedback.status = "replied"

    # 获取提交反馈的用户信息
    user_result = await db.execute(select(User).where(User.id == feedback.user_id))
    feedback_user = user_result.scalar_one_or_none()

    # 创建应用内通知
    type_labels = {"bug": "功能异常", "ui": "界面问题", "suggestion": "功能建议", "other": "其他"}
    type_label = type_labels.get(feedback.feedback_type, feedback.feedback_type)

    notification = Notification(
        user_id=feedback.user_id,
        title=f"您的「{type_label}」反馈已收到回复",
        content=feedback.admin_reply,
        type="feedback_reply",
        reference_id=feedback.id,
    )
    db.add(notification)
    await db.commit()
    await db.refresh(feedback)

    # 尝试发送邮件通知（记录结果但不阻塞回复）
    email_status = "skipped"
    if feedback_user and feedback_user.email:
        try:
            email_sent = await send_feedback_reply_email(
                to_email=feedback_user.email,
                username=feedback_user.username,
                feedback_type=feedback.feedback_type,
                content=feedback.content,
                reply=feedback.admin_reply,
            )
            email_status = "sent" if email_sent else "failed"
        except Exception as e:
            logger.error(f"发送反馈回复邮件失败: {e}")
            email_status = "error"

    logger.info(f"管理员 {current_user.username} 回复反馈 {feedback_id}, 邮件状态: {email_status}")

    detail = await _build_feedback_detail(feedback, db)
    detail["notification_created"] = True
    detail["email_status"] = email_status
    return detail
