"""
代码片段管理API
提供代码片段的CRUD操作、分类、标签、收藏等功能
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_
from typing import List, Optional
import uuid
import logging

from app.models.database import get_db, CodeSnippet, User
from app.models.schemas import (
    CodeSnippetCreate, CodeSnippetUpdate, 
    CodeSnippetResponse, CodeSnippetListResponse
)
from app.core.errors import AppException, ErrorCode
from app.services.auth_service import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/snippets", tags=["snippets"])


@router.post("", response_model=CodeSnippetResponse)
async def create_snippet(
    snippet: CodeSnippetCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建代码片段"""
    db_snippet = CodeSnippet(
        id=str(uuid.uuid4()),
        owner_id=current_user.id,
        title=snippet.title,
        description=snippet.description,
        code=snippet.code,
        language=snippet.language,
        category=snippet.category,
        tags={"tags": snippet.tags} if snippet.tags else None,
        is_favorite=snippet.is_favorite
    )
    
    db.add(db_snippet)
    await db.commit()
    await db.refresh(db_snippet)
    
    return _to_response(db_snippet)


@router.get("", response_model=CodeSnippetListResponse)
async def list_snippets(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    language: Optional[str] = Query(None, description="按语言筛选"),
    category: Optional[str] = Query(None, description="按分类筛选"),
    tag: Optional[str] = Query(None, description="按标签筛选"),
    favorite_only: bool = Query(False, description="仅收藏"),
    current_user: User = Depends(get_current_user),
    search: Optional[str] = Query(None, description="搜索关键词"),
    db: AsyncSession = Depends(get_db)
):
    """获取代码片段列表"""
    query = select(CodeSnippet).where(CodeSnippet.owner_id == current_user.id)
    count_query = select(func.count(CodeSnippet.id)).where(CodeSnippet.owner_id == current_user.id)
    
    # 应用筛选条件
    if language:
        query = query.where(CodeSnippet.language == language)
        count_query = count_query.where(CodeSnippet.language == language)
    
    if category:
        query = query.where(CodeSnippet.category == category)
        count_query = count_query.where(CodeSnippet.category == category)
    
    if favorite_only:
        query = query.where(CodeSnippet.is_favorite == True)
        count_query = count_query.where(CodeSnippet.is_favorite == True)
    
    if search:
        search_filter = or_(
            CodeSnippet.title.ilike(f"%{search}%"),
            CodeSnippet.description.ilike(f"%{search}%"),
            CodeSnippet.code.ilike(f"%{search}%")
        )
        query = query.where(search_filter)
        count_query = count_query.where(search_filter)
    
    # 获取总数
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # 分页查询
    offset = (page - 1) * page_size
    query = query.order_by(CodeSnippet.updated_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    snippets = result.scalars().all()
    
    # 如果按标签筛选，需要在内存中过滤
    if tag:
        snippets = [
            s for s in snippets 
            if s.tags and tag in s.tags.get("tags", [])
        ]
    
    return CodeSnippetListResponse(
        snippets=[_to_response(s) for s in snippets],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/categories", response_model=List[str])
async def get_categories(db: AsyncSession = Depends(get_db)):
    """获取所有分类"""
    result = await db.execute(
        select(CodeSnippet.category).distinct()
    )
    categories = [row[0] for row in result.all()]
    return sorted(categories)


@router.get("/languages", response_model=List[str])
async def get_languages(db: AsyncSession = Depends(get_db)):
    """获取所有编程语言"""
    result = await db.execute(
        select(CodeSnippet.language).distinct()
    )
    languages = [row[0] for row in result.all()]
    return sorted(languages)


@router.get("/tags", response_model=List[str])
async def get_tags(db: AsyncSession = Depends(get_db)):
    """获取所有标签"""
    result = await db.execute(select(CodeSnippet))
    snippets = result.scalars().all()
    
    all_tags = set()
    for snippet in snippets:
        if snippet.tags:
            all_tags.update(snippet.tags.get("tags", []))
    
    return sorted(list(all_tags))


@router.get("/{snippet_id}", response_model=CodeSnippetResponse)
async def get_snippet(
    snippet_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取单个代码片段"""
    result = await db.execute(
        select(CodeSnippet).where(CodeSnippet.id == snippet_id, CodeSnippet.owner_id == current_user.id)
    )
    snippet = result.scalar_one_or_none()
    
    if not snippet:
        raise AppException(
            ErrorCode.SNIPPET_NOT_FOUND,
            detail=f"代码片段 {snippet_id} 不存在"
        )
    
    return _to_response(snippet)


@router.put("/{snippet_id}", response_model=CodeSnippetResponse)
async def update_snippet(
    snippet_id: str,
    update: CodeSnippetUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新代码片段"""
    result = await db.execute(
        select(CodeSnippet).where(CodeSnippet.id == snippet_id, CodeSnippet.owner_id == current_user.id)
    )
    snippet = result.scalar_one_or_none()
    
    if not snippet:
        raise AppException(
            ErrorCode.SNIPPET_NOT_FOUND,
            detail=f"代码片段 {snippet_id} 不存在"
        )
    
    # 更新字段
    if update.title is not None:
        snippet.title = update.title
    if update.description is not None:
        snippet.description = update.description
    if update.code is not None:
        snippet.code = update.code
    if update.language is not None:
        snippet.language = update.language
    if update.category is not None:
        snippet.category = update.category
    if update.tags is not None:
        snippet.tags = {"tags": update.tags}
    if update.is_favorite is not None:
        snippet.is_favorite = update.is_favorite
    
    await db.commit()
    await db.refresh(snippet)
    
    return _to_response(snippet)


@router.delete("/{snippet_id}")
async def delete_snippet(
    snippet_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除代码片段"""
    result = await db.execute(
        select(CodeSnippet).where(CodeSnippet.id == snippet_id, CodeSnippet.owner_id == current_user.id)
    )
    snippet = result.scalar_one_or_none()
    
    if not snippet:
        raise AppException(
            ErrorCode.SNIPPET_NOT_FOUND,
            detail=f"代码片段 {snippet_id} 不存在"
        )
    
    await db.delete(snippet)
    await db.commit()
    
    return {"message": "代码片段已删除"}


@router.post("/{snippet_id}/use")
async def use_snippet(
    snippet_id: str,
    db: AsyncSession = Depends(get_db)
):
    """使用代码片段（增加使用次数）"""
    result = await db.execute(
        select(CodeSnippet).where(CodeSnippet.id == snippet_id)
    )
    snippet = result.scalar_one_or_none()
    
    if not snippet:
        raise AppException(
            ErrorCode.SNIPPET_NOT_FOUND,
            detail=f"代码片段 {snippet_id} 不存在"
        )
    
    snippet.usage_count += 1
    await db.commit()
    
    return {"message": "使用次数已更新", "usage_count": snippet.usage_count}


@router.post("/{snippet_id}/favorite")
async def toggle_favorite(
    snippet_id: str,
    db: AsyncSession = Depends(get_db)
):
    """切换收藏状态"""
    result = await db.execute(
        select(CodeSnippet).where(CodeSnippet.id == snippet_id)
    )
    snippet = result.scalar_one_or_none()
    
    if not snippet:
        raise AppException(
            ErrorCode.SNIPPET_NOT_FOUND,
            detail=f"代码片段 {snippet_id} 不存在"
        )
    
    snippet.is_favorite = not snippet.is_favorite
    await db.commit()
    
    return {
        "message": "收藏状态已更新",
        "is_favorite": snippet.is_favorite
    }


def _to_response(snippet: CodeSnippet) -> CodeSnippetResponse:
    """转换为响应模型"""
    return CodeSnippetResponse(
        id=snippet.id,
        title=snippet.title,
        description=snippet.description,
        code=snippet.code,
        language=snippet.language,
        category=snippet.category,
        tags=snippet.tags.get("tags", []) if snippet.tags else None,
        is_favorite=snippet.is_favorite,
        usage_count=snippet.usage_count,
        owner_id=snippet.owner_id,
        created_at=snippet.created_at,
        updated_at=snippet.updated_at
    )
