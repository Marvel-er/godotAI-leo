from typing import AsyncGenerator, Optional, Dict, Any, List
import httpx
import json
import logging

from app.config import settings

logger = logging.getLogger(__name__)


class LLMProvider:
    def __init__(self, provider: str, api_key: str, api_base: Optional[str] = None, model_name: str = "gpt-3.5-turbo"):
        self.provider = provider
        self.api_key = api_key
        self.api_base = api_base
        self.model_name = model_name
        self.base_url = (api_base or "https://api.openai.com/v1").rstrip("/")
        self._client: Optional[httpx.AsyncClient] = None

    def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(connect=60.0, read=600.0, write=120.0, pool=60.0)
            )
        return self._client

    def _build_headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _build_payload(
        self,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int,
        stream: bool = False
    ) -> Dict[str, Any]:
        return {
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream
        }

    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
        stream: bool = True
    ) -> AsyncGenerator[str, None]:
        client = self._get_client()
        headers = self._build_headers()
        payload = self._build_payload(messages, temperature, max_tokens, stream)

        try:
            async with client.stream(
                "POST",
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
            ) as response:
                if response.status_code != 200:
                    error_body = await response.aread()
                    logger.error(f"LLM API 错误 ({response.status_code}): {error_body[:500]}")
                    if response.status_code == 401:
                        yield f"错误：API密钥无效或已过期（{response.status_code}）。请检查 {self.provider} 的API密钥是否正确，是否已激活且有余额。"
                    elif response.status_code == 403:
                        yield f"错误：API访问被拒绝（{response.status_code}）。请检查 {self.provider} 账户权限和配额。"
                    elif response.status_code == 429:
                        yield f"错误：API请求频率超限（{response.status_code}）。请稍后重试。"
                    elif response.status_code == 404:
                        yield f"错误：API端点不存在（{response.status_code}）。请检查 {self.provider} 的API基础URL配置：{self.base_url}"
                    else:
                        yield "错误：LLM API 返回错误，请稍后重试"
                    return

                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        line = line[6:]
                        if line.strip() == "[DONE]":
                            break
                        try:
                            data = json.loads(line)
                            if "choices" in data and len(data["choices"]) > 0:
                                choice = data["choices"][0]
                                delta = choice.get("delta", {})
                                content = delta.get("content")
                                if content is not None:
                                    yield content
                                # 检查是否因 token 限制被截断
                                finish_reason = choice.get("finish_reason")
                                if finish_reason == "length":
                                    logger.warning(f"LLM 响应因 max_tokens 限制被截断")
                        except json.JSONDecodeError:
                            continue
        except httpx.TimeoutException:
            logger.error(f"LLM API 请求超时: {self.provider}/{self.model_name}")
            yield "错误：请求超时，请稍后重试"
        except httpx.ConnectError:
            logger.error(f"LLM API 连接失败: {self.base_url}")
            yield "错误：无法连接到 LLM 服务，请检查 API 配置"
        except Exception as e:
            logger.error(f"LLM API 异常: {e}", exc_info=True)
            yield f"错误：{str(e)}"

    async def chat_sync(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> str:
        client = self._get_client()
        headers = self._build_headers()
        payload = self._build_payload(messages, temperature, max_tokens)

        try:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
            )
            if response.status_code != 200:
                logger.error(f"LLM API 错误 ({response.status_code}): {response.text[:500]}")
                return f"错误：LLM API 返回状态码 {response.status_code}"

            data = response.json()
            if "error" in data:
                return f"错误：{data['error'].get('message', str(data['error']))}"
            choices = data.get("choices", [])
            if not choices:
                return "错误：LLM 未返回有效响应"
            return choices[0].get("message", {}).get("content", "")
        except httpx.TimeoutException:
            return "错误：请求超时"
        except httpx.ConnectError:
            return "错误：无法连接到 LLM 服务"
        except (KeyError, IndexError, json.JSONDecodeError) as e:
            logger.error(f"LLM 响应解析失败: {e}", exc_info=True)
            return "错误：LLM 响应格式异常"

    async def close(self):
        if self._client and not self._client.is_closed:
            await self._client.aclose()


class OpenAIProvider(LLMProvider):
    def __init__(self, api_key: str, api_base: Optional[str] = None, model_name: str = "gpt-3.5-turbo"):
        super().__init__("openai", api_key, api_base, model_name)


class OllamaCloudProvider(LLMProvider):
    def __init__(self, api_key: str, api_base: str = "https://api.ollama.com", model_name: str = "gemma3:4b"):
        super().__init__("ollama", api_key, api_base, model_name)
        self.base_url = api_base.rstrip("/")

    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
        stream: bool = True
    ) -> AsyncGenerator[str, None]:
        client = self._get_client()
        headers = self._build_headers()
        payload = {
            "model": self.model_name,
            "messages": messages,
            "stream": stream,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature
            }
        }

        try:
            async with client.stream(
                "POST",
                f"{self.base_url}/api/chat",
                headers=headers,
                json=payload,
                timeout=httpx.Timeout(connect=60.0, read=600.0, write=120.0, pool=60.0)
            ) as response:
                if response.status_code != 200:
                    error_body = await response.aread()
                    logger.error(f"Ollama API 错误 ({response.status_code}): {error_body[:500]}")
                    yield f"错误：Ollama API 返回状态码 {response.status_code}"
                    return

                if stream:
                    async for line in response.aiter_lines():
                        if not line.strip():
                            continue
                        try:
                            data = json.loads(line)
                            msg = data.get("message", {})
                            if "content" in msg:
                                yield msg["content"]
                            if data.get("done", False):
                                break
                        except json.JSONDecodeError:
                            continue
                else:
                    body = await response.aread()
                    data = json.loads(body)
                    content = data.get("message", {}).get("content", "")
                    yield content
        except httpx.TimeoutException:
            logger.error(f"Ollama API 请求超时: {self.model_name}")
            yield "错误：请求超时，请稍后重试"
        except httpx.ConnectError:
            logger.error(f"Ollama API 连接失败: {self.base_url}")
            yield "错误：无法连接到 Ollama 服务"
        except Exception as e:
            logger.error(f"Ollama API 异常: {e}", exc_info=True)
            yield f"错误：{str(e)}"

    async def chat_sync(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> str:
        client = self._get_client()
        headers = self._build_headers()
        payload = {
            "model": self.model_name,
            "messages": messages,
            "stream": False
        }

        try:
            response = await client.post(
                f"{self.base_url}/api/chat",
                headers=headers,
                json=payload,
                timeout=httpx.Timeout(connect=60.0, read=600.0, write=120.0, pool=60.0)
            )
            if response.status_code != 200:
                logger.error(f"Ollama API 错误 ({response.status_code}): {response.text[:500]}")
                return f"错误：Ollama API 返回状态码 {response.status_code}"

            data = response.json()
            if "error" in data:
                return f"错误：{data['error']}"
            return data.get("message", {}).get("content", "")
        except httpx.TimeoutException:
            return "错误：请求超时"
        except httpx.ConnectError:
            return "错误：无法连接到 Ollama 服务"
        except (KeyError, json.JSONDecodeError) as e:
            logger.error(f"Ollama 响应解析失败: {e}", exc_info=True)
            return "错误：Ollama 响应格式异常"


class CustomProvider(LLMProvider):
    def __init__(self, api_key: str, api_base: str, model_name: str = "default"):
        super().__init__("custom", api_key, api_base, model_name)


class LLMService:
    """LLM服务 - 无状态设计，每次调用从数据库按用户加载模型配置，确保用户数据隔离"""

    @staticmethod
    def _create_provider_from_config(config) -> Optional[LLMProvider]:
        """从数据库配置创建LLMProvider实例"""
        provider_name = config.provider
        api_key = config.api_key or ""
        api_base = config.api_base
        model_name = config.model_name

        # 包含 /v1 的 API 地址统一走 OpenAI 兼容协议（适用于 DashScope、Ollama OpenAI兼容端点等）
        if api_base and "/v1" in api_base.rstrip("/"):
            return OpenAIProvider(api_key, api_base, model_name)
        if provider_name == "ollama":
            return OllamaCloudProvider(api_key, api_base or "https://api.ollama.com", model_name)
        elif provider_name in ("openai", "deepseek", "moonshot", "zhipu", "groq", "together", "custom"):
            return OpenAIProvider(api_key, api_base, model_name)
        else:
            return CustomProvider(api_key, api_base or "", model_name)

    async def _get_provider_from_db(self, user_id: str, provider_name: str) -> Optional[LLMProvider]:
        """从数据库按用户加载指定提供商的活跃配置"""
        try:
            from sqlalchemy import select
            from app.models.database import async_session, ModelConfig

            async with async_session() as session:
                result = await session.execute(
                    select(ModelConfig).where(
                        ModelConfig.owner_id == user_id,
                        ModelConfig.provider == provider_name,
                        ModelConfig.is_active == True,
                    )
                )
                config = result.scalars().first()
                if config:
                    return self._create_provider_from_config(config)
        except Exception as e:
            logger.error(f"从数据库加载模型配置失败: {e}")
        return None

    async def _get_provider_by_id(self, user_id: str, model_id: str) -> Optional[LLMProvider]:
        """从数据库按模型ID精确加载配置（优先使用，避免同provider多模型冲突）"""
        try:
            from sqlalchemy import select
            from app.models.database import async_session, ModelConfig

            async with async_session() as session:
                result = await session.execute(
                    select(ModelConfig).where(
                        ModelConfig.id == model_id,
                        ModelConfig.owner_id == user_id,
                    )
                )
                config = result.scalar_one_or_none()
                if config:
                    return self._create_provider_from_config(config)
                else:
                    logger.warning(f"模型配置不存在: model_id={model_id}, user_id={user_id}")
        except Exception as e:
            logger.error(f"按ID加载模型配置失败: {e}")
        return None

    async def _get_active_provider_from_db(self, user_id: str) -> Optional[LLMProvider]:
        """从数据库按用户加载当前激活的模型配置"""
        try:
            from sqlalchemy import select
            from app.models.database import async_session, ModelConfig

            async with async_session() as session:
                result = await session.execute(
                    select(ModelConfig).where(
                        ModelConfig.owner_id == user_id,
                        ModelConfig.is_active == True,
                    )
                )
                config = result.scalars().first()
                if config:
                    return self._create_provider_from_config(config)
        except Exception as e:
            logger.error(f"从数据库加载模型配置失败: {e}")
        return None

    async def _get_member_default_provider(self, user_id: str) -> Optional[LLMProvider]:
        """会员用户默认大模型回退：当会员用户没有配置任何模型时，使用系统预设的会员默认模型"""
        try:
            from sqlalchemy import select, and_
            from datetime import datetime, timezone
            from app.models.database import async_session, Membership, ModelConfig

            if not settings.MEMBER_DEFAULT_API_KEY or not settings.MEMBER_DEFAULT_MODEL_NAME:
                return None

            async with async_session() as session:
                now = datetime.now(timezone.utc)
                result = await session.execute(
                    select(Membership).where(
                        and_(
                            Membership.user_id == user_id,
                            Membership.is_active == True,
                        )
                    )
                )
                membership = result.scalar_one_or_none()
                if not membership:
                    return None
                if membership.end_date.replace(tzinfo=timezone.utc) <= now:
                    return None

                logger.info(f"会员用户 {user_id} 无自定义模型配置，使用会员默认模型: {settings.MEMBER_DEFAULT_MODEL_NAME}")

                # 自动为会员创建默认模型配置记录（这样前端也能看到）
                default_model = ModelConfig(
                    provider=settings.MEMBER_DEFAULT_MODEL_PROVIDER,
                    model_name=settings.MEMBER_DEFAULT_MODEL_NAME,
                    api_key=settings.MEMBER_DEFAULT_API_KEY,
                    api_base=settings.MEMBER_DEFAULT_API_BASE,
                    temperature=settings.MEMBER_DEFAULT_TEMPERATURE,
                    max_tokens=settings.MEMBER_DEFAULT_MAX_TOKENS,
                    is_active=True,
                    owner_id=user_id,
                )
                session.add(default_model)
                await session.commit()

                return self._create_provider_from_config(
                    type('MemberDefaultConfig', (), {
                        'provider': settings.MEMBER_DEFAULT_MODEL_PROVIDER,
                        'api_key': settings.MEMBER_DEFAULT_API_KEY,
                        'api_base': settings.MEMBER_DEFAULT_API_BASE,
                        'model_name': settings.MEMBER_DEFAULT_MODEL_NAME,
                    })()
                )
        except Exception as e:
            logger.error(f"获取会员默认模型失败: {e}")
        return None

    async def chat(
        self,
        messages: List[Dict[str, str]],
        user_id: Optional[str],
        provider_name: Optional[str] = None,
        model_id: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        stream: bool = True
    ) -> AsyncGenerator[str, None]:
        """聊天 - 按用户从数据库加载模型配置，确保数据隔离"""
        provider = None
        error_detail = ""

        # 第一优先：按model_id精确查找（避免同provider多模型冲突）
        if model_id and user_id:
            provider = await self._get_provider_by_id(user_id, model_id)
            if not provider:
                error_detail = f"模型配置不存在（ID: {model_id}），可能已被删除。请重新选择模型。"

        # 第二优先：按provider名称查找活跃配置
        if not provider and provider_name and user_id:
            provider = await self._get_provider_from_db(user_id, provider_name)
            if not provider:
                error_detail = f"未找到提供商 '{provider_name}' 的活跃模型配置。请在设置中配置或激活模型。"

        # 第三优先：查找任意活跃配置
        if not provider and user_id:
            provider = await self._get_active_provider_from_db(user_id)
            if not provider and not error_detail:
                error_detail = "未找到任何活跃的模型配置。请在设置中添加并配置模型。"

        # 第三点五优先：会员用户默认模型回退
        if not provider and user_id:
            provider = await self._get_member_default_provider(user_id)

        # 第四优先：当 user_id=None 时（系统内部调用如记忆服务），使用会员默认模型
        if not provider and not user_id:
            if settings.MEMBER_DEFAULT_API_KEY and settings.MEMBER_DEFAULT_MODEL_NAME:
                logger.info("系统内部调用（如记忆服务），使用会员默认模型")
                provider = self._create_provider_from_config(
                    type('SystemDefaultConfig', (), {
                        'provider': settings.MEMBER_DEFAULT_MODEL_PROVIDER,
                        'api_key': settings.MEMBER_DEFAULT_API_KEY,
                        'api_base': settings.MEMBER_DEFAULT_API_BASE,
                        'model_name': settings.MEMBER_DEFAULT_MODEL_NAME,
                    })()
                )

        # 第五优先：环境变量兜底
        if not provider:
            if settings.OPENAI_API_KEY:
                provider = OpenAIProvider(
                    api_key=settings.OPENAI_API_KEY,
                    api_base=settings.OPENAI_API_BASE,
                    model_name=settings.OPENAI_MODEL_NAME
                )
            elif settings.CUSTOM_API_KEY and settings.CUSTOM_API_BASE:
                provider = CustomProvider(
                    api_key=settings.CUSTOM_API_KEY,
                    api_base=settings.CUSTOM_API_BASE,
                    model_name=settings.CUSTOM_MODEL_NAME or "default"
                )

        if not provider:
            yield f"错误：{error_detail or '未配置AI模型提供商。请在设置中配置API密钥。'}"
            return

        try:
            async for chunk in provider.chat(messages, temperature, max_tokens, stream):
                yield chunk
        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg or "unauthorized" in error_msg.lower():
                yield f"错误：API密钥无效或已过期。请在设置中更新API密钥。"
            elif "404" in error_msg or "not found" in error_msg.lower():
                yield f"错误：模型 '{provider.model_name}' 不存在。请检查模型名称是否正确。"
            elif "connection" in error_msg.lower() or "timeout" in error_msg.lower():
                yield f"错误：无法连接到API服务器（{provider.base_url}）。请检查API地址和网络连接。"
            elif "rate" in error_msg.lower() or "429" in error_msg:
                yield f"错误：API请求频率超限，请稍后重试。"
            else:
                yield "错误：AI模型调用失败，请稍后重试"

    async def chat_sync(
        self,
        messages: List[Dict[str, str]],
        user_id: str,
        provider_name: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> str:
        """同步聊天 - 按用户加载模型"""
        result = ""
        async for chunk in self.chat(
            messages=messages,
            user_id=user_id,
            provider_name=provider_name,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=False,
        ):
            result += chunk
        return result


llm_service = LLMService()
