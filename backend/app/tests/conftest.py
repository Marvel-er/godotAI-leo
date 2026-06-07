import pytest
import pytest_asyncio
import asyncio
from typing import AsyncGenerator, List, Dict, Any
from unittest.mock import AsyncMock, MagicMock, patch

# Test fixtures for all modules

@pytest.fixture
def sample_skills():
    """Sample skill definitions for testing."""
    return [
        {
            "name": "godot-design-patterns",
            "description": "Godot 4 GDScript核心设计模式专家",
            "instructions": "## godot-design-patterns\n\n使用场景：状态机、对象池",
            "icon": "boxes",
            "category": "godot"
        },
        {
            "name": "godot-rpg-systems",
            "description": "Godot RPG属性系统",
            "instructions": "## godot-rpg-systems\n\n使用场景：属性、效果系统",
            "icon": "sword",
            "category": "godot"
        },
        {
            "name": "godot-combat-systems",
            "description": "Godot战斗系统",
            "instructions": "## godot-combat-systems\n\n使用场景：命中框、连击",
            "icon": "target",
            "category": "godot"
        },
        {
            "name": "godot-3d-expert",
            "description": "Godot 3D开发",
            "instructions": "## godot-3d-expert\n\n使用场景：3D、网格、光照",
            "icon": "cube",
            "category": "godot"
        },
        {
            "name": "godot-ui-designer",
            "description": "Godot UI设计",
            "instructions": "## godot-ui-designer\n\n使用场景：UI、布局",
            "icon": "layout",
            "category": "godot"
        },
    ]


@pytest.fixture
def sample_token_stats():
    """Sample token usage statistics data."""
    return {
        "stats": [
            {
                "date": "2025-01-15",
                "total_tokens": 5200,
                "total_requests": 12,
                "models": {
                    "gemma3:4b": {
                        "name": "gemma3:4b",
                        "input_tokens": 2400,
                        "output_tokens": 2800,
                        "total_tokens": 5200,
                        "requests": 12
                    }
                }
            },
            {
                "date": "2025-01-14",
                "total_tokens": 3800,
                "total_requests": 8,
                "models": {
                    "gemma3:4b": {
                        "name": "gemma3:4b",
                        "input_tokens": 1800,
                        "output_tokens": 2000,
                        "total_tokens": 3800,
                        "requests": 8
                    },
                    "qwen3.5:latest": {
                        "name": "qwen3.5:latest",
                        "input_tokens": 0,
                        "output_tokens": 0,
                        "total_tokens": 0,
                        "requests": 0
                    }
                }
            }
        ]
    }


@pytest.fixture
def sample_chat_messages():
    """Sample chat messages for testing."""
    return [
        {"role": "system", "content": "你是一个Godot游戏开发助手。"},
        {"role": "user", "content": "如何在Godot中实现状态机？"},
        {"role": "assistant", "content": "在Godot中实现状态机有多种方式..."},
    ]


@pytest.fixture
def sample_model_config():
    """Sample model configuration."""
    return {
        "provider": "ollama",
        "model_name": "gemma3:4b",
        "api_base": "https://api.ollama.com",
        "api_key": "test_key_123",
        "temperature": 0.7,
        "max_tokens": 4000,
        "is_active": True
    }


@pytest.fixture
def mock_httpx_client():
    """Mock httpx async client."""
    client = AsyncMock()
    client.is_closed = False
    client.aclose = AsyncMock()
    return client


@pytest.fixture
def mock_stream_response():
    """Mock SSE stream response."""
    mock = MagicMock()
    mock.status_code = 200

    async def mock_aiter_lines():
        test_lines = [
            'data: {"choices":[{"delta":{"content":"Hello"}}]}',
            'data: {"choices":[{"delta":{"content":" World"}}]}',
            'data: [DONE]'
        ]
        for line in test_lines:
            yield line

    mock.aiter_lines = mock_aiter_lines
    mock.aread = AsyncMock(return_value=b'')
    return mock


@pytest.fixture
def mock_json_response():
    """Mock JSON API response."""
    mock = MagicMock()
    mock.status_code = 200
    mock.json.return_value = {
        "choices": [{"message": {"content": "This is a test response."}}]
    }
    mock.text = '{"choices":[{"message":{"content":"This is a test response."}}]}'
    return mock
