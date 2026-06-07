from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any

from app.models.schemas import KnowledgeSearchRequest, KnowledgeSearchResult
from app.services.knowledge_service import knowledge_service

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.post("/search", response_model=List[KnowledgeSearchResult])
async def search_knowledge(request: KnowledgeSearchRequest):
    results = await knowledge_service.search(request.query, request.top_k)
    return results


@router.get("/categories", response_model=List[str])
async def get_categories():
    return knowledge_service.get_all_categories()


@router.get("/category/{category}", response_model=List[Dict[str, Any]])
async def get_by_category(category: str):
    return await knowledge_service.get_by_category(category)


@router.get("/code-patterns", response_model=List[str])
async def get_code_patterns():
    from app.core.godot_knowledge import GDSCRIPT_PATTERNS
    return list(GDSCRIPT_PATTERNS.keys())


@router.get("/code-pattern/{pattern_name}")
async def get_code_pattern(pattern_name: str):
    from app.core.godot_knowledge import GDSCRIPT_PATTERNS
    if pattern_name not in GDSCRIPT_PATTERNS:
        raise HTTPException(status_code=404, detail="代码模式不存在")
    return {"name": pattern_name, "code": GDSCRIPT_PATTERNS[pattern_name]}
