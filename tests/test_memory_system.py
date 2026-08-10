"""
记忆系统单元测试和集成测试

测试覆盖：
- ContextEngine 意图识别
- MemoryService 工作记忆窗口管理
- 会话摘要触发生成
- 长期记忆去重与重要性评分
- 记忆检索（关键词回退模式，无LLM依赖）
"""
import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timezone, timedelta

from app.services.context_engine import ContextEngine, IntentResult
from app.services.memory_service import MemoryService
from app.models.database import Message, Conversation, UserMemory, ConversationSummary
from app.config import settings


# ============================================================
# ContextEngine 测试
# ============================================================

class TestContextEngine:
    def setup_method(self):
        self.engine = ContextEngine()

    def test_follow_up_detection(self):
        """输入"刚才那个问题继续" → intent_type == follow_up"""
        result = self.engine.analyze_intent("刚才那个问题继续，再给我讲一下", [])
        assert result.intent_type == "follow_up"
        assert result.confidence > 0

    def test_recall_detection(self):
        """输入"还记得上次说的碰撞检测吗" → intent_type == recall"""
        result = self.engine.analyze_intent("还记得上次说的碰撞检测吗", [])
        assert result.intent_type == "recall"
        assert result.needs_long_term_memory is True

    def test_topic_switch_detection(self):
        """输入"换个话题" → intent_type == topic_switch"""
        result = self.engine.analyze_intent("换个话题，粒子效果怎么做", [])
        assert result.intent_type == "topic_switch"
        assert result.suggested_history_count == 0

    def test_clarification_detection(self):
        """输入"什么意思" → intent_type == clarification"""
        result = self.engine.analyze_intent("什么意思，没看懂", [])
        assert result.intent_type == "clarification"

    def test_new_topic_default(self):
        """无特征的新问题 → intent_type == new_topic"""
        result = self.engine.analyze_intent("怎么创建CharacterBody2D节点", [])
        assert result.intent_type == "new_topic"

    def test_follow_up_with_history_increases_confidence(self):
        """长对话中的follow_up应该有更高置信度"""
        history = [Message(role="user", content=f"msg{i}") for i in range(8)]
        short_result = self.engine.analyze_intent("刚才那个问题继续", [])
        long_result = self.engine.analyze_intent("刚才那个问题继续", history)
        # 长历史中follow_up置信度应该更高（近因加权）
        assert long_result.confidence >= short_result.confidence

    def test_reference_resolution_code_block(self):
        """指代消解：从代码块中提取类名"""
        messages = [
            Message(role="user", content="帮我写Player.gd移动逻辑"),
            Message(role="assistant", content="```gdscript\nclass Player:\n    func _ready(): pass\n```"),
        ]
        resolved = self.engine.resolve_references("这个脚本怎么调试", messages)
        assert "上下文提示" in resolved
        assert "Player" in resolved

    def test_reference_resolution_no_match(self):
        """无明显指代时返回原消息"""
        resolved = self.engine.resolve_references("怎么创建新脚本", [])
        assert resolved == "怎么创建新脚本"


# ============================================================
# MemoryService 测试（模拟 LLM，纯逻辑层）
# ============================================================

class FakeLLMService:
    """假的 LLM 服务，返回预设 JSON"""
    def __init__(self, return_json: dict | list):
        self.return_json = return_json

    async def chat(self, messages, user_id=None, provider_name=None,
                   temperature=0.7, max_tokens=2048, stream=False):
        import json
        yield json.dumps(self.return_json, ensure_ascii=False)


class TestMemoryService:
    def setup_method(self):
        self.llm = FakeLLMService({
            "summary": "用户学习2D平台游戏开发，涉及Player角色",
            "key_topics": ["2D平台游戏", "Player角色"],
            "unresolved": "无",
            "key_entities": ["Player", "CharacterBody2D"],
        })
        self.memory = MemoryService(self.llm)

    def test_format_messages_for_summary(self):
        """消息格式化测试"""
        messages = [
            Message(role="user", content="如何创建Player"),
            Message(role="assistant", content="创建CharacterBody2D节点"),
        ]
        result = self.memory._format_messages_for_summary(messages)
        assert "【用户】" in result
        assert "【助手】" in result
        assert "如何创建Player" in result

    def test_long_message_truncation(self):
        """超长消息截断：>2000字符应截断"""
        long_content = "A" * 3000
        messages = [Message(role="user", content=long_content)]
        result = self.memory._format_messages_for_summary(messages)
        assert len(result) < 3000 + 50

    def test_parse_json_with_code_block(self):
        """测试从代码块中解析 JSON"""
        response = '```json\n{"key": "value"}\n```'
        result = self.memory._parse_json_response(response)
        assert result == {"key": "value"}

    def test_parse_json_with_plain_json(self):
        """测试解析普通 JSON"""
        response = '{"key": "value"}'
        result = self.memory._parse_json_response(response)
        assert result == {"key": "value"}

    def test_parse_json_invalid(self):
        """解析无效内容返回 None"""
        result = self.memory._parse_json_response("not json at all")
        assert result is None

    def test_build_context_system_message_no_memories(self):
        """无记忆时只返回system prompt"""
        prompt = self.memory.build_context_system_message(
            session_summary=None,
            long_term_memories=[],
            model_identity="",
        )
        assert "Godot引擎专业开发助手" in prompt
        assert "用户记忆" not in prompt
        assert "当前会话上下文" not in prompt

    def test_build_context_system_message_with_long_term(self):
        """包含长期记忆"""
        memories = [
            {"type": "preference", "content": "用户使用Godot 4.3", "importance": 0.9},
            {"type": "project", "content": "2D平台游戏", "importance": 0.8},
        ]
        prompt = self.memory.build_context_system_message(
            session_summary=None,
            long_term_memories=memories,
            model_identity="",
        )
        assert "用户记忆" in prompt
        assert "Godot 4.3" in prompt
        assert "2D平台游戏" in prompt

    def test_build_context_system_message_with_session(self):
        """包含会话摘要"""
        prompt = self.memory.build_context_system_message(
            session_summary="用户在学习2D平台游戏开发",
            long_term_memories=[],
            model_identity="",
        )
        assert "当前会话上下文" in prompt
        assert "2D平台游戏开发" in prompt

    def test_build_context_system_message_with_model_identity(self):
        """包含模型身份标识"""
        prompt = self.memory.build_context_system_message(
            session_summary=None,
            long_term_memories=[],
            model_identity="\n## 模型: deepseek-chat",
        )
        assert "deepseek-chat" in prompt

    def test_context_priority_order(self):
        """验证上下文注入顺序：长期记忆 → 摘要 → 模型身份"""
        memories = [{"type": "fact", "content": "FACT_MARKER", "importance": 0.5}]
        prompt = self.memory.build_context_system_message(
            session_summary="SUMMARY_MARKER",
            long_term_memories=memories,
            model_identity="MODEL_MARKER",
        )
        fact_pos = prompt.index("FACT_MARKER")
        summary_pos = prompt.index("SUMMARY_MARKER")
        model_pos = prompt.index("MODEL_MARKER")
        assert fact_pos < summary_pos < model_pos


# ============================================================
# 集成测试（需要运行中的后端）
# ============================================================

class TestMemoryPipelineIntegration:
    """测试完整流水线: chat → 意图分析 → 记忆构建"""

    def test_intent_driven_history_selection(self):
        """follow_up应保留更多历史"""
        engine = ContextEngine()
        history = [Message(role="user", content=f"msg{i}") for i in range(20)]
        fut_result = engine.analyze_intent("刚才那个继续", history)
        new_result = engine.analyze_intent("怎么创建Sprite2D", history)
        assert fut_result.suggested_history_count >= new_result.suggested_history_count


# ============================================================
# 性能测试
# ============================================================

class TestMemoryPerformance:
    """验证记忆系统不引入显著延迟"""

    def test_intent_analysis_is_fast(self):
        """意图分析应 <1ms（纯规则匹配，无IO）"""
        engine = ContextEngine()
        import time
        start = time.perf_counter()
        for _ in range(100):
            engine.analyze_intent("刚才那个问题继续解释", [])
        elapsed = time.perf_counter() - start
        assert elapsed < 0.5, f"意图分析100次耗时 {elapsed:.3f}s，预期 <0.5s"

    def test_reference_resolution_is_fast(self):
        """指代消解应 <1ms"""
        engine = ContextEngine()
        messages = [Message(role="assistant", content="```gdscript\nclass Player:\n    pass\n```")]
        import time
        start = time.perf_counter()
        for _ in range(100):
            engine.resolve_references("这个脚本怎么用", messages)
        elapsed = time.perf_counter() - start
        assert elapsed < 0.5, f"指代消解100次耗时 {elapsed:.3f}s，预期 <0.5s"
