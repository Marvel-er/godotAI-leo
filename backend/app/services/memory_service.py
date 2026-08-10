"""
三层记忆管理核心服务

架构：
  - 工作记忆：当前会话最近 N 轮原始消息（直接从 Message 表取）
  - 会话记忆：对话的结构化摘要（ConversationSummary 表）
  - 长期记忆：跨会话的用户偏好/知识（UserMemory 表 + ChromaDB 向量索引）
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from datetime import datetime, timezone, timedelta
from typing import Optional
import logging
import json
import asyncio

from app.models.database import Conversation, Message, ConversationSummary, UserMemory
from app.config import settings
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

# ChromaDB 集成
try:
    import chromadb
    from chromadb.config import Settings
    HAS_CHROMADB = True
except ImportError:
    HAS_CHROMADB = False
    logger.warning("ChromaDB 不可用，长期记忆将使用关键词匹配模式")

# 摘要生成提示词（轻量，专门用于提取关键信息）
SUMMARY_PROMPT = """请将以下对话片段总结为300字以内的结构化摘要。

输出格式（JSON）：
{
  "summary": "对话摘要文本",
  "key_topics": ["话题1", "话题2"],
  "unresolved": "未解决问题（无则填'无'）",
  "key_entities": ["实体1", "实体2"]
}

要求：
- 保留用户的核心意图和助手的核心结论
- 提取代码中涉及的类名、函数名、引擎API名作为 key_entities
- 标注用户使用的引擎版本（如有提及）
- 忽略简单的感谢、确认等闲聊内容

对话内容：
"""

# 长期记忆提取提示词
MEMORY_EXTRACTION_PROMPT = """从以下对话摘要中提取值得持久化的用户信息。

输出格式（JSON数组）：
[
  {"type": "preference", "content": "用户偏好描述", "importance": 0.5},
  {"type": "fact", "content": "事实信息描述", "importance": 0.5},
  {"type": "skill_level", "content": "技能水平描述", "importance": 0.5},
  {"type": "project", "content": "项目相关信息", "importance": 0.5}
]

类型说明：
- preference: 用户习惯、偏好（命名风格、引擎版本等）
- fact: 用户项目的具体信息（类名、场景结构等）
- skill_level: 用户对某技术领域的熟练程度
- project: 用户正在开发的游戏/项目类型

importance 取值 0.1-1.0，根据信息的重要性和持久性判断：
- 引擎版本、项目名称: 0.8-1.0
- 代码风格偏好: 0.5-0.7
- 临时性问题: 0.1-0.3

摘要：
"""


class MemoryService:
    """三层记忆管理服务"""

    def __init__(self, llm_service: LLMService):
        self.llm = llm_service
        self._chroma_client = None
        self._memory_collection = None
        self._init_lock = asyncio.Lock()

    async def _ensure_chromadb(self):
        """懒加载 ChromaDB 集合"""
        if not HAS_CHROMADB:
            return
        if self._memory_collection is not None:
            return
        async with self._init_lock:
            if self._memory_collection is not None:
                return
            try:
                self._chroma_client = await asyncio.to_thread(
                    lambda: chromadb.PersistentClient(
                        path=settings.CHROMADB_PATH,
                        settings=Settings(anonymized_telemetry=False)
                    )
                )
                self._memory_collection = await asyncio.to_thread(
                    lambda: self._chroma_client.get_or_create_collection(
                        name="user_memories",
                        metadata={"hnsw:space": "cosine"}
                    )
                )
                logger.info("ChromaDB 用户记忆集合已初始化")
            except Exception as e:
                logger.warning(f"ChromaDB 用户记忆集合初始化失败: {e}")
                self._memory_collection = None

    # ==================== 会话摘要 ====================

    async def maybe_generate_summary(
        self, db: AsyncSession, conversation_id: str
    ) -> Optional[ConversationSummary]:
        """条件触发：当未覆盖的新消息数 >= 阈值时生成/更新摘要"""
        if not settings.MEMORY_ENABLED:
            return None

        # 获取当前会话的所有消息，按时间排序
        result = await db.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at)
        )
        all_messages = result.scalars().all()
        if not all_messages:
            return None

        # 获取已有摘要
        summary_result = await db.execute(
            select(ConversationSummary)
            .where(ConversationSummary.conversation_id == conversation_id)
            .order_by(ConversationSummary.message_range_end.desc())
        )
        existing = summary_result.scalars().first()

        # 计算未覆盖的新消息数
        covered_end = existing.message_range_end if existing else 0
        new_msg_count = len(all_messages) - covered_end

        if new_msg_count < settings.MEMORY_SUMMARY_TRIGGER_COUNT:
            return None

        # 获取需要摘要的消息（增量：只摘要新增部分）
        new_messages = all_messages[covered_end:]
        conversation_text = self._format_messages_for_summary(new_messages)

        try:
            summary_data = await self._call_llm_for_summary(conversation_text)
        except Exception as e:
            logger.warning(f"会话摘要生成失败 (conversation={conversation_id}): {e}")
            return None

        if not summary_data:
            return None

        # 保存摘要（增量覆盖模式）
        summary = ConversationSummary(
            conversation_id=conversation_id,
            summary_text=summary_data.get("summary", ""),
            key_topics=json.dumps(summary_data.get("key_topics", [])),
            message_range_start=covered_end + 1,
            message_range_end=len(all_messages),
            token_count=len(summary_data.get("summary", "")) // 4,
        )
        db.add(summary)
        await db.commit()

        logger.info(
            f"会话摘要已生成: conversation={conversation_id}, "
            f"range={summary.message_range_start}-{summary.message_range_end}, "
            f"topics={summary_data.get('key_topics', [])}"
        )
        return summary

    async def get_session_memory(
        self, db: AsyncSession, conversation_id: str
    ) -> Optional[str]:
        """获取当前会话的最新摘要文本，用于注入上下文"""
        if not settings.MEMORY_ENABLED:
            return None

        result = await db.execute(
            select(ConversationSummary.summary_text)
            .where(ConversationSummary.conversation_id == conversation_id)
            .order_by(ConversationSummary.updated_at.desc())
            .limit(1)
        )
        row = result.first()
        return row[0] if row else None

    # ==================== 长期记忆 ====================

    async def extract_and_store_memories(
        self, db: AsyncSession, user_id: str, conversation_id: str
    ) -> list[UserMemory]:
        """对话结束后从摘要中提取长期记忆"""
        if not settings.MEMORY_ENABLED:
            return []

        # 获取最新摘要
        result = await db.execute(
            select(ConversationSummary)
            .where(ConversationSummary.conversation_id == conversation_id)
            .order_by(ConversationSummary.updated_at.desc())
            .limit(1)
        )
        summary = result.scalars().first()
        if not summary or not summary.summary_text:
            return []

        try:
            memories_data = await self._call_llm_for_memory_extraction(summary.summary_text)
        except Exception as e:
            logger.warning(f"长期记忆提取失败 (user={user_id}): {e}")
            return []

        saved = []
        for mem in memories_data:
            content = mem.get("content", "").strip()
            if not content or len(content) < 5:
                continue

            # 去重检查：相同内容不重复存储
            dup_result = await db.execute(
                select(UserMemory)
                .where(
                    UserMemory.user_id == user_id,
                    UserMemory.content == content,
                )
            )
            if dup_result.scalars().first():
                continue

            memory = UserMemory(
                user_id=user_id,
                memory_type=mem.get("type", "fact"),
                content=content,
                importance=float(mem.get("importance", 0.5)),
            )
            db.add(memory)
            saved.append(memory)

        if saved:
            await db.commit()

            # 异步存入 ChromaDB（向量索引）
            await self._ensure_chromadb()
            if self._memory_collection:
                try:
                    chroma_ids = [m.id for m in saved]
                    chroma_texts = [m.content for m in saved]
                    chroma_metadatas = [
                        {"user_id": user_id, "memory_type": m.memory_type,
                         "importance": m.importance, "created_at": str(m.created_at)}
                        for m in saved
                    ]
                    await asyncio.to_thread(
                        lambda: self._memory_collection.add(
                            ids=chroma_ids,
                            documents=chroma_texts,
                            metadatas=chroma_metadatas,
                        )
                    )
                    logger.info(f"ChromaDB 记忆向量已存储: count={len(saved)}")
                except Exception as e:
                    logger.warning(f"ChromaDB 记忆向量存储失败: {e}")

            logger.info(f"长期记忆已存储: user={user_id}, count={len(saved)}")

        return saved

    async def retrieve_relevant_memories(
        self, db: AsyncSession, user_id: str, query: str
    ) -> list[dict]:
        """检索最相关的长期记忆（ChromaDB 语义搜索 + 重要性排序）"""
        if not settings.MEMORY_ENABLED:
            return []

        # 优先尝试 ChromaDB 语义搜索
        await self._ensure_chromadb()
        if self._memory_collection:
            try:
                results = await asyncio.to_thread(
                    lambda: self._memory_collection.query(
                        query_texts=[query],
                        n_results=settings.MEMORY_LONG_TERM_TOP_K * 3,
                        where={"user_id": user_id},
                    )
                )
                chroma_ids = results.get("ids", [[]])[0]
                chroma_distances = results.get("distances", [[]])[0]
                chroma_metadatas = results.get("metadatas", [[]])[0]
                chroma_documents = results.get("documents", [[]])[0]

                if chroma_ids:
                    # 更新访问计数
                    scored = []
                    for i, mem_id in enumerate(chroma_ids):
                        similarity = 1.0 - chroma_distances[i] if chroma_distances else 0.5
                        metadata = chroma_metadatas[i] if chroma_metadatas else {}
                        importance = metadata.get("importance", 0.5)
                        content = chroma_documents[i] if i < len(chroma_documents) else ""
                        memory_type = metadata.get("memory_type", "fact")

                        # 组合评分：语义相似度 0.4 + 重要性 0.4 + 类型权重 0.2
                        type_boost = {"preference": 0.8, "project": 0.9, "skill_level": 0.6, "fact": 0.5}
                        score = similarity * 0.4 + importance * 0.4 + type_boost.get(memory_type, 0.5) * 0.2
                        scored.append((score, mem_id, content, memory_type, importance))

                    scored.sort(key=lambda x: x[0], reverse=True)

                    # 更新 SQLite 访问计数
                    results_out = []
                    for score, mem_id, content, mem_type, importance in scored[:settings.MEMORY_LONG_TERM_TOP_K]:
                        await db.execute(
                            update(UserMemory)
                            .where(UserMemory.id == mem_id)
                            .values(
                                access_count=UserMemory.access_count + 1,
                                last_accessed=datetime.now(timezone.utc).replace(tzinfo=None),
                            )
                        )
                        results_out.append({
                            "type": mem_type,
                            "content": content,
                            "importance": importance,
                        })

                    if results_out:
                        await db.commit()
                    return results_out
            except Exception as e:
                logger.warning(f"ChromaDB 检索失败，回退到关键词匹配: {e}")

        # 回退：关键词匹配 + 重要性排序
        return await self._fallback_keyword_retrieve(db, user_id, query)

    async def _fallback_keyword_retrieve(
        self, db: AsyncSession, user_id: str, query: str
    ) -> list[dict]:
        """关键词匹配回退方案"""
        result = await db.execute(
            select(UserMemory)
            .where(UserMemory.user_id == user_id)
            .order_by(UserMemory.importance.desc(), UserMemory.access_count.desc())
            .limit(20)
        )
        all_memories = result.scalars().all()
        if not all_memories:
            return []

        query_lower = query.lower()
        scored = []
        for mem in all_memories:
            content_lower = mem.content.lower()
            score = 0.0
            for word in query_lower.split():
                if len(word) >= 2 and word in content_lower:
                    score += 1.0
            score *= (0.5 + mem.importance)
            if mem.last_accessed:
                days_ago = (datetime.now(timezone.utc) - mem.last_accessed).days
                score *= max(0.3, 1.0 - days_ago / settings.MEMORY_IMPORTANCE_DECAY_DAYS)
            if score > 0:
                scored.append((score, mem))

        scored.sort(key=lambda x: x[0], reverse=True)
        results = []
        for score, mem in scored[:settings.MEMORY_LONG_TERM_TOP_K]:
            mem.access_count += 1
            mem.last_accessed = datetime.now(timezone.utc).replace(tzinfo=None)
            results.append({
                "type": mem.memory_type,
                "content": mem.content,
                "importance": mem.importance,
            })
        if results:
            await db.commit()
        return results

    # ==================== 工作记忆 ====================

    async def get_working_memory(
        self, db: AsyncSession, conversation_id: str
    ) -> list[dict]:
        """获取工作记忆：最近 N 轮原始消息"""
        max_count = settings.MEMORY_MAX_WORKING_MESSAGES * 2  # user+assistant 各算1条
        result = await db.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(max_count)
        )
        messages = result.scalars().all()
        messages.reverse()  # 回到升序
        return [{"role": msg.role, "content": msg.content} for msg in messages]

    # ==================== 上下文窗口构建 ====================

    def build_context_system_message(
        self,
        session_summary: Optional[str],
        long_term_memories: list[dict],
        model_identity: str,
    ) -> str:
        """构建系统消息，包含记忆层"""
        prompt = settings.SYSTEM_PROMPT

        # 长期记忆层
        if long_term_memories:
            mem_text = "\n\n## 用户记忆（基于历史对话）\n"
            for i, mem in enumerate(long_term_memories):
                mem_text += f"{i+1}. [{mem['type']}] {mem['content']}\n"
            prompt += mem_text

        # 会话摘要层
        if session_summary:
            prompt += f"\n\n## 当前会话上下文\n{session_summary}\n"

        # 模型身份
        if model_identity:
            prompt += model_identity

        return prompt

    # ==================== 辅助方法 ====================

    def _format_messages_for_summary(self, messages: list[Message]) -> str:
        parts = []
        for msg in messages:
            role = "用户" if msg.role == "user" else "助手"
            # 截断超长消息以提高摘要质量
            content = msg.content[:2000] if len(msg.content) > 2000 else msg.content
            parts.append(f"【{role}】{content}")
        return "\n\n".join(parts)

    async def _call_llm_for_summary(self, conversation_text: str) -> Optional[dict]:
        """使用轻量模型生成摘要"""
        prompt = SUMMARY_PROMPT + "\n" + conversation_text
        try:
            # 使用非流式调用获取完整响应
            response = ""
            async for chunk in self.llm.chat(
                messages=[{"role": "user", "content": prompt}],
                user_id=None,  # 系统调用，无需 user_id
                provider_name=None,  # 使用默认 provider
                temperature=0.3,
                max_tokens=600,
                stream=False,
            ):
                response += chunk

            # 提取 JSON
            return self._parse_json_response(response)
        except Exception as e:
            logger.warning(f"摘要 LLM 调用失败: {e}")
            return None

    async def _call_llm_for_memory_extraction(self, summary_text: str) -> list[dict]:
        """从摘要中提取长期记忆"""
        prompt = MEMORY_EXTRACTION_PROMPT + summary_text
        try:
            response = ""
            async for chunk in self.llm.chat(
                messages=[{"role": "user", "content": prompt}],
                user_id=None,
                provider_name=None,
                temperature=0.3,
                max_tokens=500,
                stream=False,
            ):
                response += chunk

            data = self._parse_json_response(response)
            return data if isinstance(data, list) else [data] if data else []
        except Exception as e:
            logger.warning(f"记忆提取 LLM 调用失败: {e}")
            return []

    def _parse_json_response(self, response: str) -> Optional[dict]:
        """从 LLM 响应中解析 JSON"""
        response = response.strip()

        # 如果响应是错误消息（以"错误："开头），直接返回 None
        if response.startswith("错误：") or response.startswith("error:"):
            logger.warning(f"LLM 返回错误响应，跳过JSON解析: {response[:200]}")
            return None

        # 尝试找到 JSON 块
        if "```json" in response:
            start = response.index("```json") + 7
            end = response.index("```", start)
            response = response[start:end]
        elif "```" in response:
            start = response.index("```") + 3
            end = response.index("```", start)
            response = response[start:end]
        # 找第一个 { 或 [
        for char in ("{", "["):
            if char in response:
                start = response.index(char)
                response = response[start:]
                break
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            logger.warning(f"JSON 解析失败: {response[:200]}")
            return None
