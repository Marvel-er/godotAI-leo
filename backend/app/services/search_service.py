import asyncio
import httpx
import json
import time
import logging
from typing import Optional
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class SearchSource(Enum):
    GITHUB = "github"
    OFFICIAL_DOCS = "official_docs"
    COMMUNITY = "community"


@dataclass
class SearchResult:
    title: str
    url: str
    content: str
    source: SearchSource
    relevance_score: float = 0.0
    chapter: str = ""
    timestamp: str = ""


@dataclass
class SearchQuery:
    query: str
    keywords: list = field(default_factory=list)
    intent: str = ""
    is_knowledge_base_sufficient: bool = False


class IntentAnalyzer:
    """分析用户意图，判断是否需要触发搜索"""
    
    KNOWLEDGE_DOMAINS = {
        "gdscript": ["gdscript", "脚本", "变量", "函数", "信号", "注解"],
        "2d_development": ["2d", "sprite", "tilemap", "camera2d", "characterbody2d"],
        "3d_development": ["3d", "mesh", "light", "camera3d", "node3d"],
        "ui": ["ui", "control", "container", "theme", "布局"],
        "animation": ["动画", "animation", "tween", "keyframe"],
        "physics": ["物理", "collision", "rigidbody", "area"],
        "audio": ["音频", "audio", "sound", "music"],
        "networking": ["网络", "multiplayer", "rpc", "同步"],
        "shaders": ["着色器", "shader", "canvasitem", "spatial"],
        "performance": ["性能", "优化", "fps", "内存"],
    }
    
    def analyze_intent(self, question: str) -> SearchQuery:
        question_lower = question.lower()
        keywords = self._extract_keywords(question_lower)
        intent = self._classify_intent(question_lower, keywords)
        is_sufficient = self._is_knowledge_base_sufficient(question_lower, keywords)
        
        return SearchQuery(
            query=question,
            keywords=keywords,
            intent=intent,
            is_knowledge_base_sufficient=is_sufficient
        )
    
    def _extract_keywords(self, question: str) -> list:
        import re
        keywords = []
        
        for domain, domain_keywords in self.KNOWLEDGE_DOMAINS.items():
            for kw in domain_keywords:
                if kw in question:
                    keywords.append(kw)
        
        technical_terms = re.findall(r'\b[a-zA-Z]+\w*\b', question)
        for term in technical_terms:
            if len(term) > 3 and term.lower() not in ['what', 'when', 'where', 'which', 'how', 'the', 'and', 'for', 'with']:
                keywords.append(term.lower())
        
        return list(set(keywords))
    
    def _classify_intent(self, question: str, keywords: list) -> str:
        if any(word in question for word in ['how to', '如何实现', '怎么做', '怎样']):
            return 'implementation'
        elif any(word in question for word in ['what is', '什么是', '定义', 'explain']):
            return 'concept'
        elif any(word in question for word in ['error', 'bug', 'fix', '错误', '问题', '解决']):
            return 'troubleshooting'
        elif any(word in question for word in ['best practice', '最佳实践', 'optimize', '优化']):
            return 'optimization'
        elif any(word in question for word in ['compare', '区别', 'difference', 'vs']):
            return 'comparison'
        else:
            return 'general'
    
    def _is_knowledge_base_sufficient(self, question: str, keywords: list) -> bool:
        basic_topics = ['变量', '函数', '节点', '场景', '信号', 'export', 'onready', 
                       'ready', 'process', 'physics_process', 'move_and_slide']
        
        for topic in basic_topics:
            if topic in question.lower():
                return True
        
        if len(keywords) <= 2:
            return True
        
        return False


class GitHubSearcher:
    """GitHub项目搜索器"""
    
    BASE_URL = "https://api.github.com"
    TIMEOUT = 10
    
    async def search(self, query: str, keywords: list) -> list:
        search_terms = keywords[:5] if keywords else [query]
        search_query = " ".join(search_terms) + " godot"
        
        results = []
        
        try:
            async with httpx.AsyncClient(timeout=self.TIMEOUT) as client:
                response = await client.get(
                    f"{self.BASE_URL}/search/repositories",
                    params={
                        "q": search_query,
                        "sort": "stars",
                        "order": "desc",
                        "per_page": 5
                    },
                    headers={"Accept": "application/vnd.github.v3+json"}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    for item in data.get("items", [])[:5]:
                        results.append(SearchResult(
                            title=item.get("full_name", ""),
                            url=item.get("html_url", ""),
                            content=item.get("description", "") or "No description",
                            source=SearchSource.GITHUB,
                            relevance_score=self._calculate_github_score(item),
                            timestamp=item.get("updated_at", "")
                        ))
        except Exception as e:
            logger.error(f"GitHub搜索失败: {e}", exc_info=True)
        
        return results
    
    def _calculate_github_score(self, item: dict) -> float:
        score = 0.0
        stars = item.get("stargazers_count", 0)
        score += min(stars / 1000, 0.5)
        
        updated = item.get("updated_at", "")
        if updated:
            try:
                update_time = datetime.fromisoformat(updated.replace("Z", "+00:00"))
                days_old = (datetime.now(update_time.tzinfo) - update_time).days
                if days_old < 30:
                    score += 0.3
                elif days_old < 90:
                    score += 0.2
                elif days_old < 365:
                    score += 0.1
            except (ValueError, TypeError):
                pass
        
        if item.get("description"):
            score += 0.1
        
        return min(score, 1.0)


class OfficialDocsSearcher:
    """官方文档搜索器"""
    
    DOCS_BASE = "https://docs.godotengine.org"
    TIMEOUT = 10
    
    async def search(self, query: str, keywords: list) -> list:
        results = []
        
        search_urls = [
            f"{self.DOCS_BASE}/en/stable/search.html?q={query}",
            f"{self.DOCS_BASE}/en/stable/classes/",
        ]
        
        class_pages = await self._search_class_reference(keywords)
        results.extend(class_pages)
        
        tutorial_results = await self._search_tutorials(query, keywords)
        results.extend(tutorial_results)
        
        return results
    
    async def _search_class_reference(self, keywords: list) -> list:
        results = []
        class_keywords = ['node', 'sprite', 'camera', 'light', 'body', 'area', 
                         'animation', 'timer', 'input', 'audio', 'shader', 'material']
        
        for keyword in keywords:
            if keyword.lower() in class_keywords or any(ck in keyword.lower() for ck in class_keywords):
                class_name = keyword.capitalize()
                if not class_name[0].isupper():
                    class_name = class_name.title()
                
                results.append(SearchResult(
                    title=f"{class_name} - Godot官方文档",
                    url=f"{self.DOCS_BASE}/en/stable/classes/class_{class_name.lower()}.html",
                    content=f"查看{class_name}类的完整API文档、属性、方法和信号说明",
                    source=SearchSource.OFFICIAL_DOCS,
                    relevance_score=0.8,
                    chapter="类参考"
                ))
        
        return results
    
    async def _search_tutorials(self, query: str, keywords: list) -> list:
        results = []
        
        tutorial_mapping = {
            "2d": ("2D游戏开发教程", "/tutorials/2d/"),
            "3d": ("3D游戏开发教程", "/tutorials/3d/"),
            "gdscript": ("GDScript编程指南", "/tutorials/scripting/gdscript/"),
            "ui": ("UI系统教程", "/tutorials/ui/"),
            "animation": ("动画系统教程", "/tutorials/animation/"),
            "physics": ("物理系统教程", "/tutorials/physics/"),
            "audio": ("音频系统教程", "/tutorials/audio/"),
            "shader": ("着色器教程", "/tutorials/shaders/"),
            "network": ("网络系统教程", "/tutorials/networking/"),
            "performance": ("性能优化指南", "/tutorials/performance/"),
        }
        
        for keyword, (title, path) in tutorial_mapping.items():
            if keyword in query.lower() or keyword in " ".join(keywords).lower():
                results.append(SearchResult(
                    title=title,
                    url=f"{self.DOCS_BASE}/en/stable{path}",
                    content=f"Godot官方{title}，包含详细的步骤说明和代码示例",
                    source=SearchSource.OFFICIAL_DOCS,
                    relevance_score=0.9,
                    chapter="官方教程"
                ))
        
        return results


class CommunitySearcher:
    """技术社区搜索器"""
    
    TIMEOUT = 10
    
    COMMUNITY_SOURCES = [
        {
            "name": "Godot官方论坛",
            "url": "https://forum.godotengine.org/",
            "search_url": "https://forum.godotengine.org/search?q={query}"
        },
        {
            "name": "Godot Reddit社区",
            "url": "https://www.reddit.com/r/godot/",
            "search_url": "https://www.reddit.com/r/godot/search/?q={query}"
        },
        {
            "name": "Godot Q&A社区",
            "url": "https://godotengine.org/qa/",
            "search_url": "https://godotengine.org/qa/search?q={query}"
        },
    ]
    
    async def search(self, query: str, keywords: list) -> list:
        results = []
        search_query = " ".join(keywords[:3]) if keywords else query
        
        for source in self.COMMUNITY_SOURCES:
            try:
                results.append(SearchResult(
                    title=f"在{source['name']}中搜索",
                    url=source['search_url'].format(query=search_query),
                    content=f"在{source['name']}中查找'{query}'相关讨论",
                    source=SearchSource.COMMUNITY,
                    relevance_score=0.6,
                ))
            except Exception as e:
                logger.error(f"社区搜索失败 ({source['name']}): {e}")
        
        return results


class ResultProcessor:
    """搜索结果处理器"""
    
    def process_results(self, results: list, max_results: int = 10) -> list:
        results.sort(key=lambda r: r.relevance_score, reverse=True)
        
        seen_urls = set()
        unique_results = []
        for result in results:
            if result.url not in seen_urls and result.content:
                seen_urls.add(result.url)
                unique_results.append(result)
        
        return unique_results[:max_results]
    
    def format_results(self, results: list, original_query: str) -> str:
        if not results:
            return "抱歉，未能找到相关搜索结果。"
        
        output = f"### 搜索结果（基于查询：{original_query}）\n\n"
        output += "以下结果来自外部搜索，仅供参考，请验证准确性：\n\n"
        
        for i, result in enumerate(results, 1):
            output += f"**{i}. {result.title}**\n"
            output += f"   - 来源：{result.source.value}\n"
            output += f"   - 链接：[{result.url}]({result.url})\n"
            if result.chapter:
                output += f"   - 章节：{result.chapter}\n"
            if result.timestamp:
                output += f"   - 更新时间：{result.timestamp}\n"
            output += f"   - 摘要：{result.content}\n\n"
        
        return output


class GodotSearchEngine:
    """Godot智能搜索引擎主类"""
    
    def __init__(self):
        self.intent_analyzer = IntentAnalyzer()
        self.github_searcher = GitHubSearcher()
        self.docs_searcher = OfficialDocsSearcher()
        self.community_searcher = CommunitySearcher()
        self.result_processor = ResultProcessor()
        self.search_timeout = 15
        self.max_retries = 2
    
    async def search(self, question: str, force_search: bool = False) -> dict:
        query = self.intent_analyzer.analyze_intent(question)
        
        if query.is_knowledge_base_sufficient and not force_search:
            return {
                "need_search": False,
                "intent": query.intent,
                "message": "内置知识库可以回答此问题"
            }
        
        results = await self._execute_search(question, query.keywords)
        
        processed_results = self.result_processor.process_results(results)
        
        formatted_output = self.result_processor.format_results(processed_results, question)
        
        return {
            "need_search": True,
            "intent": query.intent,
            "keywords": query.keywords,
            "results_count": len(processed_results),
            "results": [
                {
                    "title": r.title,
                    "url": r.url,
                    "content": r.content,
                    "source": r.source.value,
                    "score": r.relevance_score,
                    "chapter": r.chapter,
                    "timestamp": r.timestamp
                }
                for r in processed_results
            ],
            "formatted_output": formatted_output
        }
    
    async def _execute_search(self, query: str, keywords: list) -> list:
        all_results = []
        tasks = []

        if keywords or query:
            tasks.append(self.github_searcher.search(query, keywords))
            tasks.append(self.docs_searcher.search(query, keywords))
            tasks.append(self.community_searcher.search(query, keywords))

        try:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            for result in results:
                if isinstance(result, list):
                    all_results.extend(result)
                elif isinstance(result, Exception):
                    logger.error(f"搜索任务执行失败: {result}")
        except asyncio.TimeoutError:
            logger.warning(f"搜索超时 ({self.search_timeout}s)")
        except Exception as e:
            logger.error(f"搜索执行失败: {e}", exc_info=True)

        return all_results


search_engine = GodotSearchEngine()
