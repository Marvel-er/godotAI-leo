from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.services.search_service import search_engine

router = APIRouter(prefix="/search", tags=["search"])


class SearchRequest(BaseModel):
    query: str
    force_search: bool = False


class SearchResponse(BaseModel):
    need_search: bool
    intent: str
    keywords: list = []
    results_count: int = 0
    results: list = []
    formatted_output: str = ""
    message: str = ""


@router.post("/", response_model=SearchResponse)
async def search(request: SearchRequest):
    """执行智能搜索"""
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="搜索查询不能为空")
    
    try:
        result = await search_engine.search(request.query, request.force_search)
        return SearchResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail="搜索失败，请稍后重试")


@router.post("/analyze")
async def analyze_intent(request: SearchRequest):
    """分析用户意图"""
    from app.services.search_service import IntentAnalyzer
    analyzer = IntentAnalyzer()
    query = analyzer.analyze_intent(request.query)
    
    return {
        "query": request.query,
        "intent": query.intent,
        "keywords": query.keywords,
        "is_knowledge_base_sufficient": query.is_knowledge_base_sufficient,
        "recommendation": "搜索" if not query.is_knowledge_base_sufficient else "内置知识库"
    }
