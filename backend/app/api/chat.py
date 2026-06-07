from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional, List
from pydantic import BaseModel
import uuid
import logging
from datetime import datetime

from app.models.database import get_db, async_session, Conversation, Message, TokenUsage, User, ConversationSummary
from app.models.schemas import (
    ChatRequest, ChatResponse, ConversationCreate,
    ConversationResponse, ConversationDetail
)
from app.services.llm_service import llm_service
from app.services.knowledge_service import knowledge_service
from app.services.search_service import search_engine
from app.services.skill_matcher import skill_matcher
from app.services.auth_service import get_current_user
from app.services.context_engine import context_engine
from app.api.invite import check_membership_valid
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["chat"])


class RenameRequest(BaseModel):
    title: str


@router.post("", response_model=None)
async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    # 检查会员资格
    if current_user.role != "admin":
        has_membership = await check_membership_valid(current_user.id, db)
        if not has_membership:
            raise HTTPException(
                status_code=403,
                detail="您的会员资格已过期，请使用有效邀请码续费后再进行对话。点击下方「输入邀请码」按钮续费。"
            )

    if not request.conversation_id:
        conversation = Conversation(
            id=str(uuid.uuid4()),
            title=request.message[:50],
            model_provider=request.model_provider,
            model_name=request.model_name,
            owner_id=current_user.id,
        )
        db.add(conversation)
        await db.flush()
        conversation_id = conversation.id
    else:
        conversation_id = request.conversation_id
        result = await db.execute(select(Conversation).where(Conversation.id == conversation_id, Conversation.owner_id == current_user.id))
        conversation = result.scalar_one_or_none()
        if not conversation:
            # 对话不存在（如数据库重置后），创建新对话
            conversation = Conversation(
                id=str(uuid.uuid4()),
                title=request.message[:50],
                model_provider=request.model_provider,
                model_name=request.model_name,
                owner_id=current_user.id,
            )
            db.add(conversation)
            await db.flush()
            conversation_id = conversation.id

    user_message = Message(
        id=str(uuid.uuid4()),
        conversation_id=conversation_id,
        role="user",
        content=request.message
    )
    db.add(user_message)
    conversation.updated_at = datetime.now()
    await db.commit()

    history_result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
    )
    history = history_result.scalars().all()

    # === 三层记忆管道 ===
    from app.main import memory_service

    # 1. 意图分析：根据用户意图调整记忆策略
    intent = context_engine.analyze_intent(request.message, list(history))

    # 2. 长期记忆：检索用户长期记忆（偏好/技能/项目信息）
    long_term_memories = await memory_service.retrieve_relevant_memories(
        db, current_user.id, request.message
    ) if intent.needs_long_term_memory else []

    # 3. 会话摘要：获取当前会话的结构化摘要
    session_summary = None
    if intent.needs_session_summary and len(history) > 6:
        session_summary = await memory_service.get_session_memory(db, conversation_id)

    # 4. 工作记忆：根据意图调整历史窗口
    working_messages = []
    if intent.suggested_history_count > 0:
        working_messages = history[-intent.suggested_history_count * 2:]  # 每条消息 user+assistant

    # 5. 指代消解
    resolved_message = context_engine.resolve_references(request.message, working_messages)

    # 6. 构建模型身份
    model_identity = ""
    if request.model_provider and request.model_name:
        model_identity = f"""

## 当前运行模型信息（重要）
你当前运行的模型是：**{request.model_name}**（提供商：{request.model_provider}）。
当用户询问你基于什么模型运行时，必须如实回答你基于 **{request.model_name}** 模型运行。"""

    # 7. 构建系统消息（含记忆层）
    system_content = memory_service.build_context_system_message(
        session_summary=session_summary,
        long_term_memories=long_term_memories,
        model_identity=model_identity,
    )

    # 8. 组装最终 messages 数组
    messages = [{"role": "system", "content": system_content}]
    for msg in working_messages:
        messages.append({"role": msg.role, "content": msg.content})

    # 如用户消息被消解修改，用消解后的版本
    if resolved_message != request.message:
        messages.append({"role": "user", "content": resolved_message})
    else:
        messages.append({"role": "user", "content": request.message})

    # 9. 动态注入 RAG 知识库
    context = await knowledge_service.get_relevant_context(request.message)
    if context:
        knowledge_block = f"""

## 知识库参考
{context}"""
        messages[0]["content"] += knowledge_block

    # 10. 动态注入技能匹配
    from app.api.skills import SYSTEM_SKILLS
    matched_skills = skill_matcher.match_skills(
        user_message=request.message,
        available_skills=SYSTEM_SKILLS,
        max_matches=3,
        min_score=0.3
    )
    if matched_skills:
        skill_context_parts = []
        for match in matched_skills:
            skill_context_parts.append(
                f"### 已激活技能：{match.skill_name}（相关度：{match.relevance_score:.0%}）\n"
                f"技能指令：\n{match.instructions}"
            )
        skill_context = f"""

## 自动匹配的技能指令（必须严格遵循）
{chr(10).join(skill_context_parts)}"""
        messages[0]["content"] += skill_context
        logger.info(f"技能匹配: {[m.skill_name for m in matched_skills]}")

    # 11. 动态注入搜索结果
    search_result = await search_engine.search(request.message)
    if search_result.get("need_search"):
        search_context = f"""
## 搜索结果参考
{search_result.get('formatted_output', '')}

请结合以上搜索结果、内置知识库和你的专业知识，为用户提供全面、准确的回答。引用外部资源时请标注来源。"""
        messages[0]["content"] += search_context

    if request.stream:
        return StreamingResponse(
            stream_chat_response(
                messages=messages,
                conversation_id=conversation_id,
                user_id=current_user.id,
                provider=request.model_provider,
                model_id=request.model_id,
                temperature=request.temperature or settings.DEFAULT_TEMPERATURE,
                max_tokens=request.max_tokens or settings.DEFAULT_MAX_TOKENS,
                model_name=request.model_name
            ),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
    else:
        response_text = ""
        async for chunk in llm_service.chat(
            messages=messages,
            user_id=current_user.id,
            provider_name=request.model_provider,
            model_id=request.model_id,
            temperature=request.temperature or settings.DEFAULT_TEMPERATURE,
            max_tokens=request.max_tokens or settings.DEFAULT_MAX_TOKENS,
            stream=False
        ):
            response_text += chunk

        assistant_message = Message(
            id=str(uuid.uuid4()),
            conversation_id=conversation_id,
            role="assistant",
            content=response_text
        )
        db.add(assistant_message)

        # 保存Token使用统计
        all_text = request.message + response_text
        input_tokens = len(request.message) // 4
        output_tokens = len(response_text) // 4
        token_usage = TokenUsage(
            id=str(uuid.uuid4()),
            user_id=current_user.id,
            conversation_id=conversation_id,
            model_name=request.model_name or request.model_provider or "unknown",
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=input_tokens + output_tokens,
        )
        db.add(token_usage)
        await db.commit()

        # 异步触发记忆更新（后台任务，不阻塞响应）
        import asyncio
        async def update_memories():
            async with async_session() as memory_db:
                from app.main import memory_service
                await memory_service.maybe_generate_summary(memory_db, conversation_id)
                await memory_service.extract_and_store_memories(memory_db, current_user.id, conversation_id)
        asyncio.create_task(update_memories())

        return ChatResponse(
            message=response_text,
            conversation_id=conversation_id
        )


async def stream_chat_response(
    messages: list,
    conversation_id: str,
    user_id: str,
    provider: Optional[str] = None,
    model_id: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: int = 4096,
    model_name: Optional[str] = None
):
    full_response = ""
    try:
        async for chunk in llm_service.chat(
            messages=messages,
            user_id=user_id,
            provider_name=provider,
            model_id=model_id,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True
        ):
            if chunk is None:
                continue
            full_response += chunk
            yield f"data: {chunk}\n\n"
    except Exception as e:
        logger.error(f"流式响应异常: {e}", exc_info=True)
        yield f"data: 错误：生成过程中断\n\n"

    if full_response:
        try:
            async with async_session() as db:
                assistant_message = Message(
                    id=str(uuid.uuid4()),
                    conversation_id=conversation_id,
                    role="assistant",
                    content=full_response
                )
                db.add(assistant_message)

                all_messages_text = "".join(msg.get("content", "") for msg in messages)
                input_tokens = len(all_messages_text) // 4
                output_tokens = len(full_response) // 4

                token_usage = TokenUsage(
                    id=str(uuid.uuid4()),
                    user_id=user_id,
                    conversation_id=conversation_id,
                    model_name=model_name or provider or "unknown",
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    total_tokens=input_tokens + output_tokens
                )
                db.add(token_usage)
                await db.commit()

                # 异步触发记忆更新（后台任务，不阻塞响应）
                import asyncio
                async def update_memories_stream():
                    async with async_session() as memory_db:
                        from app.main import memory_service
                        await memory_service.maybe_generate_summary(memory_db, conversation_id)
                        await memory_service.extract_and_store_memories(memory_db, user_id, conversation_id)
                asyncio.create_task(update_memories_stream())
        except Exception as e:
            logger.error(f"保存流式响应消息失败: {e}", exc_info=True)

    yield f"data: [DONE]\n\n"


@router.get("/conversations", response_model=List[ConversationResponse])
async def list_conversations(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(
        select(
            Conversation,
            func.count(Message.id).label("message_count")
        )
        .outerjoin(Message)
        .where(Conversation.owner_id == current_user.id)
        .group_by(Conversation.id)
        .order_by(Conversation.updated_at.desc())
    )
    conversations = result.all()

    # 批量查询哪些会话有摘要
    conv_ids = [conv.id for conv, _ in conversations]
    summary_counts = {}
    if conv_ids:
        summary_result = await db.execute(
            select(ConversationSummary.conversation_id, func.count(ConversationSummary.id))
            .where(ConversationSummary.conversation_id.in_(conv_ids))
            .group_by(ConversationSummary.conversation_id)
        )
        summary_counts = {row[0]: row[1] for row in summary_result.all()}

    return [
        ConversationResponse(
            id=conv.id,
            title=conv.title,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
            message_count=count,
            has_summary=summary_counts.get(conv.id, 0) > 0,
            model_provider=conv.model_provider,
            model_name=conv.model_name
        )
        for conv, count in conversations
    ]


@router.get("/conversations/{conversation_id}", response_model=ConversationDetail)
async def get_conversation(conversation_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(select(Conversation).where(Conversation.id == conversation_id, Conversation.owner_id == current_user.id))
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")

    messages_result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
    )
    messages = messages_result.scalars().all()

    return ConversationDetail(
        id=conversation.id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=len(messages),
        model_provider=conversation.model_provider,
        model_name=conversation.model_name,
        messages=[
            {
                "id": msg.id,
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.created_at
            }
            for msg in messages
        ]
    )


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(select(Conversation).where(Conversation.id == conversation_id, Conversation.owner_id == current_user.id))
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")

    await db.delete(conversation)
    await db.commit()

    return {"message": "对话已删除"}


@router.patch("/conversations/{conversation_id}")
async def rename_conversation(conversation_id: str, request: RenameRequest, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(select(Conversation).where(Conversation.id == conversation_id, Conversation.owner_id == current_user.id))
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")

    new_title = request.title.strip()
    if not new_title:
        raise HTTPException(status_code=400, detail="对话名称不能为空")

    conversation.title = new_title
    await db.commit()

    msg_count_result = await db.execute(
        select(func.count(Message.id)).where(Message.conversation_id == conversation_id)
    )
    msg_count = msg_count_result.scalar() or 0

    return ConversationResponse(
        id=conversation.id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=msg_count,
        model_provider=conversation.model_provider,
        model_name=conversation.model_name
    )


@router.get("/token-usage")
async def get_token_usage(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from sqlalchemy import select, func
    from datetime import date

    result = await db.execute(
        select(TokenUsage)
        .where(TokenUsage.user_id == current_user.id)
        .order_by(TokenUsage.usage_date.desc())
    )
    records = result.scalars().all()

    daily_stats = {}
    for record in records:
        day_key = record.usage_date.strftime("%Y-%m-%d")
        if day_key not in daily_stats:
            daily_stats[day_key] = {
                "date": day_key,
                "models": {},
                "total_tokens": 0,
                "total_requests": 0,
            }
        
        model_name = record.model_name
        if model_name not in daily_stats[day_key]["models"]:
            daily_stats[day_key]["models"][model_name] = {
                "name": model_name,
                "input_tokens": 0,
                "output_tokens": 0,
                "total_tokens": 0,
                "requests": 0,
            }
        
        daily_stats[day_key]["models"][model_name]["input_tokens"] += record.input_tokens
        daily_stats[day_key]["models"][model_name]["output_tokens"] += record.output_tokens
        daily_stats[day_key]["models"][model_name]["total_tokens"] += record.total_tokens
        daily_stats[day_key]["models"][model_name]["requests"] += 1
        daily_stats[day_key]["total_tokens"] += record.total_tokens
        daily_stats[day_key]["total_requests"] += 1

    stats_list = list(daily_stats.values())
    stats_list.sort(key=lambda x: x["date"], reverse=True)

    return {"stats": stats_list}
