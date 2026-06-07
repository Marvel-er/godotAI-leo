"""导出 API：将 AI 回答导出为 PDF 或 Markdown 文件"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional
from urllib.parse import quote
import logging

from app.models.database import get_db, async_session, Message, Conversation, User
from app.services.export_service import export_service
from app.services.auth_service import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/export", tags=["export"])


class ExportRequest(BaseModel):
    message_id: str
    format: str  # "pdf" | "md"


@router.post("/message")
async def export_message(
    request: ExportRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """导出单条消息为 PDF 或 Markdown"""
    if request.format not in ("pdf", "md"):
        raise HTTPException(status_code=400, detail="格式必须是 pdf 或 md")

    # 查询消息
    result = await db.execute(
        select(Message).where(Message.id == request.message_id)
    )
    message = result.scalar_one_or_none()
    if not message:
        raise HTTPException(status_code=404, detail="消息不存在")

    # 验证所有权
    conv_result = await db.execute(
        select(Conversation).where(Conversation.id == message.conversation_id)
    )
    conversation = conv_result.scalar_one_or_none()
    if not conversation or conversation.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问该消息")

    # 生成标题
    title = conversation.title or "AI回答"

    # 生成文件
    try:
        if request.format == "pdf":
            file_content = export_service.generate_pdf(message.content, title)
            media_type = "application/pdf"
            filename = export_service.generate_filename(title, "pdf")
        else:
            file_content = export_service.generate_markdown(message.content, title)
            media_type = "text/markdown; charset=utf-8"
            filename = export_service.generate_filename(title, "md")

        return Response(
            content=file_content,
            media_type=media_type,
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{quote(filename)}",
                "Content-Length": str(len(file_content)),
            },
        )
    except Exception as e:
        logger.error(f"导出失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="导出失败，请稍后重试")
