"""
增强功能测试
测试知识库懒加载、缓存、错误处理、代码片段管理、对话导出、新手引导等功能
"""
import pytest
import pytest_asyncio
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from app.core.errors import (
    AppException, ErrorCode, ERROR_MESSAGES, ERROR_STATUS_CODES,
    create_error_response, handle_model_error, handle_knowledge_error
)
from app.models.schemas import (
    CodeSnippetCreate, CodeSnippetUpdate, CodeSnippetResponse,
    ExportFormat, ExportRequest, ExportResponse
)


class TestErrorCode:
    """测试错误代码"""

    def test_error_codes_exist(self):
        """测试错误代码存在"""
        assert ErrorCode.UNKNOWN_ERROR == "UNKNOWN_ERROR"
        assert ErrorCode.INTERNAL_ERROR == "INTERNAL_ERROR"
        assert ErrorCode.MODEL_NOT_FOUND == "MODEL_NOT_FOUND"
        assert ErrorCode.SNIPPET_NOT_FOUND == "SNIPPET_NOT_FOUND"
        assert ErrorCode.EXPORT_FAILED == "EXPORT_FAILED"

    def test_error_messages_complete(self):
        """测试错误消息完整性"""
        for code in [
            ErrorCode.UNKNOWN_ERROR,
            ErrorCode.INTERNAL_ERROR,
            ErrorCode.MODEL_NOT_FOUND,
            ErrorCode.MODEL_CONNECTION_FAILED,
            ErrorCode.SNIPPET_NOT_FOUND,
            ErrorCode.EXPORT_FAILED
        ]:
            assert code in ERROR_MESSAGES
            assert len(ERROR_MESSAGES[code]) > 0

    def test_error_status_codes_complete(self):
        """测试错误状态码完整性"""
        for code in [
            ErrorCode.UNKNOWN_ERROR,
            ErrorCode.NOT_FOUND,
            ErrorCode.VALIDATION_ERROR,
            ErrorCode.MODEL_TIMEOUT
        ]:
            assert code in ERROR_STATUS_CODES
            assert 100 <= ERROR_STATUS_CODES[code] <= 599


class TestAppException:
    """测试应用程序异常"""

    def test_create_exception(self):
        """测试创建异常"""
        exc = AppException(ErrorCode.NOT_FOUND, detail="资源不存在")
        assert exc.error_code == ErrorCode.NOT_FOUND
        assert exc.detail == "资源不存在"
        assert exc.status_code == 404

    def test_exception_with_default_message(self):
        """测试使用默认消息创建异常"""
        exc = AppException(ErrorCode.MODEL_NOT_FOUND)
        assert exc.user_message == ERROR_MESSAGES[ErrorCode.MODEL_NOT_FOUND]
        assert exc.status_code == 404

    def test_exception_with_extra(self):
        """测试带额外信息的异常"""
        extra = {"model": "gpt-4", "provider": "openai"}
        exc = AppException(ErrorCode.MODEL_TIMEOUT, extra=extra)
        assert exc.extra == extra

    def test_exception_inheritance(self):
        """测试异常继承关系"""
        exc = AppException(ErrorCode.INTERNAL_ERROR)
        assert isinstance(exc, Exception)


class TestCreateErrorResponse:
    """测试创建错误响应"""

    def test_create_error_response(self):
        """测试创建错误响应"""
        response = create_error_response(ErrorCode.NOT_FOUND, detail="资源不存在")
        assert "error" in response
        assert response["error"]["code"] == ErrorCode.NOT_FOUND
        assert response["error"]["message"] == "资源不存在"

    def test_create_error_response_with_extra(self):
        """测试带额外信息的错误响应"""
        extra = {"field": "test"}
        response = create_error_response(ErrorCode.VALIDATION_ERROR, extra=extra)
        assert response["error"]["extra"] == extra


class TestHandleModelError:
    """测试模型错误处理"""

    def test_handle_timeout_error(self):
        """测试超时错误处理"""
        error = Exception("Request timeout occurred")
        exc = handle_model_error(error, "openai")
        assert exc.error_code == ErrorCode.MODEL_TIMEOUT
        assert "openai" in exc.detail

    def test_handle_connection_error(self):
        """测试连接错误处理"""
        error = Exception("Connection refused")
        exc = handle_model_error(error, "deepseek")
        assert exc.error_code == ErrorCode.MODEL_CONNECTION_FAILED
        assert "deepseek" in exc.detail

    def test_handle_unauthorized_error(self):
        """测试认证错误处理"""
        error = Exception("401 Unauthorized")
        exc = handle_model_error(error, "openai")
        assert exc.error_code == ErrorCode.INVALID_CREDENTIALS

    def test_handle_rate_limit_error(self):
        """测试速率限制错误处理"""
        error = Exception("429 Too Many Requests")
        exc = handle_model_error(error, "openai")
        assert exc.error_code == ErrorCode.RATE_LIMIT_EXCEEDED

    def test_handle_generic_error(self):
        """测试通用错误处理"""
        error = Exception("Something went wrong")
        exc = handle_model_error(error, "openai")
        assert exc.error_code == ErrorCode.MODEL_INVALID_RESPONSE


class TestCodeSnippetSchemas:
    """测试代码片段Schema"""

    def test_create_snippet(self):
        """测试创建代码片段Schema"""
        snippet = CodeSnippetCreate(
            title="移动角色",
            code="func move_character(direction):",
            language="gdscript",
            category="movement",
            tags=["character", "movement"]
        )
        assert snippet.title == "移动角色"
        assert snippet.language == "gdscript"
        assert len(snippet.tags) == 2

    def test_create_snippet_validation(self):
        """测试代码片段验证"""
        with pytest.raises(Exception):
            CodeSnippetCreate(title="", code="test")

    def test_update_snippet(self):
        """测试更新代码片段Schema"""
        update = CodeSnippetUpdate(
            title="新标题",
            tags=["new_tag"]
        )
        assert update.title == "新标题"
        assert update.tags == ["new_tag"]
        assert update.code is None

    def test_snippet_response(self):
        """测试代码片段响应Schema"""
        response = CodeSnippetResponse(
            id="123",
            title="测试",
            code="print('hello')",
            language="python",
            category="test",
            is_favorite=False,
            usage_count=0,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        assert response.id == "123"
        assert response.language == "python"


class TestExportSchemas:
    """测试导出Schema"""

    def test_export_format_enum(self):
        """测试导出格式枚举"""
        assert ExportFormat.TEXT == "text"
        assert ExportFormat.JSON == "json"
        assert ExportFormat.MARKDOWN == "markdown"
        assert ExportFormat.HTML == "html"

    def test_export_request(self):
        """测试导出请求Schema"""
        request = ExportRequest(
            conversation_id="123",
            format=ExportFormat.MARKDOWN,
            include_metadata=True,
            include_timestamps=True
        )
        assert request.conversation_id == "123"
        assert request.format == ExportFormat.MARKDOWN

    def test_export_response(self):
        """测试导出响应Schema"""
        response = ExportResponse(
            format="markdown",
            filename="test.md",
            content="# Test",
            content_type="text/markdown",
            size=100
        )
        assert response.format == "markdown"
        assert response.filename == "test.md"


class TestKnowledgeServiceCache:
    """测试知识库服务缓存"""

    @pytest.mark.asyncio
    async def test_cache_stats(self):
        """测试缓存统计"""
        from app.services.knowledge_service import KnowledgeService
        service = KnowledgeService()
        stats = service.get_cache_stats()
        assert "search_cache_size" in stats
        assert "search_cache_maxsize" in stats
        assert "context_cache_size" in stats
        assert "cache_ttl" in stats

    @pytest.mark.asyncio
    async def test_clear_cache(self):
        """测试清除缓存"""
        from app.services.knowledge_service import KnowledgeService
        service = KnowledgeService()
        service.clear_cache()
        stats = service.get_cache_stats()
        assert stats["search_cache_size"] == 0
        assert stats["context_cache_size"] == 0


class TestOnboardingSteps:
    """测试新手引导步骤"""

    def test_onboarding_steps_exist(self):
        """测试引导步骤存在"""
        from app.api.onboarding import ONBOARDING_STEPS
        assert len(ONBOARDING_STEPS) > 0

    def test_onboarding_steps_structure(self):
        """测试引导步骤结构"""
        from app.api.onboarding import ONBOARDING_STEPS
        for step in ONBOARDING_STEPS:
            assert "id" in step
            assert "title" in step
            assert "description" in step
            assert "order" in step
            assert "category" in step

    def test_onboarding_steps_order(self):
        """测试引导步骤顺序"""
        from app.api.onboarding import ONBOARDING_STEPS
        orders = [step["order"] for step in ONBOARDING_STEPS]
        assert orders == sorted(orders)

    def test_onboarding_steps_unique_ids(self):
        """测试引导步骤ID唯一性"""
        from app.api.onboarding import ONBOARDING_STEPS
        ids = [step["id"] for step in ONBOARDING_STEPS]
        assert len(ids) == len(set(ids))


class TestDatabaseModels:
    """测试数据库模型"""

    def test_code_snippet_model(self):
        """测试代码片段模型"""
        from app.models.database import CodeSnippet
        snippet = CodeSnippet(
            id="test-id",
            title="测试代码",
            code="print('hello')",
            language="python",
            category="test",
            is_favorite=False,
            usage_count=0
        )
        assert snippet.id == "test-id"
        assert snippet.title == "测试代码"
        assert snippet.language == "python"
        assert snippet.is_favorite == False
        assert snippet.usage_count == 0


class TestEdgeCases:
    """测试边界情况"""

    def test_empty_error_message(self):
        """测试空错误消息"""
        exc = AppException(ErrorCode.UNKNOWN_ERROR)
        assert len(exc.user_message) > 0

    def test_long_error_detail(self):
        """测试长错误详情"""
        long_detail = "x" * 1000
        exc = AppException(ErrorCode.INTERNAL_ERROR, detail=long_detail)
        assert exc.detail == long_detail

    def test_special_characters_in_error(self):
        """测试特殊字符错误"""
        detail = "错误：<script>alert('test')</script>"
        exc = AppException(ErrorCode.VALIDATION_ERROR, detail=detail)
        assert exc.detail == detail

    def test_export_format_case_sensitive(self):
        """测试导出格式大小写敏感"""
        assert ExportFormat.TEXT == "text"
        assert ExportFormat.TEXT != "TEXT"

    def test_snippet_tags_empty_list(self):
        """测试空标签列表"""
        snippet = CodeSnippetCreate(
            title="测试",
            code="test",
            tags=[]
        )
        assert snippet.tags == []

    def test_snippet_tags_none(self):
        """测试None标签"""
        snippet = CodeSnippetCreate(
            title="测试",
            code="test",
            tags=None
        )
        assert snippet.tags is None


class TestIntegration:
    """集成测试"""

    @pytest.mark.asyncio
    async def test_error_response_format(self):
        """测试错误响应格式"""
        response = create_error_response(
            ErrorCode.NOT_FOUND,
            detail="测试资源不存在",
            extra={"resource_id": "123"}
        )
        
        assert "error" in response
        error = response["error"]
        assert error["code"] == ErrorCode.NOT_FOUND
        assert error["message"] == "测试资源不存在"
        assert error["extra"]["resource_id"] == "123"

    @pytest.mark.asyncio
    async def test_model_error_chain(self):
        """测试模型错误链"""
        original_error = Exception("Connection timeout")
        app_error = handle_model_error(original_error, "openai")
        
        assert isinstance(app_error, AppException)
        assert app_error.error_code == ErrorCode.MODEL_TIMEOUT
        assert "openai" in app_error.detail

    def test_all_error_codes_have_messages(self):
        """测试所有错误代码都有消息"""
        error_codes = [
            ErrorCode.UNKNOWN_ERROR,
            ErrorCode.INTERNAL_ERROR,
            ErrorCode.VALIDATION_ERROR,
            ErrorCode.UNAUTHORIZED,
            ErrorCode.FORBIDDEN,
            ErrorCode.NOT_FOUND,
            ErrorCode.ALREADY_EXISTS,
            ErrorCode.RATE_LIMIT_EXCEEDED,
            ErrorCode.MODEL_NOT_FOUND,
            ErrorCode.MODEL_CONNECTION_FAILED,
            ErrorCode.MODEL_TIMEOUT,
            ErrorCode.SNIPPET_NOT_FOUND,
            ErrorCode.EXPORT_FAILED
        ]
        
        for code in error_codes:
            assert code in ERROR_MESSAGES, f"Missing message for {code}"
            assert code in ERROR_STATUS_CODES, f"Missing status code for {code}"
