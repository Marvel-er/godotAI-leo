"""公告管理API：管理员增删改查 + 公开接口"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.database import Announcement, User, get_db
from app.services.auth_service import get_current_admin_user
from app.models.schemas import (
    AnnouncementCreateRequest,
    AnnouncementUpdateRequest,
    AnnouncementResponse,
    AnnouncementListResponse,
)

router = APIRouter(prefix="/announcements", tags=["公告管理"])


def _to_response(a: Announcement, author_name: str | None = None) -> dict:
    return {
        "id": a.id,
        "title": a.title,
        "content": a.content,
        "is_active": a.is_active,
        "priority": a.priority,
        "created_by": a.author_id,
        "author_name": author_name,
        "created_at": a.created_at,
        "updated_at": a.updated_at,
    }


# ── 公开接口（无认证，必须在 /{id} 路由之前定义）──

@router.get("/public")
async def get_public_announcements(db: AsyncSession = Depends(get_db)):
    """获取已发布的公告（公开接口，无需认证）"""
    result = await db.execute(
        select(Announcement, User.username)
        .outerjoin(User, Announcement.author_id == User.id)
        .where(Announcement.is_active == True)
        .order_by(Announcement.created_at.desc())
        .limit(50)
    )
    rows = result.all()
    items = [_to_response(a, username) for a, username in rows]
    return {"items": items}


# ── 管理员接口（需要认证）──

@router.get("", response_model=AnnouncementListResponse)
async def list_announcements(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_active: bool | None = Query(None, description="按发布状态筛选"),
    priority: str | None = Query(None, description="按优先级筛选"),
    search: str | None = Query(None, description="搜索标题"),
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """管理员查询公告列表"""
    query = select(Announcement, User.username).outerjoin(User, Announcement.author_id == User.id)

    if is_active is not None:
        query = query.where(Announcement.is_active == is_active)
    if priority:
        query = query.where(Announcement.priority == priority)
    if search:
        query = query.where(Announcement.title.contains(search))

    count_sub = query.subquery()
    count_result = await db.execute(select(func.count()).select_from(count_sub))
    total = count_result.scalar()

    query = query.order_by(Announcement.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    rows = result.all()

    items = [_to_response(a, username) for a, username in rows]
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.post("", response_model=AnnouncementResponse)
async def create_announcement(
    req: AnnouncementCreateRequest,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """管理员创建公告"""
    announcement = Announcement(
        title=req.title,
        content=req.content,
        is_active=req.is_active,
        priority=req.priority,
        author_id=current_user.id,
    )
    db.add(announcement)
    await db.commit()
    await db.refresh(announcement)
    return _to_response(announcement, current_user.username)


@router.put("/{announcement_id}", response_model=AnnouncementResponse)
async def update_announcement(
    announcement_id: str,
    req: AnnouncementUpdateRequest,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """管理员更新公告"""
    result = await db.execute(select(Announcement).where(Announcement.id == announcement_id))
    announcement = result.scalar_one_or_none()
    if not announcement:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="公告不存在")

    if req.title is not None:
        announcement.title = req.title
    if req.content is not None:
        announcement.content = req.content
    if req.is_active is not None:
        announcement.is_active = req.is_active
    if req.priority is not None:
        announcement.priority = req.priority

    await db.commit()
    await db.refresh(announcement)

    author_name = None
    if announcement.author_id:
        author_result = await db.execute(select(User.username).where(User.id == announcement.author_id))
        author_name = author_result.scalar_one_or_none()

    return _to_response(announcement, author_name)


@router.delete("/{announcement_id}")
async def delete_announcement(
    announcement_id: str,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """管理员删除公告"""
    result = await db.execute(select(Announcement).where(Announcement.id == announcement_id))
    announcement = result.scalar_one_or_none()
    if not announcement:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="公告不存在")

    await db.delete(announcement)
    await db.commit()
    return {"message": "公告已删除"}
