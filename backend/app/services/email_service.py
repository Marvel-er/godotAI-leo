"""
邮件发送服务
"""
import asyncio
import html
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from app.config import settings

logger = logging.getLogger(__name__)


async def send_email(to_email: str, subject: str, html_content: str) -> bool:
    """发送邮件（异步包装同步 SMTP 操作）"""
    if not settings.SMTP_HOST or not settings.SMTP_USERNAME or not settings.SMTP_PASSWORD:
        logger.warning("邮件服务未配置（SMTP_HOST/SMTP_USERNAME/SMTP_PASSWORD），跳过发送")
        return False

    def _send_sync():
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM_EMAIL or settings.SMTP_USERNAME}>"
        msg["To"] = to_email
        html_part = MIMEText(html_content, "html", "utf-8")
        msg.attach(html_part)

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            if settings.SMTP_USE_TLS:
                server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.sendmail(
                settings.SMTP_FROM_EMAIL or settings.SMTP_USERNAME,
                to_email,
                msg.as_string(),
            )

    try:
        await asyncio.to_thread(_send_sync)
        logger.info(f"邮件发送成功: {to_email}")
        return True
    except smtplib.SMTPException as e:
        logger.error(f"SMTP 错误，发送邮件失败: {e}")
        return False
    except Exception as e:
        logger.error(f"发送邮件异常: {type(e).__name__}: {e}")
        return False


async def send_feedback_reply_email(to_email: str, username: str, feedback_type: str, content: str, reply: str) -> bool:
    """发送反馈回复邮件通知"""
    type_labels = {"bug": "功能异常", "ui": "界面问题", "suggestion": "功能建议", "other": "其他"}
    type_label = type_labels.get(feedback_type, feedback_type)

    subject = f"【Godot助手】您的问题反馈已收到回复"
    html_content = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; background: #1a1d22; color: #e5e7eb; border-radius: 12px;">
        <h2 style="color: #478cbf; margin-bottom: 20px;">问题反馈回复通知</h2>
        <p>尊敬的 <strong>{username}</strong>，您好：</p>
        <p>您提交的「{type_label}」类型的反馈已收到管理员回复，详情如下：</p>
        <div style="background: #25282e; padding: 15px; border-radius: 8px; margin: 15px 0; border-left: 3px solid #478cbf;">
            <p style="color: #9ca3af; margin: 0 0 8px 0; font-size: 13px;">您的反馈：</p>
            <p style="margin: 0;">{content}</p>
        </div>
        <div style="background: #25282e; padding: 15px; border-radius: 8px; margin: 15px 0; border-left: 3px solid #6cc070;">
            <p style="color: #9ca3af; margin: 0 0 8px 0; font-size: 13px;">管理员回复：</p>
            <p style="margin: 0;">{html.escape(reply)}</p>
        </div>
        <p style="color: #9ca3af; font-size: 13px; margin-top: 20px;">此邮件由系统自动发送，请勿直接回复。</p>
    </div>
    """

    return await send_email(to_email, subject, html_content)
