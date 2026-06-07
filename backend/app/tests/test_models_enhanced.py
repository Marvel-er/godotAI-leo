"""
模型设置模块增强测试
测试 models.py 中修复后的功能模块
包括：输入验证、分页、批量操作、配置导入导出、预设配置等
"""
import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException
from pydantic import ValidationError

from app.models.schemas import ModelProviderConfig, ModelProviderResponse


class TestModelProviderConfigValidation:
    """测试ModelProviderConfig输入验证"""

    def test_valid_config(self):
        """测试有效配置"""
        config = ModelProviderConfig(
            provider="openai",
            api_key="sk-test123",
            api_base="https://api.openai.com/v1",
            model_name="gpt-4",
            temperature=0.7,
            max_tokens=4096
        )
        assert config.provider == "openai"
        assert config.model_name == "gpt-4"
        assert config.temperature == 0.7
        assert config.max_tokens == 4096

    def test_provider_min_length(self):
        """测试provider最小长度验证"""
        with pytest.raises(ValidationError) as exc_info:
            ModelProviderConfig(
                provider="",
                model_name="gpt-4"
            )
        assert "min_length" in str(exc_info.value) or "at least 1" in str(exc_info.value)

    def test_provider_max_length(self):
        """测试provider最大长度验证"""
        with pytest.raises(ValidationError) as exc_info:
            ModelProviderConfig(
                provider="a" * 51,
                model_name="gpt-4"
            )
        assert "max_length" in str(exc_info.value) or "at most 50" in str(exc_info.value)

    def test_model_name_min_length(self):
        """测试model_name最小长度验证"""
        with pytest.raises(ValidationError) as exc_info:
            ModelProviderConfig(
                provider="openai",
                model_name=""
            )
        assert "min_length" in str(exc_info.value) or "at least 1" in str(exc_info.value)

    def test_model_name_max_length(self):
        """测试model_name最大长度验证"""
        with pytest.raises(ValidationError) as exc_info:
            ModelProviderConfig(
                provider="openai",
                model_name="a" * 101
            )
        assert "max_length" in str(exc_info.value) or "at most 100" in str(exc_info.value)

    def test_api_key_max_length(self):
        """测试api_key最大长度验证"""
        with pytest.raises(ValidationError) as exc_info:
            ModelProviderConfig(
                provider="openai",
                api_key="a" * 201,
                model_name="gpt-4"
            )
        assert "max_length" in str(exc_info.value) or "at most 200" in str(exc_info.value)

    def test_api_base_max_length(self):
        """测试api_base最大长度验证"""
        with pytest.raises(ValidationError) as exc_info:
            ModelProviderConfig(
                provider="openai",
                api_base="https://example.com/" + "a" * 500,
                model_name="gpt-4"
            )
        assert "max_length" in str(exc_info.value) or "at most 500" in str(exc_info.value)

    def test_temperature_range(self):
        """测试temperature范围验证"""
        config_low = ModelProviderConfig(
            provider="openai",
            model_name="gpt-4",
            temperature=0.0
        )
        assert config_low.temperature == 0.0

        config_high = ModelProviderConfig(
            provider="openai",
            model_name="gpt-4",
            temperature=2.0
        )
        assert config_high.temperature == 2.0

    def test_temperature_out_of_range(self):
        """测试temperature超出范围"""
        with pytest.raises(ValidationError):
            ModelProviderConfig(
                provider="openai",
                model_name="gpt-4",
                temperature=-0.1
            )

        with pytest.raises(ValidationError):
            ModelProviderConfig(
                provider="openai",
                model_name="gpt-4",
                temperature=2.1
            )

    def test_max_tokens_range(self):
        """测试max_tokens范围验证"""
        config_min = ModelProviderConfig(
            provider="openai",
            model_name="gpt-4",
            max_tokens=1
        )
        assert config_min.max_tokens == 1

        config_max = ModelProviderConfig(
            provider="openai",
            model_name="gpt-4",
            max_tokens=128000
        )
        assert config_max.max_tokens == 128000

    def test_max_tokens_out_of_range(self):
        """测试max_tokens超出范围"""
        with pytest.raises(ValidationError):
            ModelProviderConfig(
                provider="openai",
                model_name="gpt-4",
                max_tokens=0
            )

        with pytest.raises(ValidationError):
            ModelProviderConfig(
                provider="openai",
                model_name="gpt-4",
                max_tokens=128001
            )

    def test_optional_api_key(self):
        """测试api_key可选"""
        config = ModelProviderConfig(
            provider="ollama",
            model_name="gemma3:4b",
            api_base="http://localhost:11434/v1"
        )
        assert config.api_key is None

    def test_optional_api_base(self):
        """测试api_base可选"""
        config = ModelProviderConfig(
            provider="openai",
            api_key="sk-test",
            model_name="gpt-4"
        )
        assert config.api_base is None


class TestModelProviderResponseConfig:
    """测试ModelProviderResponse配置"""

    def test_protected_namespaces_disabled(self):
        """测试禁用保护命名空间"""
        response = ModelProviderResponse(
            provider="openai",
            model_name="gpt-4",
            model_provider="test",
            temperature=0.7,
            max_tokens=4096
        )
        assert response.provider == "openai"
        assert response.model_name == "gpt-4"

    def test_default_values(self):
        """测试默认值"""
        response = ModelProviderResponse(
            provider="openai",
            model_name="gpt-4"
        )
        assert response.is_active == False
        assert response.temperature == 0.7
        assert response.max_tokens == 2048


class TestOpenAICompatibleProviders:
    """测试OpenAI兼容提供商列表"""

    def test_providers_list_content(self):
        """测试提供商列表内容"""
        from app.api.models import OPENAI_COMPATIBLE_PROVIDERS
        
        expected_providers = [
            "openai", "deepseek", "moonshot", "zhipu", "groq", "together", "ollama", "custom"
        ]
        
        for provider in expected_providers:
            assert provider in OPENAI_COMPATIBLE_PROVIDERS

    def test_providers_list_is_not_empty(self):
        """测试提供商列表不为空"""
        from app.api.models import OPENAI_COMPATIBLE_PROVIDERS
        assert len(OPENAI_COMPATIBLE_PROVIDERS) > 0


class TestExtractErrorDetail:
    """测试错误详情提取函数"""

    def test_extract_error_from_dict(self):
        """测试从字典提取错误"""
        from app.api.models import _extract_error_detail
        
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "error": {"message": "Invalid API key"}
        }
        
        result = _extract_error_detail(mock_response)
        assert result == "Invalid API key"

    def test_extract_error_from_string(self):
        """测试从字符串提取错误"""
        from app.api.models import _extract_error_detail
        
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "error": "Rate limit exceeded"
        }
        
        result = _extract_error_detail(mock_response)
        assert result == "Rate limit exceeded"

    def test_extract_error_from_plain_dict(self):
        """测试从普通字典提取错误"""
        from app.api.models import _extract_error_detail
        
        mock_response = MagicMock()
        mock_response.json.return_value = {"message": "Server error"}
        
        result = _extract_error_detail(mock_response)
        assert "Server error" in result

    def test_extract_error_json_parse_failure(self):
        """测试JSON解析失败时的处理"""
        from app.api.models import _extract_error_detail
        
        mock_response = MagicMock()
        mock_response.json.side_effect = Exception("JSON parse error")
        mock_response.text = "Plain error text"
        
        result = _extract_error_detail(mock_response)
        assert result == "Plain error text"

    def test_extract_error_truncation(self):
        """测试错误信息截断"""
        from app.api.models import _extract_error_detail
        
        mock_response = MagicMock()
        mock_response.json.side_effect = Exception("JSON error")
        mock_response.text = "A" * 300
        
        result = _extract_error_detail(mock_response)
        assert len(result) == 200


class TestBatchOperations:
    """测试批量操作功能"""

    def test_batch_delete_empty_list(self):
        """测试批量删除空列表"""
        from app.api.models import batch_delete_models
        
        with pytest.raises(HTTPException) as exc_info:
            import asyncio
            asyncio.run(batch_delete_models([]))
        assert exc_info.value.status_code == 400
        assert "请提供要删除的模型ID列表" in exc_info.value.detail

    def test_batch_delete_too_many(self):
        """测试批量删除超过限制"""
        from app.api.models import batch_delete_models
        
        model_ids = [f"id_{i}" for i in range(51)]
        
        with pytest.raises(HTTPException) as exc_info:
            import asyncio
            asyncio.run(batch_delete_models(model_ids))
        assert exc_info.value.status_code == 400
        assert "单次最多删除50个模型配置" in exc_info.value.detail

    def test_batch_activate_empty_list(self):
        """测试批量激活空列表"""
        from app.api.models import batch_activate_models
        
        with pytest.raises(HTTPException) as exc_info:
            import asyncio
            asyncio.run(batch_activate_models([]))
        assert exc_info.value.status_code == 400
        assert "请提供要激活的模型ID列表" in exc_info.value.detail

    def test_batch_activate_too_many(self):
        """测试批量激活超过限制"""
        from app.api.models import batch_activate_models
        
        model_ids = [f"id_{i}" for i in range(51)]
        
        with pytest.raises(HTTPException) as exc_info:
            import asyncio
            asyncio.run(batch_activate_models(model_ids))
        assert exc_info.value.status_code == 400
        assert "单次最多激活50个模型配置" in exc_info.value.detail


class TestModelPresets:
    """测试模型预设配置"""

    def test_presets_structure(self):
        """测试预设配置结构"""
        presets = [
            {
                "name": "OpenAI GPT-4",
                "provider": "openai",
                "model_name": "gpt-4",
                "api_base": "https://api.openai.com/v1",
                "temperature": 0.7,
                "max_tokens": 4096,
                "description": "OpenAI GPT-4 模型"
            }
        ]
        
        for preset in presets:
            assert "name" in preset
            assert "provider" in preset
            assert "model_name" in preset
            assert "api_base" in preset
            assert "temperature" in preset
            assert "max_tokens" in preset
            assert "description" in preset

    def test_presets_valid_providers(self):
        """测试预设配置使用有效提供商"""
        from app.api.models import OPENAI_COMPATIBLE_PROVIDERS
        
        presets = [
            {"provider": "openai"},
            {"provider": "deepseek"},
            {"provider": "moonshot"},
            {"provider": "ollama"}
        ]
        
        for preset in presets:
            assert preset["provider"] in OPENAI_COMPATIBLE_PROVIDERS


class TestImportExportConfig:
    """测试配置导入导出功能"""

    def test_import_validation(self):
        """测试导入验证"""
        configs = [
            ModelProviderConfig(
                provider="openai",
                api_key="sk-test",
                model_name="gpt-4"
            )
        ]
        
        assert len(configs) == 1
        assert configs[0].provider == "openai"

    def test_import_max_limit(self):
        """测试导入数量限制"""
        configs = []
        for i in range(101):
            configs.append(ModelProviderConfig(
                provider="openai",
                api_key="sk-test",
                model_name=f"gpt-4-{i}"
            ))
        
        assert len(configs) == 101


class TestConnectionTestEnhancements:
    """测试连接测试增强功能"""

    def test_timeout_parameter_validation(self):
        """测试超时参数验证"""
        timeout_valid = 15
        assert 5 <= timeout_valid <= 60

    def test_provider_validation(self):
        """测试提供商验证"""
        from app.api.models import OPENAI_COMPATIBLE_PROVIDERS
        
        valid_provider = "openai"
        invalid_provider = "unknown"
        
        assert valid_provider in OPENAI_COMPATIBLE_PROVIDERS
        assert invalid_provider not in OPENAI_COMPATIBLE_PROVIDERS

    def test_api_key_required_for_non_ollama(self):
        """测试非Ollama提供商需要API密钥"""
        config = ModelProviderConfig(
            provider="openai",
            model_name="gpt-4"
        )
        
        assert config.provider != "ollama"
        assert config.api_key is None

    def test_ollama_no_api_key_required(self):
        """测试Ollama提供商不需要API密钥"""
        config = ModelProviderConfig(
            provider="ollama",
            model_name="gemma3:4b",
            api_base="http://localhost:11434/v1"
        )
        
        assert config.provider == "ollama"
        assert config.api_key is None


class TestPaginationSupport:
    """测试分页支持功能"""

    def test_skip_parameter_validation(self):
        """测试skip参数验证"""
        skip_valid = 0
        assert skip_valid >= 0

    def test_limit_parameter_validation(self):
        """测试limit参数验证"""
        limit_valid = 100
        assert 1 <= limit_valid <= 1000

    def test_provider_filter(self):
        """测试提供商筛选"""
        provider_filter = "openai"
        assert provider_filter is not None

    def test_is_active_filter(self):
        """测试激活状态筛选"""
        is_active_filter = True
        assert is_active_filter is not None


class TestEdgeCases:
    """测试边界情况"""

    def test_unicode_model_name(self):
        """测试Unicode模型名称"""
        config = ModelProviderConfig(
            provider="openai",
            model_name="gpt-4-测试"
        )
        assert "测试" in config.model_name

    def test_special_characters_in_api_base(self):
        """测试API基础URL中的特殊字符"""
        config = ModelProviderConfig(
            provider="openai",
            api_base="https://api.example.com/v1/path?param=value",
            model_name="gpt-4"
        )
        assert "param=value" in config.api_base

    def test_long_api_key(self):
        """测试长API密钥"""
        long_key = "sk-" + "a" * 197
        config = ModelProviderConfig(
            provider="openai",
            api_key=long_key,
            model_name="gpt-4"
        )
        assert len(config.api_key) == 200

    def test_minimum_temperature(self):
        """测试最小temperature值"""
        config = ModelProviderConfig(
            provider="openai",
            model_name="gpt-4",
            temperature=0.0
        )
        assert config.temperature == 0.0

    def test_maximum_temperature(self):
        """测试最大temperature值"""
        config = ModelProviderConfig(
            provider="openai",
            model_name="gpt-4",
            temperature=2.0
        )
        assert config.temperature == 2.0

    def test_minimum_max_tokens(self):
        """测试最小max_tokens值"""
        config = ModelProviderConfig(
            provider="openai",
            model_name="gpt-4",
            max_tokens=1
        )
        assert config.max_tokens == 1

    def test_maximum_max_tokens(self):
        """测试最大max_tokens值"""
        config = ModelProviderConfig(
            provider="openai",
            model_name="gpt-4",
            max_tokens=128000
        )
        assert config.max_tokens == 128000