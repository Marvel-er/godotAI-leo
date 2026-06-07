"""
上下文理解引擎

负责：
1. 意图识别：判断用户是跟进、切换话题、回忆、澄清还是新话题
2. 指代消解：将"这个脚本"、"上面的报错"等指代词解析为具体实体
"""
import re
from dataclasses import dataclass
from typing import Optional
from app.models.database import Message


@dataclass
class IntentResult:
    intent_type: str  # "follow_up" | "topic_switch" | "recall" | "clarification" | "new_topic"
    needs_long_term_memory: bool
    needs_session_summary: bool
    suggested_history_count: int
    confidence: float  # 0-1


class ContextEngine:
    """意图识别与指代消解引擎"""

    # 意图识别规则
    RULE_PATTERNS = {
        "follow_up": [
            r"刚才", r"之前你说", r"接着", r"继续", r"还有呢", r"然后呢",
            r"再.*一下", r"补充", r"细化", r"展开", r"详细",
        ],
        "recall": [
            r"还记得", r"上次我们", r"之前那个", r"以前", r"曾经",
            r"历史.*对话", r"前面的", r"之前聊",
        ],
        "clarification": [
            r"什么意思", r"再解释", r"没看懂", r"不太明白",
            r"能.*再说", r"具体.*什么", r"为什么.*这样",
        ],
        "topic_switch": [
            r"换个话题", r"不聊这个", r"新问题", r"开始新的",
            r"切换.*话题", r"我问.*别的",
        ],
    }

    # 指代消解模式
    REFERENCE_PATTERNS = [
        (r"这个(脚本|文件|代码|函数|方法|节点|场景|报错|错误|问题)", "上文最近提到的{1}"),
        (r"那个(脚本|文件|代码|函数|方法|节点|场景|报错|错误|问题)", "上文最近提到的{1}"),
        (r"上面.*(?:报错|错误|代码|内容|问题)", "上一条消息中的{0}"),
        (r"它(?:的)?", "上文最近提到的核心实体"),
        (r"这里(怎么|如何|为什)", "当前上下文中的问题"),
        (r"同样.*(?:问题|方法|方式)", "与上文相同的{0}"),
    ]

    def analyze_intent(
        self, user_message: str, history: list[Message]
    ) -> IntentResult:
        """
        分析用户意图，返回记忆检索策略

        Args:
            user_message: 用户最新消息
            history: 当前会话的历史消息列表
        """
        # 默认：新话题
        result = IntentResult(
            intent_type="new_topic",
            needs_long_term_memory=True,
            needs_session_summary=True,
            suggested_history_count=6,
            confidence=0.5,
        )

        # 规则匹配
        best_score = 0
        for intent_type, patterns in self.RULE_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, user_message, re.IGNORECASE):
                    score = len(re.findall(pattern, user_message, re.IGNORECASE))
                    # 近因加权：如果历史对话较长，follow_up 的权重提高
                    if intent_type == "follow_up" and len(history) > 4:
                        score *= 1.5
                    if score > best_score:
                        best_score = score
                        result.intent_type = intent_type
                        result.confidence = min(0.9, score * 0.3)

        # 根据意图调整策略
        if result.intent_type == "follow_up":
            result.needs_long_term_memory = False
            result.needs_session_summary = True
            result.suggested_history_count = min(10, len(history))
        elif result.intent_type == "recall":
            result.needs_long_term_memory = True
            result.needs_session_summary = True
            result.suggested_history_count = 4  # 少量历史+长期记忆
        elif result.intent_type == "clarification":
            result.needs_long_term_memory = False
            result.needs_session_summary = True
            result.suggested_history_count = min(8, len(history))
        elif result.intent_type == "topic_switch":
            result.needs_long_term_memory = True
            result.needs_session_summary = True  # 保留摘要，但重置上下文焦点
            result.suggested_history_count = 0  # 不加载旧历史

        return result

    def resolve_references(
        self, user_message: str, recent_messages: list[Message]
    ) -> str:
        """
        指代消解：将代词和模糊引用解析为具体内容

        Args:
            user_message: 用户消息
            recent_messages: 最近的几条历史消息

        Returns:
            消解后的消息（如有修改），或原消息
        """
        if not recent_messages:
            return user_message

        # 尝试匹配指代模式
        for pattern, template in self.REFERENCE_PATTERNS:
            match = re.search(pattern, user_message, re.IGNORECASE)
            if not match:
                continue

            # 从上文提取上下文
            context = self._extract_context_from_history(recent_messages, match.group(0))
            if not context:
                continue

            # 生成消解注释
            resolved = '【上下文提示："' + match.group(0) + '" 指的是 "' + context + '】\n' + user_message
            return resolved

        return user_message

    def _extract_context_from_history(
        self, messages: list[Message], reference: str
    ) -> Optional[str]:
        """从历史消息中提取与指代相关的上下文"""
        # 搜索最近的消息内容
        for msg in reversed(messages[-4:]):  # 只看最近4条
            content = msg.content
            # 查找代码块中的类名/函数名
            code_blocks = re.findall(r"```(?:\w+)?\n(.*?)```", content, re.DOTALL)
            for block in code_blocks:
                # 提取类名
                class_match = re.search(r"class\s+(\w+)", block)
                if class_match:
                    return class_match.group(1)
                # 提取函数名
                func_match = re.search(r"func\s+(\w+)", block)
                if func_match:
                    return func_match.group(1)
                # 提取 extends 类型
                ext_match = re.search(r"extends\s+(\w+)", block)
                if ext_match:
                    return ext_match.group(1)

            # 查找引号中的内容（可能是节点名/脚本名）
            quoted = re.findall(r"[「「『""]([^」」』""]{2,30})[」」』""]", content)
            if quoted:
                return quoted[-1]

            # 查找代码引用标记 `NodeType`
            code_refs = re.findall(r"`(\w+(?:\.\w+)*)`", content)
            if code_refs:
                return code_refs[-1]

        return None


# 全局上下文引擎实例
context_engine = ContextEngine()
