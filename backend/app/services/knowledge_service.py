import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
from pathlib import Path
from collections import OrderedDict
from functools import lru_cache
from cachetools import TTLCache
import asyncio
import json
import math
import time
import logging

from app.config import settings
from app.core.godot_knowledge import GODOT_KNOWLEDGE_BASE, GDSCRIPT_PATTERNS, ADDITIONAL_GODOT_4_FOR_BEGINNERS

logger = logging.getLogger(__name__)


RANKING_WEIGHTS = {
    "semantic_similarity": 0.50,
    "tutorial_priority": 0.15,
    "recency": 0.10,
    "technical_depth": 0.15,
    "keyword_match": 0.10
}

TUTORIAL_PRIORITY_IDS = {
    "editor_interface", "resource_system", "tilemap_system", "camera_2d",
    "scene_management", "pathfinding", "lighting_shadows", "particle_system",
    "game_architecture", "beginner_workflow", "advanced_state_machine",
    "multiplayer_sync_optimization", "network_latency_reduction",
    "advanced_physics", "advanced_ai_behavior", "advanced_rendering",
    "advanced_save_system",
    # Cookbook entries
    "cookbook_gdscript_advanced", "cookbook_vulkan_rendering", "cookbook_shaders_enhanced",
    "cookbook_audio_system", "cookbook_physics_2d_3d", "cookbook_tilemap_system",
    "cookbook_blender_import", "cookbook_animation_editor", "cookbook_multiplayer"
}

TECHNICAL_DEPTH_LEVELS = {
    "高级架构": 1.0, "网络优化": 1.0, "高级物理": 1.0,
    "AI系统": 1.0, "渲染优化": 1.0, "数据管理": 0.9,
    "代码模式": 0.8, "性能优化": 0.8, "着色器": 0.8,
    "网络": 0.7, "物理系统": 0.6, "场景系统": 0.5,
    "编辑器": 0.4, "入门指南": 0.3, "项目管理": 0.3,
    # Cookbook categories
    "GDScript高级": 1.0, "渲染技术": 1.0, "着色器技术": 0.95,
    "音频系统": 0.85, "TileMap系统": 0.85, "资源导入": 0.8,
    "动画系统": 0.85, "多人游戏": 0.9,
}

QUERY_KEYWORD_MAP = {
    "状态机": ["状态机", "state machine", "state", "hsm", "behavior"],
    "多人": ["多人", "multiplayer", "同步", "sync", "network", "网络"],
    "延迟": ["延迟", "latency", "lag", "rtt", "ping"],
    "物理": ["物理", "physics", "碰撞", "collision", "rigidbody"],
    "AI": ["ai", "人工智能", "行为树", "behavior tree", "寻路", "pathfinding"],
    "渲染": ["渲染", "rendering", "shader", "着色器", "光照", "lighting"],
    "存档": ["存档", "save", "load", "加载", "数据", "data"],
    "优化": ["优化", "optimization", "performance", "性能", "fps"],
    # Cookbook keywords
    "音频": ["音频", "音效", "音乐", "audio", "sound", "music", "总线", "bus"],
    "TileMap": ["tilemap", "tileset", "瓦片", "terrain", "tile"],
    "Blender": ["blender", "gltf", "glb", "导入", "import", "骨骼", "skeleton"],
    "动画": ["动画", "animation", "animationplayer", "animationtree", "tween", "关键帧"],
    "GDScript": ["gdscript", "await", "lambda", "callable", "export", "注解", "协程"],
    "着色器": ["shader", "着色器", "canvasitem", "spatial", "pbr", "溶解", "particle"],
    "Vulkan": ["vulkan", "forward+", "mobile渲染", "ssao", "ssr", "sdfgi", "compute"],
}


class KnowledgeService:
    MAX_QUERY_CACHE_SIZE = 1000
    CACHE_TTL = 3600  # 1小时缓存过期

    def __init__(self):
        self.client = None
        self.collection = None
        self._initialized = False
        self._initializing = False
        self._knowledge_index = {}
        self._query_hit_count: OrderedDict = OrderedDict()
        self._search_cache = TTLCache(maxsize=500, ttl=self.CACHE_TTL)
        self._context_cache = TTLCache(maxsize=200, ttl=self.CACHE_TTL)

    async def _ensure_initialized_async(self):
        """异步懒加载初始化"""
        if self._initialized:
            return
        if self._initializing:
            # 等待初始化完成
            while self._initializing:
                await asyncio.sleep(0.1)
            return
        
        self._initializing = True
        try:
            await asyncio.to_thread(self._sync_initialize)
            self._initialized = True
            logger.info("知识库异步初始化完成")
        except Exception as e:
            logger.error(f"知识库异步初始化失败: {e}", exc_info=True)
            self.collection = None
        finally:
            self._initializing = False

    def _sync_initialize(self):
        """同步初始化（在线程池中执行）"""
        self.client = chromadb.PersistentClient(
            path=settings.CHROMADB_PATH,
            settings=Settings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name=settings.KNOWLEDGE_BASE_COLLECTION,
            metadata={"hnsw:space": "cosine"}
        )
        if self.collection.count() == 0:
            self._populate_knowledge_base()
        self._build_knowledge_index()

    def _ensure_initialized(self):
        """同步版本的初始化（兼容旧代码）"""
        if self._initialized:
            return
        self._initialized = True
        try:
            self._sync_initialize()
        except Exception as e:
            logger.error(f"知识库初始化失败: {e}", exc_info=True)
            self.collection = None

    def _build_knowledge_index(self):
        for item in GODOT_KNOWLEDGE_BASE:
            self._knowledge_index[item["id"]] = item
        for item in ADDITIONAL_GODOT_4_FOR_BEGINNERS:
            self._knowledge_index[item["id"]] = item

    def _record_query_hit(self, knowledge_id: str):
        self._query_hit_count[knowledge_id] = self._query_hit_count.get(knowledge_id, 0) + 1
        if len(self._query_hit_count) > self.MAX_QUERY_CACHE_SIZE:
            self._query_hit_count.popitem(last=False)

    def _init_collection(self):
        try:
            self.collection = self.client.get_or_create_collection(
                name=settings.KNOWLEDGE_BASE_COLLECTION,
                metadata={"hnsw:space": "cosine"}
            )
            if self.collection.count() == 0:
                self._populate_knowledge_base()
        except Exception as e:
            logger.error(f"初始化知识库失败: {e}", exc_info=True)
            self.collection = None

    def _populate_knowledge_base(self):
        documents = []
        metadatas = []
        ids = []

        for item in GODOT_KNOWLEDGE_BASE:
            documents.append(item["content"])
            metadatas.append({
                "id": item["id"],
                "category": item["category"],
                "title": item["title"],
                "keywords": json.dumps(item["keywords"], ensure_ascii=False)
            })
            ids.append(item["id"])

        for pattern_name, pattern_code in GDSCRIPT_PATTERNS.items():
            documents.append(pattern_code)
            metadatas.append({
                "id": f"pattern_{pattern_name}",
                "category": "代码模式",
                "title": f"{pattern_name}代码模式",
                "keywords": json.dumps([pattern_name, "代码", "模式", "示例"], ensure_ascii=False)
            })
            ids.append(f"pattern_{pattern_name}")

        for item in ADDITIONAL_GODOT_4_FOR_BEGINNERS:
            documents.append(item["content"])
            metadatas.append({
                "id": item["id"],
                "category": item["category"],
                "title": item["title"],
                "keywords": json.dumps(item["keywords"], ensure_ascii=False)
            })
            ids.append(item["id"])

        if documents:
            try:
                self.collection.add(
                    documents=documents,
                    metadatas=metadatas,
                    ids=ids
                )
            except Exception as e:
                logger.error(f"导入知识库数据失败: {e}", exc_info=True)
                self.collection = None

    async def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """异步搜索，支持缓存"""
        await self._ensure_initialized_async()
        
        if not self.collection:
            return []

        # 检查缓存
        cache_key = f"{query}:{top_k}"
        if cache_key in self._search_cache:
            logger.debug(f"缓存命中: {query[:50]}...")
            return self._search_cache[cache_key]

        try:
            results = await asyncio.to_thread(
                self.collection.query,
                query_texts=[query],
                n_results=min(top_k * 2, self.collection.count())
            )

            search_results = []
            if results and results["documents"] and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    metadata = results["metadatas"][0][i] if results["metadatas"] else {}
                    distance = results["distances"][0][i] if results["distances"] else 0
                    knowledge_id = metadata.get("id", "")
                    
                    semantic_score = 1 - distance
                    tutorial_score = 1.0 if knowledge_id in TUTORIAL_PRIORITY_IDS else 0.3
                    recency_score = 0.8
                    category = metadata.get("category", "")
                    depth_score = TECHNICAL_DEPTH_LEVELS.get(category, 0.5)
                    
                    keyword_score = self._calculate_keyword_match(query, metadata)
                    
                    final_score = (
                        RANKING_WEIGHTS["semantic_similarity"] * semantic_score +
                        RANKING_WEIGHTS["tutorial_priority"] * tutorial_score +
                        RANKING_WEIGHTS["recency"] * recency_score +
                        RANKING_WEIGHTS["technical_depth"] * depth_score +
                        RANKING_WEIGHTS["keyword_match"] * keyword_score
                    )
                    
                    search_results.append({
                        "content": doc,
                        "metadata": metadata,
                        "score": final_score,
                        "semantic_score": semantic_score,
                        "tutorial_score": tutorial_score,
                        "depth_score": depth_score,
                        "keyword_score": keyword_score,
                    })

            search_results.sort(key=lambda x: x["score"], reverse=True)
            
            for result in search_results[:top_k]:
                self._record_query_hit(result["metadata"].get("id", ""))

            final_results = search_results[:top_k]
            
            # 缓存结果
            self._search_cache[cache_key] = final_results
            logger.debug(f"缓存写入: {query[:50]}...")

            return final_results
        except Exception as e:
            logger.error(f"知识库搜索失败: {e}", exc_info=True)
            return []

    def _calculate_keyword_match(self, query: str, metadata: Dict) -> float:
        query_lower = query.lower()
        keywords_str = metadata.get("keywords", "[]")
        try:
            keywords = json.loads(keywords_str) if isinstance(keywords_str, str) else keywords_str
        except (json.JSONDecodeError, TypeError):
            keywords = []
        
        if not keywords:
            return 0.5
        
        max_score = 0.0
        for topic, topic_keywords in QUERY_KEYWORD_MAP.items():
            topic_match = sum(1 for kw in topic_keywords if kw.lower() in query_lower) / len(topic_keywords)
            if topic_match > 0:
                keyword_match = sum(1 for kw in keywords if any(tk in kw.lower() for tk in topic_keywords))
                keyword_score = keyword_match / len(keywords) if keywords else 0
                max_score = max(max_score, (topic_match + keyword_score) / 2)
        
        return max_score if max_score > 0 else 0.5

    async def get_relevant_context(self, query: str, max_tokens: int = 2000) -> str:
        """获取相关上下文，支持缓存"""
        # 检查缓存
        cache_key = f"{query}:{max_tokens}"
        if cache_key in self._context_cache:
            logger.debug(f"上下文缓存命中: {query[:50]}...")
            return self._context_cache[cache_key]

        results = await self.search(query, top_k=3)

        context_parts = []
        current_length = 0

        for result in results:
            content = result["content"]
            title = result["metadata"].get("title", "")
            category = result["metadata"].get("category", "")
            score = result.get("score", 0)
            semantic_score = result.get("semantic_score", 0)
            tutorial_score = result.get("tutorial_score", 0)
            depth_score = result.get("depth_score", 0)

            confidence_label = "高置信度" if score > 0.85 else "中等置信度" if score > 0.7 else "低置信度"
            
            score_details = f"语义:{semantic_score:.2f}, 教程:{tutorial_score:.2f}, 深度:{depth_score:.2f}"

            # 截断过长的单条内容，确保至少能放入一条结果
            max_entry_content = min(len(content), max_tokens - 200)
            if max_entry_content > 0 and len(content) > max_entry_content:
                content = content[:max_entry_content] + "..."

            entry = f"【{category}】{title} (置信度: {confidence_label}, 综合相关度: {score:.2f}, 评分详情: {score_details})\n{content}"

            if current_length + len(entry) < max_tokens:
                context_parts.append(entry)
                current_length += len(entry)
            else:
                break

        result = "\n\n---\n\n".join(context_parts)
        
        # 缓存结果
        self._context_cache[cache_key] = result
        logger.debug(f"上下文缓存写入: {query[:50]}...")

        return result

    async def get_code_pattern(self, pattern_name: str) -> Optional[str]:
        if pattern_name in GDSCRIPT_PATTERNS:
            return GDSCRIPT_PATTERNS[pattern_name]

        results = await self.search(pattern_name, top_k=1)
        if results and results[0]["metadata"].get("category") == "代码模式":
            return results[0]["content"]

        return None

    def get_all_categories(self) -> List[str]:
        categories = set()
        for item in GODOT_KNOWLEDGE_BASE:
            categories.add(item["category"])
        for item in ADDITIONAL_GODOT_4_FOR_BEGINNERS:
            categories.add(item["category"])
        categories.add("代码模式")
        return sorted(list(categories))

    async def get_by_category(self, category: str) -> List[Dict[str, Any]]:
        results = []
        for item in GODOT_KNOWLEDGE_BASE:
            if item["category"] == category:
                results.append({
                    "id": item["id"],
                    "title": item["title"],
                    "category": item["category"]
                })
        for item in ADDITIONAL_GODOT_4_FOR_BEGINNERS:
            if item["category"] == category:
                results.append({
                    "id": item["id"],
                    "title": item["title"],
                    "category": item["category"]
                })
        return results

    def clear_cache(self):
        """清除所有缓存"""
        self._search_cache.clear()
        self._context_cache.clear()
        logger.info("知识库缓存已清除")

    def get_cache_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        return {
            "search_cache_size": len(self._search_cache),
            "search_cache_maxsize": self._search_cache.maxsize,
            "context_cache_size": len(self._context_cache),
            "context_cache_maxsize": self._context_cache.maxsize,
            "cache_ttl": self.CACHE_TTL
        }


try:
    knowledge_service = KnowledgeService()
except Exception as e:
    logger.error(f"知识库服务初始化失败 (知识库功能暂不可用): {e}", exc_info=True)
    class FallbackKnowledgeService:
        async def search(self, *a, **k): return []
        async def get_relevant_context(self, *a, **k): return ""
        async def get_code_pattern(self, *a, **k): return None
        def get_all_categories(self): return []
        async def get_by_category(self, *a, **k): return []
    knowledge_service = FallbackKnowledgeService()
