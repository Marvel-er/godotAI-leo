"""
错误处理增强模块
提供用户友好的错误消息和统一的错误处理机制
"""
from typing import Optional, Dict, Any
from fastapi import HTTPException, status
import logging

logger = logging.getLogger(__name__)


class ErrorCode:
    """错误代码常量"""
    # 通用错误
    UNKNOWN_ERROR = "UNKNOWN_ERROR"
    INTERNAL_ERROR = "INTERNAL_ERROR"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    
    # 认证错误
    UNAUTHORIZED = "UNAUTHORIZED"
    FORBIDDEN = "FORBIDDEN"
    TOKEN_EXPIRED = "TOKEN_EXPIRED"
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"
    
    # 资源错误
    NOT_FOUND = "NOT_FOUND"
    ALREADY_EXISTS = "ALREADY_EXISTS"
    CONFLICT = "CONFLICT"
    
    # 限制错误
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"
    QUOTA_EXCEEDED = "QUOTA_EXCEEDED"
    
    # 模型错误
    MODEL_NOT_FOUND = "MODEL_NOT_FOUND"
    MODEL_CONNECTION_FAILED = "MODEL_CONNECTION_FAILED"
    MODEL_TIMEOUT = "MODEL_TIMEOUT"
    MODEL_INVALID_RESPONSE = "MODEL_INVALID_RESPONSE"
    
    # 知识库错误
    KNOWLEDGE_BASE_ERROR = "KNOWLEDGE_BASE_ERROR"
    KNOWLEDGE_SEARCH_FAILED = "KNOWLEDGE_SEARCH_FAILED"
    
    # 对话错误
    CONVERSATION_NOT_FOUND = "CONVERSATION_NOT_FOUND"
    MESSAGE_TOO_LONG = "MESSAGE_TOO_LONG"
    STREAM_ERROR = "STREAM_ERROR"
    
    # 代码片段错误
    SNIPPET_NOT_FOUND = "SNIPPET_NOT_FOUND"
    SNIPPET_LIMIT_EXCEEDED = "SNIPPET_LIMIT_EXCEEDED"
    
    # 导出错误
    EXPORT_FAILED = "EXPORT_FAILED"
    UNSUPPORTED_FORMAT = "UNSUPPORTED_FORMAT"


# 用户友好的错误消息映射
ERROR_MESSAGES: Dict[str, str] = {
    # 通用错误
    ErrorCode.UNKNOWN_ERROR: "发生未知错误，请稍后重试",
    ErrorCode.INTERNAL_ERROR: "服务器内部错误，请稍后重试",
    ErrorCode.VALIDATION_ERROR: "输入数据验证失败，请检查您的输入",
    
    # 认证错误
    ErrorCode.UNAUTHORIZED: "请先登录后再进行此操作",
    ErrorCode.FORBIDDEN: "您没有权限执行此操作",
    ErrorCode.TOKEN_EXPIRED: "登录已过期，请重新登录",
    ErrorCode.INVALID_CREDENTIALS: "用户名或密码错误",
    
    # 资源错误
    ErrorCode.NOT_FOUND: "请求的资源不存在",
    ErrorCode.ALREADY_EXISTS: "该资源已存在",
    ErrorCode.CONFLICT: "操作冲突，请刷新后重试",
    
    # 限制错误
    ErrorCode.RATE_LIMIT_EXCEEDED: "请求过于频繁，请稍后再试",
    ErrorCode.QUOTA_EXCEEDED: "已达到使用配额上限",
    
    # 模型错误
    ErrorCode.MODEL_NOT_FOUND: "未找到可用的AI模型，请在设置中配置",
    ErrorCode.MODEL_CONNECTION_FAILED: "无法连接到AI模型服务，请检查网络和API配置",
    ErrorCode.MODEL_TIMEOUT: "AI模型响应超时，请稍后重试或尝试其他模型",
    ErrorCode.MODEL_INVALID_RESPONSE: "AI模型返回了无效响应，请重试",
    
    # 知识库错误
    ErrorCode.KNOWLEDGE_BASE_ERROR: "知识库服务暂时不可用",
    ErrorCode.KNOWLEDGE_SEARCH_FAILED: "知识库搜索失败，请重试",
    
    # 对话错误
    ErrorCode.CONVERSATION_NOT_FOUND: "对话不存在或已被删除",
    ErrorCode.MESSAGE_TOO_LONG: "消息内容过长，请缩短后重试",
    ErrorCode.STREAM_ERROR: "流式响应中断，请重试",
    
    # 代码片段错误
    ErrorCode.SNIPPET_NOT_FOUND: "代码片段不存在",
    ErrorCode.SNIPPET_LIMIT_EXCEEDED: "已达到代码片段数量上限",
    
    # 导出错误
    ErrorCode.EXPORT_FAILED: "导出失败，请重试",
    ErrorCode.UNSUPPORTED_FORMAT: "不支持的导出格式",
}

# HTTP状态码映射
ERROR_STATUS_CODES: Dict[str, int] = {
    ErrorCode.UNKNOWN_ERROR: status.HTTP_500_INTERNAL_SERVER_ERROR,
    ErrorCode.INTERNAL_ERROR: status.HTTP_500_INTERNAL_SERVER_ERROR,
    ErrorCode.VALIDATION_ERROR: status.HTTP_422_UNPROCESSABLE_ENTITY,
    
    ErrorCode.UNAUTHORIZED: status.HTTP_401_UNAUTHORIZED,
    ErrorCode.FORBIDDEN: status.HTTP_403_FORBIDDEN,
    ErrorCode.TOKEN_EXPIRED: status.HTTP_401_UNAUTHORIZED,
    ErrorCode.INVALID_CREDENTIALS: status.HTTP_401_UNAUTHORIZED,
    
    ErrorCode.NOT_FOUND: status.HTTP_404_NOT_FOUND,
    ErrorCode.ALREADY_EXISTS: status.HTTP_409_CONFLICT,
    ErrorCode.CONFLICT: status.HTTP_409_CONFLICT,
    
    ErrorCode.RATE_LIMIT_EXCEEDED: status.HTTP_429_TOO_MANY_REQUESTS,
    ErrorCode.QUOTA_EXCEEDED: status.HTTP_429_TOO_MANY_REQUESTS,
    
    ErrorCode.MODEL_NOT_FOUND: status.HTTP_404_NOT_FOUND,
    ErrorCode.MODEL_CONNECTION_FAILED: status.HTTP_502_BAD_GATEWAY,
    ErrorCode.MODEL_TIMEOUT: status.HTTP_504_GATEWAY_TIMEOUT,
    ErrorCode.MODEL_INVALID_RESPONSE: status.HTTP_502_BAD_GATEWAY,
    
    ErrorCode.KNOWLEDGE_BASE_ERROR: status.HTTP_503_SERVICE_UNAVAILABLE,
    ErrorCode.KNOWLEDGE_SEARCH_FAILED: status.HTTP_500_INTERNAL_SERVER_ERROR,
    
    ErrorCode.CONVERSATION_NOT_FOUND: status.HTTP_404_NOT_FOUND,
    ErrorCode.MESSAGE_TOO_LONG: status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
    ErrorCode.STREAM_ERROR: status.HTTP_500_INTERNAL_SERVER_ERROR,
    
    ErrorCode.SNIPPET_NOT_FOUND: status.HTTP_404_NOT_FOUND,
    ErrorCode.SNIPPET_LIMIT_EXCEEDED: status.HTTP_429_TOO_MANY_REQUESTS,
    
    ErrorCode.EXPORT_FAILED: status.HTTP_500_INTERNAL_SERVER_ERROR,
    ErrorCode.UNSUPPORTED_FORMAT: status.HTTP_400_BAD_REQUEST,
}


class AppException(HTTPException):
    """应用程序自定义异常"""
    
    def __init__(
        self,
        error_code: str,
        detail: Optional[str] = None,
        status_code: Optional[int] = None,
        headers: Optional[Dict[str, Any]] = None,
        extra: Optional[Dict[str, Any]] = None
    ):
        self.error_code = error_code
        self.user_message = ERROR_MESSAGES.get(error_code, ERROR_MESSAGES[ErrorCode.UNKNOWN_ERROR])
        self.detail = detail or self.user_message
        self.extra = extra or {}
        
        if status_code is None:
            status_code = ERROR_STATUS_CODES.get(error_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        super().__init__(
            status_code=status_code,
            detail=self.detail,
            headers=headers
        )
        
        # 记录错误日志
        logger.error(
            f"AppException: {error_code} - {self.detail}",
            extra={"error_code": error_code, "extra": self.extra}
        )


def create_error_response(
    error_code: str,
    detail: Optional[str] = None,
    extra: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """创建标准错误响应"""
    return {
        "error": {
            "code": error_code,
            "message": detail or ERROR_MESSAGES.get(error_code, ERROR_MESSAGES[ErrorCode.UNKNOWN_ERROR]),
            "extra": extra or {}
        }
    }


def handle_model_error(error: Exception, provider: str = None) -> AppException:
    """处理模型相关错误"""
    error_msg = str(error).lower()
    
    if "timeout" in error_msg or "超时" in error_msg:
        return AppException(
            ErrorCode.MODEL_TIMEOUT,
            detail=f"AI模型响应超时（{provider or '未知'}），请稍后重试"
        )
    elif "connection" in error_msg or "连接" in error_msg:
        return AppException(
            ErrorCode.MODEL_CONNECTION_FAILED,
            detail=f"无法连接到AI模型服务（{provider or '未知'}），请检查网络和API配置"
        )
    elif "unauthorized" in error_msg or "401" in error_msg or "api key" in error_msg:
        return AppException(
            ErrorCode.INVALID_CREDENTIALS,
            detail=f"API密钥无效（{provider or '未知'}），请检查您的API密钥配置"
        )
    elif "rate limit" in error_msg or "429" in error_msg:
        return AppException(
            ErrorCode.RATE_LIMIT_EXCEEDED,
            detail=f"AI模型服务请求过于频繁（{provider or '未知'}），请稍后再试"
        )
    else:
        return AppException(
            ErrorCode.MODEL_INVALID_RESPONSE,
            detail=f"AI模型服务异常（{provider or '未知'}）：{str(error)[:100]}",
            extra={"original_error": str(error)}
        )


def handle_knowledge_error(error: Exception) -> AppException:
    """处理知识库相关错误"""
    logger.error(f"知识库错误: {error}", exc_info=True)
    return AppException(
        ErrorCode.KNOWLEDGE_SEARCH_FAILED,
        detail="知识库搜索失败，请重试",
        extra={"original_error": str(error)}
    )


def handle_export_error(error: Exception, format_type: str = None) -> AppException:
    """处理导出相关错误"""
    logger.error(f"导出错误: {error}", exc_info=True)
    return AppException(
        ErrorCode.EXPORT_FAILED,
        detail=f"导出{format_type or ''}失败：{str(error)[:50]}",
        extra={"original_error": str(error), "format": format_type}
    )
