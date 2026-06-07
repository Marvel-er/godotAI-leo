from fastapi import FastAPI, Request, Response, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from collections import defaultdict
from starlette.middleware.base import BaseHTTPMiddleware
import logging
import time
import os
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.services.auth_service import get_current_admin_user

# Create avatars directory
AVATARS_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'avatars')
os.makedirs(AVATARS_DIR, exist_ok=True)
from app.models.database import init_db
from app.api import chat, knowledge, project, models, skills, search, snippets, export, onboarding, project_upload, auth, admin, invite, announcements, project_graph, feedback, admin_feedback, notifications
from app.core.errors import AppException, ErrorCode, create_error_response
from app.services.llm_service import llm_service
from app.services.memory_service import MemoryService
from app.services.context_engine import context_engine

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

# 全局记忆服务实例
memory_service = MemoryService(llm_service)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("正在初始化数据库...")
    await init_db()
    logger.info("应用启动完成")
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", "http://127.0.0.1:3000",
        "http://localhost:3001", "http://127.0.0.1:3001",
        "http://localhost:3002", "http://127.0.0.1:3002",
        "http://localhost:3003", "http://127.0.0.1:3003",
        # Vercel 域名（部署后替换为实际域名）
        "https://*.vercel.app",
        # 自定义域名（如果有）
        # "https://yourdomain.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Simple in-memory rate limiter
_rate_limit_store: dict = defaultdict(list)

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_requests: int = 60, window_seconds: int = 60):
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        # Stricter limits for auth endpoints
        self.auth_max_requests = 10
    
    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()
        
        # Determine rate limit based on path
        is_auth = '/auth/login' in request.url.path or '/auth/register' in request.url.path
        max_req = self.auth_max_requests if is_auth else self.max_requests
        
        # Clean old entries
        _rate_limit_store[client_ip] = [
            t for t in _rate_limit_store[client_ip] if now - t < self.window_seconds
        ]
        
        if len(_rate_limit_store[client_ip]) >= max_req:
            return JSONResponse(
                status_code=429,
                content={"detail": "请求过于频繁，请稍后再试"}
            )
        
        _rate_limit_store[client_ip].append(now)
        return await call_next(request)


app.add_middleware(RateLimitMiddleware, max_requests=60, window_seconds=60)


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response: Response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    # Content Security Policy
    csp = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data: blob: http: https:; "
        "font-src 'self' data:; "
        "connect-src 'self' http://localhost:* ws://localhost:*; "
        "frame-ancestors 'none'"
    )
    response.headers["Content-Security-Policy"] = csp
    # HSTS for production (only if HTTPS)
    if request.url.scheme == "https":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    """请求日志中间件"""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    logger.info(
        f"{request.method} {request.url.path} - {response.status_code} - {process_time:.3f}s"
    )
    
    return response


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    """处理应用程序自定义异常"""
    return JSONResponse(
        status_code=exc.status_code,
        content=create_error_response(
            error_code=exc.error_code,
            detail=exc.detail,
            extra=exc.extra
        )
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """处理未捕获的异常"""
    logger.error(f"未处理的异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content=create_error_response(
            error_code=ErrorCode.INTERNAL_ERROR,
            detail="服务器内部错误，请稍后重试"
        )
    )


app.include_router(chat.router, prefix="/api")
app.include_router(knowledge.router, prefix="/api")
app.include_router(project.router, prefix="/api")
app.include_router(models.router, prefix="/api")
app.include_router(skills.router, prefix="/api")
app.include_router(search.router, prefix="/api")
app.include_router(snippets.router, prefix="/api")
app.include_router(export.router, prefix="/api")
app.include_router(onboarding.router, prefix="/api")
app.include_router(project_upload.router, prefix="/api")
app.include_router(project_graph.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(admin.router, prefix="/api")
app.include_router(invite.router, prefix="/api")
app.include_router(announcements.router, prefix="/api")
app.include_router(feedback.router, prefix="/api")
app.include_router(admin_feedback.router, prefix="/api")
app.include_router(notifications.router, prefix="/api")

# Mount static files for avatars
app.mount("/uploads/avatars", StaticFiles(directory=os.path.join(os.path.dirname(__file__), '..', 'data', 'avatars')), name="avatars")


@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/api/cache/stats")
async def get_cache_stats(current_user = Depends(get_current_admin_user)):
    """获取缓存统计信息"""
    from app.services.knowledge_service import knowledge_service
    return {
        "knowledge_cache": knowledge_service.get_cache_stats()
    }


@app.post("/api/cache/clear")
async def clear_cache(current_user = Depends(get_current_admin_user)):
    """清除所有缓存"""
    from app.services.knowledge_service import knowledge_service
    knowledge_service.clear_cache()
    return {"message": "缓存已清除"}
