"""
Godot项目上传API
处理项目文件上传、解析、查询和项目问答
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from pydantic import BaseModel, Field
from typing import List, Optional
import json
import uuid
import logging

from app.models.database import get_db, User, ProjectChatHistory, GodotProject
from app.services.project_service import project_service
from app.services.llm_service import llm_service
from app.services.knowledge_service import knowledge_service
from app.services.skill_matcher import skill_matcher
from app.core.errors import AppException, ErrorCode
from app.services.auth_service import get_current_user
from app.api.invite import check_membership_valid
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("/upload")
async def upload_project(
    file: UploadFile = File(..., description="Godot项目ZIP文件"),
    project_name: Optional[str] = Form(None, description="项目名称"),
    description: Optional[str] = Form(None, description="项目描述"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """上传Godot项目"""
    # 检查会员资格
    if current_user.role != "admin":
        has_membership = await check_membership_valid(current_user.id, db)
        if not has_membership:
            raise HTTPException(
                status_code=403,
                detail="导入Godot项目功能仅对会员用户开放，请先激活会员。"
            )
    
    content = await file.read()
    
    result = await project_service.upload_project(
        db=db,
        file_content=content,
        filename=file.filename,
        project_name=project_name,
        description=description,
        owner_id=current_user.id
    )
    
    return {
        "message": "项目上传成功",
        "project": result
    }


@router.get("")
async def list_projects(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """列出当前用户的所有项目"""
    projects = await project_service.list_projects(db, owner_id=current_user.id)
    return {"projects": projects}


@router.get("/{project_id}")
async def get_project(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取项目详情"""
    project = await project_service.get_project(db, project_id)
    if project.get("owner_id") and project["owner_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问该项目")
    return project


@router.delete("/{project_id}")
async def delete_project(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除项目"""
    project = await project_service.get_project(db, project_id)
    if project.get("owner_id") and project["owner_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="无权删除该项目")
    await project_service.delete_project(db, project_id)
    return {"message": "项目已删除"}


@router.get("/{project_id}/scenes")
async def get_project_scenes(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取项目场景列表"""
    project = await project_service.get_project(db, project_id)
    if project.get("owner_id") and project["owner_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问该项目")
    scenes = await project_service.get_project_scenes(db, project_id)
    return {"scenes": scenes}


@router.get("/{project_id}/scripts")
async def get_project_scripts(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取项目脚本列表"""
    project = await project_service.get_project(db, project_id)
    if project.get("owner_id") and project["owner_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问该项目")
    scripts = await project_service.get_project_scripts(db, project_id)
    return {"scripts": scripts}


@router.get("/{project_id}/search")
async def search_in_project(
    project_id: str,
    query: str,
    search_type: str = "all",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """在项目中搜索"""
    project = await project_service.get_project(db, project_id)
    if project.get("owner_id") and project["owner_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问该项目")
    results = await project_service.search_in_project(db, project_id, query, search_type)
    return results


@router.get("/{project_id}/context")
async def get_project_context(
    project_id: str,
    question: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取项目上下文用于问答"""
    project = await project_service.get_project(db, project_id)
    if project.get("owner_id") and project["owner_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问该项目")
    context = await project_service.get_project_context_for_question(db, project_id, question)
    return {"context": context}


class ChatHistoryMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ProjectChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000, description="用户问题")
    history: Optional[List[ChatHistoryMessage]] = None
    model_provider: Optional[str] = None
    model_name: Optional[str] = None
    model_id: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    api_base: Optional[str] = None


# 项目上下文最大字符数（防止超出模型 token 限制）
MAX_CONTEXT_CHARS = 24000


@router.post("/{project_id}/chat")
async def project_chat(
    project_id: str,
    request: ProjectChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """基于项目上下文的智能问答（流式输出）"""
    # 检查会员资格
    if current_user.role != "admin":
        has_membership = await check_membership_valid(current_user.id, db)
        if not has_membership:
            raise HTTPException(
                status_code=403,
                detail="项目问答功能仅对会员用户开放，请先激活会员。"
            )
    
    # 验证项目存在
    try:
        project_info = await project_service.get_project(db, project_id)
    except Exception:
        raise HTTPException(status_code=404, detail="项目不存在")

    # 获取项目上下文
    project_context = await project_service.get_project_context_for_question(
        db, project_id, request.message
    )

    # 截断上下文防止超出 token 限制
    if len(project_context) > MAX_CONTEXT_CHARS:
        project_context = project_context[:MAX_CONTEXT_CHARS] + "\n\n... (项目信息过长，已截断)"

    # ====== 智能融合：项目上下文 + Godot技能 + 知识库 ======

    # 1. 技能匹配（关键词匹配相关 Godot 技能）
    from app.api.skills import SYSTEM_SKILLS
    matched_skills = skill_matcher.match_skills(
        user_message=request.message,
        available_skills=SYSTEM_SKILLS,
        max_matches=2,
        min_score=0.3
    )

    # 2. 知识库检索（ChromaDB 向量搜索通用 Godot 知识）- 限时3秒，超时跳过
    knowledge_context = ""
    try:
        import asyncio
        knowledge_context = await asyncio.wait_for(
            knowledge_service.get_relevant_context(
                request.message, max_tokens=3000
            ),
            timeout=3.0
        )
    except asyncio.TimeoutError:
        logger.info("知识库检索超时（3s），跳过以加快响应")
    except Exception as e:
        logger.warning(f"知识库检索失败（不影响问答）: {e}")

    # 3. 构建融合系统提示
    system_prompt_parts = [f"""你是一个专业的Godot游戏开发助手。你正在分析用户导入的Godot项目「{project_info['name']}」。

## 用户项目信息（优先使用）

{project_context}

## 回答策略

请根据问题类型采用不同的回答策略：

**项目相关问题**（代码审查、架构分析、错误检测、功能改进）：
- 优先引用项目中的具体文件、场景、脚本名称和代码
- 基于项目实际代码结构给出针对性建议
- 提供可直接在项目中使用的 GDScript 代码示例

**通用Godot问题**（引擎功能、API用法、最佳实践、设计模式）：
- 结合项目实际场景解释通用概念
- 说明如何将通用方案应用到用户的具体项目中
- 引用项目中的相关代码作为示例

**混合问题**（需要同时了解项目和引擎知识）：
- 先分析项目中的相关实现
- 再补充Godot引擎的通用知识和最佳实践
- 给出具体的改进建议和代码方案"""]

    # 注入技能指令
    if matched_skills:
        skill_parts = []
        for match in matched_skills:
            skill_parts.append(
                f"### 已激活技能：{match.skill_name}（相关度：{match.relevance_score:.0%}）\n"
                f"技能描述：{match.skill_description}\n"
                f"技能指令：\n{match.instructions}"
            )
        system_prompt_parts.append(
            "## 自动匹配的专业技能（参考使用）\n" + "\n\n".join(skill_parts)
        )

    # 注入知识库参考
    if knowledge_context:
        system_prompt_parts.append(
            f"## Godot知识库参考（当项目信息不足时补充使用）\n{knowledge_context}"
        )

    # 通用回答规范
    system_prompt_parts.append("""## 回答规范
1. 使用Markdown格式，代码块使用gdscript语言标记
2. 引用项目文件时使用 `文件路径` 格式
3. 提供代码修改建议时，说明修改位置和原因
4. 涉及Godot 4.x与3.x差异时主动标注
5. 不确定的内容标注"建议验证"

## 内容完整性要求（必须遵守）
- 你有足够的token预算（8192 tokens），请充分利用给出完整、详细的回答
- 根据问题复杂度自适应调整：简单问题直接回答，复杂问题分步骤详细说明
- 代码示例必须完整可运行，包含必要的注释说明
- 禁止在回答末尾添加"回答可能不完整""如需更详细请追问"等敷衍性提示
- 如果回答内容较长，确保每个段落都有完整的逻辑闭环""")

    project_system_prompt = "\n\n".join(system_prompt_parts)

    async def generate():
        try:
            # 保存用户消息到数据库
            user_msg = ProjectChatHistory(
                id=str(uuid.uuid4()),
                project_id=project_id,
                owner_id=current_user.id,
                role="user",
                content=request.message,
                model_name=request.model_name
            )
            db.add(user_msg)
            await db.commit()

            # 构建完整消息列表：系统提示 + 历史对话 + 当前消息
            messages_list = [{"role": "system", "content": project_system_prompt}]

            # 添加历史对话（最多保留最近20条）
            if request.history:
                for hist_msg in request.history[-20:]:
                    if hist_msg.role in ("user", "assistant"):
                        messages_list.append({"role": hist_msg.role, "content": hist_msg.content})

            # 添加当前用户消息
            messages_list.append({"role": "user", "content": request.message})

            full_response = ""
            async for chunk in llm_service.chat(
                messages=messages_list,
                user_id=current_user.id,
                provider_name=request.model_provider,
                model_id=request.model_id,
                temperature=request.temperature or 0.7,
                max_tokens=max(request.max_tokens or 0, settings.PROJECT_QA_MAX_TOKENS),
                stream=True
            ):
                full_response += chunk
                yield f"data: {json.dumps({'content': chunk})}\n\n"

            # 保存助手回复到数据库
            if full_response:
                assistant_msg = ProjectChatHistory(
                    id=str(uuid.uuid4()),
                    project_id=project_id,
                    owner_id=current_user.id,
                    role="assistant",
                    content=full_response,
                    model_name=request.model_name
                )
                db.add(assistant_msg)
                await db.commit()

            # 检测是否被截断（仅记录日志，不向用户展示截断提示）
            if full_response:
                last_char = full_response.rstrip()[-1] if full_response.strip() else ''
                if last_char and last_char not in '.。!！?？\n）】}」》>':
                    logger.warning(f"项目问答响应可能被截断，最后字符: {repr(last_char)}")

            yield f"data: {json.dumps({'done': True})}\n\n"
        except Exception as e:
            logger.error(f"项目问答异常: {e}", exc_info=True)
            yield f"data: {json.dumps({'error': '处理失败，请稍后重试'})}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@router.get("/{project_id}/chat/history")
async def get_project_chat_history(
    project_id: str,
    limit: int = Query(100, ge=1, le=500, description="返回条数"),
    offset: int = Query(0, ge=0, description="偏移量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取项目问答历史记录"""
    # 验证项目存在
    try:
        await project_service.get_project(db, project_id)
    except Exception:
        raise HTTPException(status_code=404, detail="项目不存在")

    query = select(ProjectChatHistory).where(
        ProjectChatHistory.project_id == project_id,
        ProjectChatHistory.owner_id == current_user.id
    )

    if search:
        query = query.where(ProjectChatHistory.content.contains(search))

    # 按时间正序排列（旧消息在前，新消息在后）
    query = query.order_by(ProjectChatHistory.created_at)

    # 获取总数
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # 分页
    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    messages = result.scalars().all()

    return {
        "total": total,
        "offset": offset,
        "limit": limit,
        "messages": [
            {
                "id": msg.id,
                "role": msg.role,
                "content": msg.content,
                "model_name": msg.model_name,
                "created_at": msg.created_at.isoformat() if msg.created_at else None
            }
            for msg in messages
        ]
    }


@router.delete("/{project_id}/chat/history")
async def clear_project_chat_history(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """清空项目问答历史记录"""
    try:
        await project_service.get_project(db, project_id)
    except Exception:
        raise HTTPException(status_code=404, detail="项目不存在")

    result = await db.execute(
        select(ProjectChatHistory).where(
            ProjectChatHistory.project_id == project_id,
            ProjectChatHistory.owner_id == current_user.id
        )
    )
    messages = result.scalars().all()
    count = len(messages)
    for msg in messages:
        await db.delete(msg)
    await db.commit()

    return {"message": f"已清空 {count} 条历史记录", "deleted": count}
