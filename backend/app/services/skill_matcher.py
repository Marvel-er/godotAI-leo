import logging
import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

@dataclass
class SkillMatchResult:
    skill_name: str
    skill_description: str
    instructions: str
    relevance_score: float
    matched_keywords: List[str] = field(default_factory=list)


SKILL_TRIGGER_MAP: Dict[str, Dict] = {
    "gdscript-assistant": {
        "keywords": [
            "gdscript", "gd script", "脚本", "代码", "语法", "signal", "信号",
            "await", "yield", "协程", "类型", "注解", "export", "@export",
            "onready", "@onready", "class_name", "extends", "继承",
            "lambda", "callable", "函数", "变量", "数组", "字典",
            "for循环", "while", "if判断", "match", "枚举", "enum",
            "静态类型", "类型推断", "类型转换", "字符串", "正则",
            "调试", "print", "断点", "错误处理", "try", "catch"
        ],
        "weight": 1.0,
        "category_boost": ["gdscript", "代码", "编程", "脚本"]
    },
    "godot-3d-expert": {
        "keywords": [
            "3d", "3d开发", "mesh", "网格", "材质", "material", "光照", "light",
            "directional", "omni", "spot", "阴影", "shadow", "camera3d", "相机",
            "node3d", "transform", "变换", "旋转", "position", "scale",
            "环境", "worldenvironment", "天空", "sky", "雾", "fog",
            "gizmo", "骨骼", "skeleton", "动画树", "animationtree",
            "碰撞", "collision", "rigidbody", "刚体", "characterbody3d",
            "物理", "physics", "关节", "joint", "vehicle", "载具",
            "地形", "terrain", "water", "水面", "粒子", "particle",
            "全局光照", "gi", "voxelgi", "sdfgi", "lightmap", "烘焙",
            "lod", "遮挡剔除", "occlusion", "性能优化3d"
        ],
        "weight": 1.0,
        "category_boost": ["3d", "三维", "模型", "网格"]
    },
    "godot-performance": {
        "keywords": [
            "性能", "优化", "performance", "fps", "帧率", "卡顿", "掉帧",
            "profiler", "分析器", "监控", "内存", "memory", "泄漏", "leak",
            "对象池", "pool", "批处理", "batch", "绘制调用", "draw call",
            "多线程", "thread", "异步", "async", "资源加载", "preload",
            "culling", "剔除", "occlusion", "visibility", "可见性",
            "gc", "垃圾回收", "引用计数", "refcount",
            "优化建议", "性能瓶颈", "瓶颈分析"
        ],
        "weight": 1.0,
        "category_boost": ["性能", "优化", "速度"]
    },
    "godot-ui-designer": {
        "keywords": [
            "ui", "界面", "布局", "layout", "控件", "control", "button", "按钮",
            "label", "标签", "text", "文本", "输入框", "lineedit", "textedit",
            "容器", "container", "hbox", "vbox", "grid", "margin",
            "锚点", "anchor", "主题", "theme", "stylebox", "字体", "font",
            "响应式", "responsive", "自适应", "分辨率", "dpi",
            "菜单", "menu", "弹窗", "popup", "对话框", "dialog",
            "滚动", "scroll", "列表", "list", "树形", "tree",
            "进度条", "progressbar", "滑块", "slider", "下拉框", "option",
            "tooltip", "提示", "通知", "notification"
        ],
        "weight": 1.0,
        "category_boost": ["ui", "界面", "布局", "控件"]
    },
    "godot-animator": {
        "keywords": [
            "动画", "animation", "animationplayer", "关键帧", "keyframe",
            "tween", "补间", "缓动", "easing", "插值", "interpolate",
            "animationtree", "状态机", "blend", "混合", "过渡", "transition",
            "animatedsprite", "帧动画", "sprite", "精灵",
            "骨骼动画", "skeleton", "bone", "ik", "反向运动",
            "动画蓝图", "根运动", "root motion",
            "粒子动画", "gpu粒子", "cpuparticles",
            "程序动画", "procedural"
        ],
        "weight": 1.0,
        "category_boost": ["动画", "animation", "移动效果"]
    },
    "godot-multiplayer": {
        "keywords": [
            "多人", "多人游戏", "multiplayer", "网络", "network", "联网",
            "rpc", "远程调用", "同步", "sync", "authority", "权威",
            "服务器", "server", "客户端", "client", "p2p", "对等",
            "延迟", "latency", "ping", "补偿", "prediction", "预测",
            "房间", "room", "大厅", "lobby", "匹配", "matchmaking",
            "scene_multiplayer", "enet", "websocket", "webrtc",
            "反作弊", "anticheat", "加密", "encryption"
        ],
        "weight": 1.0,
        "category_boost": ["多人", "网络", "联网"]
    },
    "godot-shader": {
        "keywords": [
            "着色器", "shader", "shadermaterial", "glsl", "渲染",
            "顶点", "vertex", "片段", "fragment", "uniform", "varying",
            "canvas_item", "spatial", "后处理", "postprocess",
            "法线", "normal", "贴图", "texture", "uv", "纹理",
            "水面效果", "溶解", "dissolve", "描边", "outline",
            "辉光", "glow", "bloom", "色差", "chromatic",
            "噪声", "noise", "程序化纹理", "卡通", "toon", "cel",
            "阴影", "shadow", "体积光", "volumetric",
            "自定义着色器", "visual shader", "可视化着色器"
        ],
        "weight": 1.0,
        "category_boost": ["着色器", "shader", "渲染效果"]
    },
    "godot-plugin-dev": {
        "keywords": [
            "插件", "plugin", "editorplugin", "编辑器扩展", "addon",
            "@tool", "tool脚本", "编辑器工具", "自定义inspector",
            "自定义节点", "custom node", "自定义资源", "custom resource",
            "dock", "面板", "编辑器ui", "editorui",
            "导入插件", "import", "导出插件", "export",
            "gdextension", "c++扩展", "native", "原生",
            "资产库", "asset library", "发布插件"
        ],
        "weight": 1.0,
        "category_boost": ["插件", "plugin", "编辑器"]
    },
    "godot-advanced-architecture": {
        "keywords": [
            "架构", "architecture", "设计模式", "design pattern",
            "ecs", "组件", "composition", "组合模式", "继承",
            "依赖注入", "di", "控制反转", "ioc",
            "状态机", "state machine", "有限状态机", "fsm", "行为树",
            "观察者", "observer", "事件驱动", "event driven",
            "命令模式", "command", "单例", "singleton", "autoload",
            "分层架构", "layered", "mvc", "mvvm",
            "数据驱动", "data driven", "resource", "资源系统",
            "解耦", "decouple", "模块化", "modular",
            "大型项目", "scalable", "可扩展", "维护性"
        ],
        "weight": 1.0,
        "category_boost": ["架构", "设计模式", "大型项目"]
    },
    "godot-beginners-guide": {
        "keywords": [
            "入门", "新手", "初学", "beginner", "教程", "tutorial",
            "怎么开始", "如何开始", "学习", "learn", "基础", "basic",
            "安装", "install", "下载", "download", "配置",
            "第一个游戏", "hello world", "简单", "easy",
            "节点是什么", "场景是什么", "什么是信号", "什么是gdscript",
            "从零开始", "零基础", "小白", "入门教程",
            "editor", "编辑器界面", "面板", "工具栏"
        ],
        "weight": 1.2,
        "category_boost": ["入门", "新手", "教程", "学习"]
    },
    "godot-cookbook-expert": {
        "keywords": [
            "cookbook", "配方", "实战", "示例", "example", "demo",
            "怎么做", "如何实现", "实现方法", "解决方案",
            "平台跳跃", "platformer", "射击", "shooter", "rpg",
            "存档", "save", "读档", "load", "序列化",
            "背包", "inventory", "物品栏", "装备",
            "对话系统", "dialogue", "任务系统", "quest",
            "计分", "score", "排行榜", "leaderboard",
            "波次", "wave", "敌人生成", "spawn",
            "视差滚动", "parallax", "相机跟随", "camera follow",
            "游戏循环", "game loop", "主菜单", "main menu",
            "暂停", "pause", "设置界面", "settings"
        ],
        "weight": 1.0,
        "category_boost": ["实战", "示例", "配方"]
    },
    "godot-design-patterns": {
        "keywords": [
            "设计模式", "design pattern", "状态机模式", "state machine pattern",
            "对象池", "object pool", "组件系统", "component system",
            "事件总线", "event bus", "信号总线", "signal bus",
            "存档系统", "save system", "加密存档", "encrypted save",
            "数据驱动", "data driven", "resource模式",
            "工厂模式", "factory", "策略模式", "strategy",
            "观察者模式", "observer pattern"
        ],
        "weight": 1.0,
        "category_boost": ["设计模式", "模式"]
    },
    "godot-rpg-systems": {
        "keywords": [
            "rpg", "属性系统", "attribute", "属性", "生命值", "hp", "health",
            "法力", "mp", "mana", "攻击力", "attack", "防御", "defense",
            "buff", "debuff", "增益", "减益", "效果", "effect",
            "伤害公式", "damage formula", "暴击", "critical", "crit",
            "等级", "level", "经验", "exp", "升级", "levelup",
            "标签系统", "tag", "堆叠", "stack", "持续时间", "duration",
            "永久效果", "permanent", "临时效果", "temporary",
            "修改器", "modifier", "计算", "calculator"
        ],
        "weight": 1.0,
        "category_boost": ["rpg", "属性", "效果系统"]
    },
    "godot-combat-systems": {
        "keywords": [
            "战斗", "combat", "命中框", "hitbox", "受伤框", "hurtbox",
            "连击", "combo", "连招", "招式",
            "无敌帧", "invincibility", "闪避", "dodge", "格挡", "block",
            "击退", "knockback", "击飞", "launch", "硬直", "hitstun",
            "弹幕", "bullet", "子弹", "发射", "fire",
            "伤害数字", "damage number", "浮动文字", "floating text",
            "攻击判定", "hit detection", "碰撞检测combat",
            "处决", "execute", "终结技", "ultimate"
        ],
        "weight": 1.0,
        "category_boost": ["战斗", "combat", "攻击"]
    },
    "godot-inventory-quest": {
        "keywords": [
            "背包", "inventory", "物品栏", "仓库", "storage",
            "物品", "item", "道具", "装备", "equipment", "weapon", "武器",
            "堆叠", "stack", "格子", "slot", "容量", "capacity",
            "拖放", "drag", "drop", "拾取", "pickup", "掉落", "loot",
            "任务", "quest", "目标", "objective", "奖励", "reward",
            "商店", "shop", "交易", "trade", "购买", "buy", "sell", "出售",
            "制作", "craft", "合成", "配方", "recipe",
            "稀有度", "rarity", "品质", "quality"
        ],
        "weight": 1.0,
        "category_boost": ["背包", "物品", "任务"]
    },
    "godot-save-scene": {
        "keywords": [
            "存档", "save", "读档", "load", "保存", "加载",
            "序列化", "serialize", "json", "二进制", "binary",
            "加密存档", "encrypted", "存档槽", "save slot",
            "版本迁移", "migration", "存档版本",
            "场景切换", "scene change", "场景加载", "scene load",
            "异步加载", "async load", "加载进度", "loading progress",
            "过渡动画", "transition", "淡入淡出", "fade",
            "场景缓存", "scene cache", "预加载", "preload"
        ],
        "weight": 1.0,
        "category_boost": ["存档", "场景切换", "加载"]
    },
    "godot-ai-pathfinding": {
        "keywords": [
            "ai", "人工智能", "寻路", "pathfinding", "path", "导航", "navigation",
            "navigationagent", "navmesh", "导航网格",
            "行为树", "behavior tree", "行为", "bt",
            "效用ai", "utility ai", "决策", "decision",
            "巡逻", "patrol", "追踪", "chase", "追击", "pursue",
            "逃跑", "flee", "回避", "avoid",
            "感知", "perception", "视野", "vision", "听觉", "hearing",
            "警戒", "alert", "搜索", "search",
            "a星", "astar", "a*算法", "路点", "waypoint"
        ],
        "weight": 1.0,
        "category_boost": ["ai", "寻路", "导航", "敌人ai"]
    },
    "godot-procedural-gen": {
        "keywords": [
            "程序化", "procedural", "随机生成", "random generation",
            "噪声", "noise", "fastnoiselite", "柏林噪声", "perlin",
            "地牢", "dungeon", "房间生成", "room generation",
            "瓦片地图生成", "tilemap generation", "地形生成", "terrain gen",
            "波函数坍缩", "wfc", "wave function collapse",
            "分块", "chunk", "流式加载", "streaming", "无限世界", "infinite",
            "种子", "seed", "随机种子", "rng",
            "世界生成", "world gen", "关卡生成", "level gen",
            "pcg", "生成算法"
        ],
        "weight": 1.0,
        "category_boost": ["程序化", "随机生成", "地牢"]
    },
    "godot-testing-ci": {
        "keywords": [
            "测试", "test", "单元测试", "unit test", "集成测试",
            "gut", "gdunit", "断言", "assert", "测试框架",
            "ci", "cd", "持续集成", "continuous integration", "github actions",
            "自动化", "automation", "无头", "headless",
            "导出", "export", "构建", "build", "发布", "deploy",
            "vercel", "github pages", "itch.io",
            "测试覆盖率", "coverage", "回归测试", "regression",
            "playgodot", "e2e", "端到端测试"
        ],
        "weight": 1.0,
        "category_boost": ["测试", "ci", "部署", "导出"]
    }
}


class SkillMatcher:
    def __init__(self):
        self._skill_instructions_cache: Dict[str, str] = {}

    def match_skills(
        self,
        user_message: str,
        available_skills: List[Dict],
        max_matches: int = 3,
        min_score: float = 0.3
    ) -> List[SkillMatchResult]:
        message_lower = user_message.lower()
        message_tokens = self._tokenize(message_lower)

        skill_map = {s["name"]: s for s in available_skills}

        scored_skills: List[Tuple[str, float, List[str]]] = []

        for skill_name, trigger_config in SKILL_TRIGGER_MAP.items():
            if skill_name not in skill_map:
                continue

            score, matched = self._calculate_score(
                message_lower, message_tokens, trigger_config
            )

            if score > 0:
                scored_skills.append((skill_name, score, matched))

        scored_skills.sort(key=lambda x: x[1], reverse=True)

        results = []
        for skill_name, score, matched in scored_skills[:max_matches]:
            if score < min_score:
                continue

            skill_data = skill_map[skill_name]
            normalized_score = min(score / 3.0, 1.0)

            results.append(SkillMatchResult(
                skill_name=skill_name,
                skill_description=skill_data.get("description", ""),
                instructions=skill_data.get("instructions", ""),
                relevance_score=round(normalized_score, 3),
                matched_keywords=matched
            ))

        return results

    def _tokenize(self, text: str) -> set:
        tokens = set()
        tokens.update(re.findall(r'[a-z][a-z0-9_]+', text))
        tokens.update(re.findall(r'[\u4e00-\u9fff]+', text))
        for token in list(tokens):
            if len(token) >= 2:
                for i in range(len(token)):
                    for j in range(i + 2, min(i + 5, len(token) + 1)):
                        tokens.add(token[i:j])
        return tokens

    def _calculate_score(
        self,
        message_lower: str,
        message_tokens: set,
        trigger_config: Dict
    ) -> Tuple[float, List[str]]:
        score = 0.0
        matched_keywords = []

        keywords = trigger_config.get("keywords", [])
        weight = trigger_config.get("weight", 1.0)

        for keyword in keywords:
            kw_lower = keyword.lower()

            if kw_lower in message_lower:
                if len(kw_lower) >= 4:
                    score += 2.0 * weight
                else:
                    score += 1.5 * weight
                matched_keywords.append(keyword)
            elif any(kw_lower in token for token in message_tokens):
                score += 0.8 * weight
                matched_keywords.append(keyword)

        category_boosts = trigger_config.get("category_boost", [])
        for boost in category_boosts:
            if boost.lower() in message_lower:
                score += 0.5 * weight

        return score, matched_keywords


skill_matcher = SkillMatcher()
