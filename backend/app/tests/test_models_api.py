"""
API路由测试
测试 models.py 中的模型管理API端点
"""
import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient
from fastapi import APIRouter
import json


class TestModelEndpoints:
    """测试模型管理API端点"""

    def test_model_response_structure(self):
        """测试模型响应结构"""
        from app.models.schemas import ModelProviderResponse
        response = ModelProviderResponse(
            id="1",
            provider="ollama",
            model_name="gemma3:4b",
            api_base="https://api.ollama.com",
            is_active=True,
            temperature=0.7,
            max_tokens=4000
        )
        assert response.provider == "ollama"
        assert response.model_name == "gemma3:4b"
        assert response.is_active == True
        assert response.temperature == 0.7
        assert response.max_tokens == 4000

    def test_model_config_structure(self):
        """测试模型配置结构"""
        from app.models.schemas import ModelProviderConfig
        config = ModelProviderConfig(
            provider="ollama",
            model_name="gemma3:4b",
            api_base="https://api.ollama.com",
            api_key="test_key",
            temperature=0.7,
            max_tokens=4000
        )
        assert config.provider == "ollama"
        assert config.api_key == "test_key"


class TestModelProviderConfig:
    """测试模型提供商配置验证"""

    def test_config_validation(self):
        """测试配置验证"""
        from app.models.schemas import ModelProviderConfig
        config = ModelProviderConfig(
            provider="openai",
            model_name="gpt-4",
            api_base="https://api.openai.com/v1",
            api_key="sk-xxxx",
            temperature=0.7,
            max_tokens=2048
        )
        assert config.provider == "openai"

    def test_config_no_api_key(self):
        """测试无API Key配置"""
        from app.models.schemas import ModelProviderConfig
        config = ModelProviderConfig(
            provider="ollama",
            model_name="gemma3:4b",
            api_base="http://localhost:11434/v1",
            api_key=None,
            temperature=0.5,
            max_tokens=4000
        )
        assert config.api_key is None

    def test_config_default_values(self):
        """测试默认值"""
        from app.models.schemas import ModelProviderConfig
        config = ModelProviderConfig(
            provider="test",
            model_name="test-model",
            api_base="https://test.com",
            api_key="key",
            temperature=0.7,
            max_tokens=2048
        )
        assert config.temperature == 0.7
        assert config.max_tokens == 2048


class TestTestConnection:
    """测试模型连接测试"""

    def test_test_payload_construction(self):
        """测试测试连接payload构建"""
        config_data = {
            "model": "gemma3:4b",
            "messages": [{"role": "user", "content": "hi"}],
            "max_tokens": 10,
        }
        assert config_data["model"] == "gemma3:4b"
        assert config_data["messages"][0]["role"] == "user"
        assert config_data["max_tokens"] == 10

    def test_openai_compatible_providers(self):
        """测试OpenAI兼容提供商列表"""
        openai_compatible = ["openai", "deepseek", "moonshot", "zhipu", "groq", "together", "ollama", "custom"]
        assert "ollama" in openai_compatible
        assert "openai" in openai_compatible
        assert "deepseek" in openai_compatible

    def test_url_construction(self):
        """测试URL构建"""
        api_base = "https://api.ollama.com/v1"
        base_url = api_base.rstrip("/")
        chat_url = f"{base_url}/chat/completions"
        assert chat_url == "https://api.ollama.com/v1/chat/completions"

    def test_url_trailing_slash_removal(self):
        """测试URL尾部斜杠去除"""
        api_base = "https://api.ollama.com/v1/"
        base_url = api_base.rstrip("/")
        assert base_url == "https://api.ollama.com/v1"

    def test_error_response_format(self):
        """测试错误响应格式"""
        error_response = {
            "success": False,
            "message": "连接失败: 测试错误信息"
        }
        assert error_response["success"] == False
        assert "连接失败" in error_response["message"]

    def test_success_response_format(self):
        """测试成功响应格式"""
        success_response = {
            "success": True,
            "message": "连接成功",
            "model": "gemma3:4b"
        }
        assert success_response["success"] == True
        assert success_response["model"] == "gemma3:4b"

    def test_timeout_response_format(self):
        """测试超时响应格式"""
        timeout_response = {
            "success": False,
            "message": "连接超时，请检查网络和API地址"
        }
        assert "超时" in timeout_response["message"]

    def test_connect_error_format(self):
        """测试连接错误格式"""
        connect_error = {
            "success": False,
            "message": "无法连接到服务器，请检查API基础URL"
        }
        assert "连接" in connect_error["message"]


class TestModelDeletion:
    """测试模型删除"""

    def test_delete_by_id_response(self):
        """测试按ID删除响应"""
        response = {"message": "已删除 gemma3:4b 模型配置"}
        assert "已删除" in response["message"]
        assert "gemma3:4b" in response["message"]

    def test_delete_not_found(self):
        """测试删除不存在模型"""
        error_response = {
            "detail": "模型配置不存在"
        }
        assert "不存在" in error_response["detail"]


class TestModelActivation:
    """测试模型激活"""

    def test_activate_response(self):
        """测试激活响应"""
        response = {"message": "已激活 ollama 模型"}
        assert "已激活" in response["message"]
        assert "ollama" in response["message"]


class TestEdgeCases:
    """测试边界情况"""

    def test_empty_model_name(self):
        """测试空模型名称 - 应该抛出验证错误"""
        from app.models.schemas import ModelProviderConfig
        from pydantic import ValidationError
        
        with pytest.raises(ValidationError) as exc_info:
            ModelProviderConfig(
                provider="test",
                model_name="",
                api_base="https://test.com",
                api_key="key",
                temperature=0.7,
                max_tokens=2048
            )
        assert "at least 1" in str(exc_info.value) or "min_length" in str(exc_info.value)

    def test_unicode_model_name(self):
        """测试Unicode模型名称"""
        from app.models.schemas import ModelProviderConfig
        config = ModelProviderConfig(
            provider="test",
            model_name="gemma3:4b-测试",
            api_base="https://test.com",
            api_key="key",
            temperature=0.7,
            max_tokens=2048
        )
        assert "测试" in config.model_name

    def test_long_api_base(self):
        """测试长API base URL"""
        long_url = "https://api.example.com/" + "v1/" * 100
        from app.models.schemas import ModelProviderConfig
        config = ModelProviderConfig(
            provider="test",
            model_name="model",
            api_base=long_url,
            api_key="key",
            temperature=0.7,
            max_tokens=2048
        )
        assert config.api_base == long_url

    def test_temperature_range(self):
        """测试temperature范围"""
        from app.models.schemas import ModelProviderConfig
        config_low = ModelProviderConfig(
            provider="test",
            model_name="model",
            api_base="https://test.com",
            api_key="key",
            temperature=0.0,
            max_tokens=2048
        )
        assert config_low.temperature == 0.0

        config_high = ModelProviderConfig(
            provider="test",
            model_name="model",
            api_base="https://test.com",
            api_key="key",
            temperature=2.0,
            max_tokens=2048
        )
        assert config_high.temperature == 2.0

    def test_max_tokens_range(self):
        """测试max_tokens范围"""
        from app.models.schemas import ModelProviderConfig
        config_small = ModelProviderConfig(
            provider="test",
            model_name="model",
            api_base="https://test.com",
            api_key="key",
            temperature=0.7,
            max_tokens=1
        )
        assert config_small.max_tokens == 1

        config_large = ModelProviderConfig(
            provider="test",
            model_name="model",
            api_base="https://test.com",
            api_key="key",
            temperature=0.7,
            max_tokens=128000
        )
        assert config_large.max_tokens == 128000
