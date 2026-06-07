"""
安全事件日志记录器
记录登录失败、权限违规、异常请求等安全相关事件
"""
import logging
from datetime import datetime, timezone
from typing import Optional

security_logger = logging.getLogger("security")
security_logger.setLevel(logging.INFO)

# 确保security logger有自己的handler
if not security_logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(
        "%(asctime)s [SECURITY] %(levelname)s: %(message)s"
    ))
    security_logger.addHandler(handler)


def log_login_failure(username: str, ip: str, reason: str = "密码错误"):
    """记录登录失败事件"""
    security_logger.warning(
        f"LOGIN_FAILURE | user={username} | ip={ip} | reason={reason} | time={datetime.now(timezone.utc).isoformat()}"
    )


def log_auth_bypass_attempt(path: str, ip: str, detail: str = ""):
    """记录未认证访问尝试"""
    security_logger.warning(
        f"AUTH_BYPASS | path={path} | ip={ip} | detail={detail} | time={datetime.now(timezone.utc).isoformat()}"
    )


def log_idor_attempt(user_id: str, target_id: str, action: str, ip: str):
    """记录IDOR尝试"""
    security_logger.warning(
        f"IDOR_ATTEMPT | user={user_id} | target={target_id} | action={action} | ip={ip} | time={datetime.now(timezone.utc).isoformat()}"
    )


def log_rate_limit_hit(ip: str, path: str):
    """记录速率限制触发"""
    security_logger.info(
        f"RATE_LIMIT | ip={ip} | path={path} | time={datetime.now(timezone.utc).isoformat()}"
    )


def log_admin_action(admin_id: str, action: str, target: Optional[str] = None):
    """记录管理员操作"""
    security_logger.info(
        f"ADMIN_ACTION | admin={admin_id} | action={action} | target={target} | time={datetime.now(timezone.utc).isoformat()}"
    )


def log_suspicious_input(path: str, ip: str, detail: str):
    """记录可疑输入"""
    security_logger.warning(
        f"SUSPICIOUS_INPUT | path={path} | ip={ip} | detail={detail} | time={datetime.now(timezone.utc).isoformat()}"
    )
