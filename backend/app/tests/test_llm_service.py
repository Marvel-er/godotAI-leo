"""
LLM服务测试
测试 llm_service.py 中的所有功能模块
"""
import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock, patch
import httpx
import json
from app.services.llm_service import (
    LLMProvider, LLMService, OpenAIProvider, OllamaCloudProvider, CustomProvider
)


class TestLLMProviderInit:
    """测试LLMProvider初始化"""

    def test_default_init(self):
        """测试默认初始化"""
        provider = LLMProvider("test", "test_key")
        assert provider.provider == "test"
        assert provider.api_key == "test_key"
        assert provider.model_name == "gpt-3.5-turbo"
        assert provider.base_url == "https://api.openai.com/v1"
        assert provider.api_base is None

    def test_custom_base_url(self):
        """测试自定义base URL"""
        provider = LLMProvider("test", "test_key", api_base="https://custom.api.com/v1")
        assert provider.base_url == "https://custom.api.com/v1"

    def test_base_url_trailing_slash(self):
        """测试base URL自动去除尾部斜杠"""
        provider = LLMProvider("test", "test_key", api_base="https://custom.api.com/v1/")
        assert provider.base_url == "https://custom.api.com/v1"

    def test_headers(self):
        """测试请求头构建"""
        provider = LLMProvider("test", "test_key")
        headers = provider._build_headers()
        assert headers["Authorization"] == "Bearer test_key"
        assert headers["Content-Type"] == "application/json"

    def test_build_payload(self):
        """测试请求payload构建"""
        provider = LLMProvider("test", "test_key", model_name="gpt-4")
        messages = [{"role": "user", "content": "Hello"}]
        payload = provider._build_payload(messages, temperature=0.8, max_tokens=1024, stream=True)

        assert payload["model"] == "gpt-4"
        assert payload["messages"] == messages
        assert payload["temperature"] == 0.8
        assert payload["max_tokens"] == 1024
        assert payload["stream"] == True


class TestOpenAIProvider:
    """测试OpenAIProvider"""

    def test_openai_provider_init(self):
        """测试OpenAIProvider初始化"""
        provider = OpenAIProvider("test_key", model_name="gpt-4-turbo")
        assert provider.provider == "openai"
        assert provider.api_key == "test_key"
        assert provider.model_name == "gpt-4-turbo"


class TestOllamaCloudProvider:
    """测试OllamaCloudProvider"""

    def test_ollama_provider_init(self):
        """测试OllamaCloudProvider初始化"""
        provider = OllamaCloudProvider("test_key", api_base="https://api.ollama.com", model_name="gemma3:4b")
        assert provider.provider == "ollama"
        assert provider.api_key == "test_key"
        assert provider.model_name == "gemma3:4b"
        assert provider.base_url == "https://api.ollama.com"

    def test_ollama_base_url_trailing_slash(self):
        """测试Ollama base URL去除尾部斜杠"""
        provider = OllamaCloudProvider("test_key", api_base="https://api.ollama.com/")
        assert provider.base_url == "https://api.ollama.com"


class TestCustomProvider:
    """测试CustomProvider"""

    def test_custom_provider_init(self):
        """测试CustomProvider初始化"""
        provider = CustomProvider("test_key", "https://custom.api.com", model_name="custom-model")
        assert provider.provider == "custom"
        assert provider.api_key == "test_key"
        assert provider.base_url == "https://custom.api.com"


class TestLLMServiceInit:
    """测试LLMService初始化"""

    def test_service_creation(self):
        """测试服务创建"""
        service = LLMService()
        assert isinstance(service.providers, dict)

    def test_add_openai_compatible_provider(self):
        """测试添加OpenAI兼容提供商"""
        service = LLMService()
        service.add_provider("deepseek", "test_key", "https://api.deepseek.com/v1", "deepseek-chat")
        assert "deepseek" in service.providers
        assert isinstance(service.providers["deepseek"], OpenAIProvider)

    def test_add_ollama_provider(self):
        """测试添加Ollama提供商"""
        service = LLMService()
        service.add_provider("ollama", "test_key", "https://api.ollama.com", "gemma3:4b")
        assert "ollama" in service.providers
        assert isinstance(service.providers["ollama"], OllamaCloudProvider)

    def test_add_custom_provider(self):
        """测试添加自定义提供商"""
        service = LLMService()
        service.add_provider("unknown_provider", "test_key", "https://unknown.api.com", "model-1")
        assert "unknown_provider" in service.providers
        assert isinstance(service.providers["unknown_provider"], CustomProvider)

    @pytest.mark.parametrize("provider_name", ["openai", "deepseek", "moonshot", "zhipu", "groq", "together", "custom"])
    def test_openai_compatible_providers(self, provider_name):
        """测试所有OpenAI兼容提供商"""
        service = LLMService()
        service.add_provider(provider_name, "test_key", "https://api.test.com/v1", "model-1")
        assert isinstance(service.providers[provider_name], OpenAIProvider)

    def test_get_provider_exists(self):
        """测试获取已存在的提供商"""
        service = LLMService()
        service.add_provider("test", "test_key", "https://api.test.com", "model-1")
        provider = service.get_provider("test")
        assert provider is not None
        assert provider.provider == "custom"

    def test_get_provider_not_exists(self, caplog):
        """测试获取不存在的提供商"""
        service = LLMService()
        provider = service.get_provider("nonexistent")
        assert provider is None

    def test_get_provider_default(self):
        """测试获取默认提供商"""
        service = LLMService()
        service.add_provider("default", "test_key", "https://api.test.com", "model-1")
        provider = service.get_provider()
        assert provider is None or isinstance(provider, LLMProvider)

    def test_get_available_providers(self):
        """测试获取可用提供商列表"""
        service = LLMService()
        service.add_provider("test1", "key1", "https://api1.com", "model-1")
        service.add_provider("test2", "key2", "https://api2.com", "model-2")
        providers = service.get_available_providers()
        assert len(providers) == 2
        assert providers[0]["provider"] == "test1"
        assert providers[0]["model_name"] == "model-1"
        assert providers[0]["is_active"] == True

    def test_no_providers_available(self):
        """测试无可用提供商"""
        service = LLMService()
        providers = service.get_available_providers()
        assert isinstance(providers, list)


class TestLLMServiceChatAsync:
    """测试LLMService异步对话"""

    @pytest.mark.asyncio
    async def test_chat_no_provider(self):
        """测试无提供商时的错误信息"""
        service = LLMService()
        messages = [{"role": "user", "content": "Hello"}]
        chunks = []
        async for chunk in service.chat(messages):
            chunks.append(chunk)
        assert len(chunks) == 1
        assert "错误" in chunks[0]
        assert "未配置" in chunks[0]

    @pytest.mark.asyncio
    async def test_chat_with_provider(self):
        """测试有提供商时的对话"""
        service = LLMService()
        mock_provider = AsyncMock()
        async def mock_chat(*args, **kwargs):
            yield "Hello"
            yield " World"
        mock_provider.chat = mock_chat
        service.providers["test"] = mock_provider

        messages = [{"role": "user", "content": "Hello"}]
        chunks = []
        async for chunk in service.chat(messages, provider_name="test"):
            chunks.append(chunk)
        assert chunks == ["Hello", " World"]


class TestLLMServiceChatSync:
    """测试LLMService同步对话"""

    @pytest.mark.asyncio
    async def test_chat_sync_no_provider(self):
        """测试无提供商时的同步错误信息"""
        service = LLMService()
        messages = [{"role": "user", "content": "Hello"}]
        result = await service.chat_sync(messages)
        assert "错误" in result
        assert "未配置" in result

    @pytest.mark.asyncio
    async def test_chat_sync_with_provider(self):
        """测试有提供商时的同步对话"""
        service = LLMService()
        mock_provider = AsyncMock()
        mock_provider.chat_sync.return_value = "Hello World"
        service.providers["test"] = mock_provider

        messages = [{"role": "user", "content": "Hello"}]
        result = await service.chat_sync(messages, provider_name="test")
        assert result == "Hello World"


class TestLLMProviderChatAsync:
    """测试LLMProvider异步对话"""

    @pytest.mark.asyncio
    async def test_chat_timeout_error(self):
        """测试超时错误处理"""
        provider = LLMProvider("test", "test_key")
        messages = [{"role": "user", "content": "Hello"}]

        async def mock_aiter_lines():
            raise httpx.TimeoutException("Timeout")
            yield ""

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.aiter_lines = mock_aiter_lines
        
        mock_context = AsyncMock()
        mock_context.__aenter__ = AsyncMock(return_value=mock_response)
        mock_context.__aexit__ = AsyncMock(return_value=None)

        with patch.object(provider, '_get_client') as mock_get_client:
            mock_client = AsyncMock()
            mock_client.stream = MagicMock(return_value=mock_context)
            mock_get_client.return_value = mock_client

            chunks = []
            async for chunk in provider.chat(messages):
                chunks.append(chunk)
            assert len(chunks) == 1
            assert "超时" in chunks[0]

    @pytest.mark.asyncio
    async def test_chat_connect_error(self):
        """测试连接错误处理"""
        provider = LLMProvider("test", "test_key")
        messages = [{"role": "user", "content": "Hello"}]

        with patch.object(provider, '_get_client') as mock_get_client:
            mock_client = AsyncMock()
            mock_client.stream = MagicMock(side_effect=httpx.ConnectError("Connection failed"))
            mock_get_client.return_value = mock_client

            chunks = []
            async for chunk in provider.chat(messages):
                chunks.append(chunk)
            assert len(chunks) == 1
            assert "连接" in chunks[0]

    @pytest.mark.asyncio
    async def test_chat_http_error(self):
        """测试HTTP错误处理"""
        provider = LLMProvider("test", "test_key")
        messages = [{"role": "user", "content": "Hello"}]

        mock_response = AsyncMock()
        mock_response.status_code = 500
        mock_response.aread = AsyncMock(return_value=b'Internal Server Error')
        
        mock_context = AsyncMock()
        mock_context.__aenter__ = AsyncMock(return_value=mock_response)
        mock_context.__aexit__ = AsyncMock(return_value=None)

        with patch.object(provider, '_get_client') as mock_get_client:
            mock_client = AsyncMock()
            mock_client.stream = MagicMock(return_value=mock_context)
            mock_get_client.return_value = mock_client

            chunks = []
            async for chunk in provider.chat(messages):
                chunks.append(chunk)
            assert len(chunks) == 1
            assert "错误" in chunks[0]
            assert "500" in chunks[0]


class TestLLMProviderChatSync:
    """测试LLMProvider同步对话"""

    @pytest.mark.asyncio
    async def test_chat_sync_timeout(self):
        """测试同步对话超时"""
        provider = LLMProvider("test", "test_key")
        messages = [{"role": "user", "content": "Hello"}]

        with patch.object(provider, '_get_client') as mock_get_client:
            mock_client = AsyncMock()
            mock_client.post = AsyncMock()
            mock_client.post.side_effect = httpx.TimeoutException("Timeout")
            mock_get_client.return_value = mock_client

            result = await provider.chat_sync(messages)
            assert "超时" in result

    @pytest.mark.asyncio
    async def test_chat_sync_connect_error(self):
        """测试同步对话连接错误"""
        provider = LLMProvider("test", "test_key")
        messages = [{"role": "user", "content": "Hello"}]

        with patch.object(provider, '_get_client') as mock_get_client:
            mock_client = AsyncMock()
            mock_client.post = AsyncMock()
            mock_client.post.side_effect = httpx.ConnectError("Connection failed")
            mock_get_client.return_value = mock_client

            result = await provider.chat_sync(messages)
            assert "连接" in result

    @pytest.mark.asyncio
    async def test_chat_sync_http_error(self):
        """测试同步对话HTTP错误"""
        provider = LLMProvider("test", "test_key")
        messages = [{"role": "user", "content": "Hello"}]

        with patch.object(provider, '_get_client') as mock_get_client:
            mock_client = AsyncMock()
            mock_response = MagicMock()
            mock_response.status_code = 401
            mock_response.text = '{"error":"Unauthorized"}'
            mock_client.post.return_value = mock_response
            mock_get_client.return_value = mock_client

            result = await provider.chat_sync(messages)
            assert "错误" in result
            assert "401" in result

    @pytest.mark.asyncio
    async def test_chat_sync_empty_choices(self):
        """测试同步对话空选择"""
        provider = LLMProvider("test", "test_key")
        messages = [{"role": "user", "content": "Hello"}]

        with patch.object(provider, '_get_client') as mock_get_client:
            mock_client = AsyncMock()
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {"choices": []}
            mock_client.post.return_value = mock_response
            mock_get_client.return_value = mock_client

            result = await provider.chat_sync(messages)
            assert "错误" in result
            assert "未返回有效响应" in result

    @pytest.mark.asyncio
    async def test_chat_sync_error_in_response(self):
        """测试同步对话响应中有error字段"""
        provider = LLMProvider("test", "test_key")
        messages = [{"role": "user", "content": "Hello"}]

        with patch.object(provider, '_get_client') as mock_get_client:
            mock_client = AsyncMock()
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "error": {"message": "Rate limit exceeded"}
            }
            mock_client.post.return_value = mock_response
            mock_get_client.return_value = mock_client

            result = await provider.chat_sync(messages)
            assert "错误" in result
            assert "Rate limit" in result

    @pytest.mark.asyncio
    async def test_chat_sync_success(self):
        """测试同步对话成功"""
        provider = LLMProvider("test", "test_key")
        messages = [{"role": "user", "content": "Hello"}]

        with patch.object(provider, '_get_client') as mock_get_client:
            mock_client = AsyncMock()
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{"message": {"content": "Hello! How can I help?"}}]
            }
            mock_client.post.return_value = mock_response
            mock_get_client.return_value = mock_client

            result = await provider.chat_sync(messages)
            assert result == "Hello! How can I help?"


class TestOllamaChatAsync:
    """测试OllamaCloudProvider异步对话"""

    @pytest.mark.asyncio
    async def test_ollama_chat_timeout(self):
        """测试Ollama聊天超时"""
        provider = OllamaCloudProvider("test_key", model_name="gemma3:4b")
        messages = [{"role": "user", "content": "Hello"}]

        with patch.object(provider, '_get_client') as mock_get_client:
            mock_client = AsyncMock()
            mock_client.stream = MagicMock(side_effect=httpx.TimeoutException("Timeout"))
            mock_get_client.return_value = mock_client

            chunks = []
            async for chunk in provider.chat(messages):
                chunks.append(chunk)
            assert len(chunks) == 1
            assert "超时" in chunks[0]

    @pytest.mark.asyncio
    async def test_ollama_chat_http_error(self):
        """测试Ollama聊天HTTP错误"""
        provider = OllamaCloudProvider("test_key", model_name="gemma3:4b")
        messages = [{"role": "user", "content": "Hello"}]

        mock_response = AsyncMock()
        mock_response.status_code = 403
        mock_response.aread = AsyncMock(return_value=b'Forbidden')
        
        mock_context = AsyncMock()
        mock_context.__aenter__ = AsyncMock(return_value=mock_response)
        mock_context.__aexit__ = AsyncMock(return_value=None)

        with patch.object(provider, '_get_client') as mock_get_client:
            mock_client = AsyncMock()
            mock_client.stream = MagicMock(return_value=mock_context)
            mock_get_client.return_value = mock_client

            chunks = []
            async for chunk in provider.chat(messages):
                chunks.append(chunk)
            assert len(chunks) == 1
            assert "错误" in chunks[0]
            assert "403" in chunks[0]


class TestOllamaChatSync:
    """测试OllamaCloudProvider同步对话"""

    @pytest.mark.asyncio
    async def test_ollama_chat_sync_success(self):
        """测试Ollama同步对话成功"""
        provider = OllamaCloudProvider("test_key", model_name="gemma3:4b")
        messages = [{"role": "user", "content": "Hello"}]

        with patch.object(provider, '_get_client') as mock_get_client:
            mock_client = AsyncMock()
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "message": {"content": "Hello from Ollama!"}
            }
            mock_client.post.return_value = mock_response
            mock_get_client.return_value = mock_client

            result = await provider.chat_sync(messages)
            assert result == "Hello from Ollama!"

    @pytest.mark.asyncio
    async def test_ollama_chat_sync_http_error(self):
        """测试Ollama同步HTTP错误"""
        provider = OllamaCloudProvider("test_key", model_name="gemma3:4b")
        messages = [{"role": "user", "content": "Hello"}]

        with patch.object(provider, '_get_client') as mock_get_client:
            mock_client = AsyncMock()
            mock_response = MagicMock()
            mock_response.status_code = 403
            mock_response.text = 'Forbidden'
            mock_client.post.return_value = mock_response
            mock_get_client.return_value = mock_client

            result = await provider.chat_sync(messages)
            assert "错误" in result
            assert "403" in result

    @pytest.mark.asyncio
    async def test_ollama_chat_sync_error_in_response(self):
        """测试Ollama同步响应中有error"""
        provider = OllamaCloudProvider("test_key", model_name="gemma3:4b")
        messages = [{"role": "user", "content": "Hello"}]

        with patch.object(provider, '_get_client') as mock_get_client:
            mock_client = AsyncMock()
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {"error": "Model not found"}
            mock_client.post.return_value = mock_response
            mock_get_client.return_value = mock_client

            result = await provider.chat_sync(messages)
            assert "错误" in result
            assert "Model not found" in result
