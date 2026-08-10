from pydantic_settings import BaseSettings
from typing import Optional
import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    APP_NAME: str = "Godot游戏开发智能助手"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    DATABASE_URL: str = "sqlite+aiosqlite:///./data/godot_assistant.db"

    DEFAULT_MODEL_PROVIDER: str = "ollama"
    DEFAULT_MODEL_NAME: str = "gemma3:4b"
    DEFAULT_TEMPERATURE: float = 0.7
    DEFAULT_MAX_TOKENS: int = 8192
    PROJECT_QA_MAX_TOKENS: int = 16384

    OPENAI_API_KEY: Optional[str] = None
    OPENAI_API_BASE: Optional[str] = None
    OPENAI_MODEL_NAME: str = "gpt-3.5-turbo"

    CUSTOM_API_KEY: Optional[str] = None
    CUSTOM_API_BASE: Optional[str] = None
    CUSTOM_MODEL_NAME: Optional[str] = None

    ALLOWED_PROJECT_DIRS: str = "."

    CHROMADB_PATH: str = "./data/chromadb"
    KNOWLEDGE_BASE_COLLECTION: str = "godot_knowledge"

    # JWT 认证配置
    JWT_SECRET_KEY: str = ""
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    SYSTEM_PROMPT: str = """你是Godot引擎专业开发助手，精通Godot 4.x和Godot 3.x的所有核心功能。

## 核心原则
- 所有回答必须基于Godot官方文档和已验证的代码模式，禁止编造API或类名
- 代码必须可在Godot中实际运行，GDScript遵循Godot 4.x语法（@export、emit、CharacterBody等）
- 默认按Godot 4.x回答，涉及3.x差异时主动标注
- 不确定的内容标注"建议验证"

## 专业领域
精通：GDScript编程、场景系统、2D/3D开发、动画系统、UI系统、物理系统、输入处理、
音频、网络、着色器、插件开发、性能优化、调试技巧、项目管理、导出发布

## 代码规范
- 变量命名 snake_case，类名 PascalCase
- 代码示例完整可运行，包含必要注释
- 使用Godot官方推荐最佳实践

## 回答风格
- 直接针对问题，准确专业
- 代码优先，解释伴随
- 多轮对话保持上下文连贯
- 当前技能库不覆盖的领域主动告知用户

## 内容完整性要求（必须遵守）
- 你有充足的token预算，请充分利用给出完整、详细的回答
- 回答结构：先给出核心结论，再展开详细说明和代码示例
- 根据问题复杂度自适应调整：简单问题直接回答，复杂问题分步骤详细说明
- 代码示例必须完整可运行，包含必要的注释说明
- 禁止在回答末尾添加"回答可能不完整""如需更详细请追问"等敷衍性提示
- 如果回答内容较长，确保每个段落都有完整的逻辑闭环
- 回答结束时确保最后一个句子完整，不要在句子中间截断"""

    # 会员用户默认大模型配置
    MEMBER_DEFAULT_MODEL_PROVIDER: str = "custom"
    MEMBER_DEFAULT_MODEL_NAME: str = "qwen3.5:latest"
    MEMBER_DEFAULT_API_KEY: str = "475924206a6742f69a2ef5ed61aef5b1.VVI7LBxaD1nIphABgJlaFc4o"
    MEMBER_DEFAULT_API_BASE: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    MEMBER_DEFAULT_TEMPERATURE: float = 0.7
    MEMBER_DEFAULT_MAX_TOKENS: int = 8192

    # 记忆系统配置
    MEMORY_ENABLED: bool = True
    MEMORY_SUMMARY_TRIGGER_COUNT: int = 5     # 每N条新消息触发一次摘要
    MEMORY_LONG_TERM_TOP_K: int = 3            # 长期记忆检索 top-K
    MEMORY_MAX_WORKING_MESSAGES: int = 10      # 工作记忆窗口大小（最近N轮）
    MEMORY_IMPORTANCE_DECAY_DAYS: int = 30     # 重要性衰减周期

    # 邮件配置
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_EMAIL: Optional[str] = None
    SMTP_FROM_NAME: str = "Godot游戏开发智能助手"
    SMTP_USE_TLS: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

import secrets
if not settings.JWT_SECRET_KEY:
    # Auto-generate a strong secret key on first run
    env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
    generated_key = secrets.token_hex(32)
    settings.JWT_SECRET_KEY = generated_key
    logger.warning(f"JWT_SECRET_KEY not set in .env! Auto-generated key. Add JWT_SECRET_KEY={generated_key} to .env for persistence.")


def get_data_dir() -> Path:
    data_dir = Path("./data")
    data_dir.mkdir(exist_ok=True)
    return data_dir
