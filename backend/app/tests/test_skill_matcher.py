"""
技能匹配服务测试
测试 skill_matcher.py 中的所有功能模块
"""
import pytest
from app.services.skill_matcher import SkillMatcher, SkillMatchResult, SKILL_TRIGGER_MAP, skill_matcher


class TestSkillMatchResult:
    """测试 SkillMatchResult 数据类"""

    def test_match_result_creation(self):
        """测试匹配结果对象创建"""
        result = SkillMatchResult(
            skill_name="godot-design-patterns",
            skill_description="测试描述",
            instructions="测试指令",
            relevance_score=0.85,
            matched_keywords=["状态机", "设计模式"]
        )
        assert result.skill_name == "godot-design-patterns"
        assert result.skill_description == "测试描述"
        assert result.relevance_score == 0.85
        assert len(result.matched_keywords) == 2

    def test_match_result_default_keywords(self):
        """测试匹配结果默认关键词列表"""
        result = SkillMatchResult(
            skill_name="test",
            skill_description="desc",
            instructions="inst",
            relevance_score=0.5
        )
        assert result.matched_keywords == []


class TestSKILL_TRIGGER_MAP:
    """测试技能触发关键词映射"""

    def test_all_skills_have_keywords(self):
        """测试所有技能都有关键词配置"""
        from app.api.skills import SYSTEM_SKILLS
        skill_names = {s["name"] for s in SYSTEM_SKILLS}
        trigger_names = set(SKILL_TRIGGER_MAP.keys())
        godot_skills_in_map = {n for n in skill_names if n.startswith("godot-") or n.startswith("gdscript-")}
        assert godot_skills_in_map.issubset(trigger_names), f"缺少Godot技能触发配置: {godot_skills_in_map - trigger_names}"

    def test_keywords_are_strings(self):
        """测试所有关键词都是字符串列表"""
        for skill_name, config in SKILL_TRIGGER_MAP.items():
            assert "keywords" in config, f"{skill_name} 缺少 keywords"
            assert isinstance(config["keywords"], list), f"{skill_name} keywords 不是列表"
            for kw in config["keywords"]:
                assert isinstance(kw, str), f"{skill_name} 包含非字符串关键词: {kw}"

    def test_weight_is_numeric(self):
        """测试权重是数值"""
        for skill_name, config in SKILL_TRIGGER_MAP.items():
            assert "weight" in config, f"{skill_name} 缺少 weight"
            assert isinstance(config["weight"], (int, float)), f"{skill_name} weight 不是数值"
            assert config["weight"] > 0, f"{skill_name} weight 必须大于0"

    def test_godot_skills_have_boost(self):
        """测试Godot技能有类别加成关键词"""
        godot_skills = [n for n in SKILL_TRIGGER_MAP if n.startswith("godot-")]
        for skill_name in godot_skills:
            config = SKILL_TRIGGER_MAP[skill_name]
            assert "category_boost" in config, f"{skill_name} 缺少 category_boost"

    def test_design_patterns_keywords(self):
        """测试设计模式技能关键词"""
        config = SKILL_TRIGGER_MAP["godot-design-patterns"]
        keywords = config["keywords"]
        assert any("状态机" in kw or "state" in kw.lower() for kw in keywords)
        assert any("对象池" in kw or "pool" in kw.lower() for kw in keywords)
        assert any("事件总线" in kw or "event" in kw.lower() for kw in keywords)

    def test_rpg_systems_keywords(self):
        """测试RPG系统技能关键词"""
        config = SKILL_TRIGGER_MAP["godot-rpg-systems"]
        keywords = config["keywords"]
        assert any("属性" in kw or "attribute" in kw.lower() for kw in keywords)
        assert any("buff" in kw.lower() for kw in keywords)
        assert any("伤害" in kw or "damage" in kw.lower() for kw in keywords)

    def test_combat_systems_keywords(self):
        """测试战斗系统技能关键词"""
        config = SKILL_TRIGGER_MAP["godot-combat-systems"]
        keywords = config["keywords"]
        assert any("hitbox" in kw.lower() or "命中" in kw for kw in keywords)
        assert any("hurtbox" in kw.lower() or "受伤" in kw for kw in keywords)
        assert any("combo" in kw.lower() or "连击" in kw for kw in keywords)

    def test_ai_pathfinding_keywords(self):
        """测试AI寻路技能关键词"""
        config = SKILL_TRIGGER_MAP["godot-ai-pathfinding"]
        keywords = config["keywords"]
        assert any("pathfinding" in kw.lower() or "寻路" in kw for kw in keywords)
        assert any("navmesh" in kw.lower() or "导航" in kw for kw in keywords)
        assert any("behavior" in kw.lower() or "行为树" in kw for kw in keywords)

    def test_procedural_gen_keywords(self):
        """测试程序化生成技能关键词"""
        config = SKILL_TRIGGER_MAP["godot-procedural-gen"]
        keywords = config["keywords"]
        assert any("procedural" in kw.lower() or "程序化" in kw for kw in keywords)
        assert any("noise" in kw.lower() or "噪声" in kw for kw in keywords)
        assert any("dungeon" in kw.lower() or "地牢" in kw for kw in keywords)

    def test_testing_ci_keywords(self):
        """测试测试CI技能关键词"""
        config = SKILL_TRIGGER_MAP["godot-testing-ci"]
        keywords = config["keywords"]
        assert any("test" in kw.lower() or "测试" in kw for kw in keywords)
        assert any("ci" in kw.lower() or "cd" in kw.lower() for kw in keywords)
        assert any("export" in kw.lower() or "导出" in kw for kw in keywords)


class TestSkillMatcherBasic:
    """测试技能匹配基础功能"""

    @pytest.fixture
    def matcher(self):
        return SkillMatcher()

    def test_tokenize_english(self, matcher):
        """测试英文文本分词"""
        text = "how to create a state machine in gdscript"
        tokens = matcher._tokenize(text)
        assert "state" in tokens
        assert "machine" in tokens
        assert "gdscript" in tokens

    def test_tokenize_chinese(self, matcher):
        """测试中文文本分词"""
        text = "如何实现状态机和对象池"
        tokens = matcher._tokenize(text)
        assert "状态机" in tokens
        assert "对象池" in tokens

    def test_tokenize_mixed(self, matcher):
        """测试混合文本分词"""
        text = "Godot RPG buff效果系统"
        tokens = matcher._tokenize(text)
        assert "buff" in tokens
        assert "效果" in tokens or "效果系统" in tokens
        assert "godot" in tokens or "dot" in tokens

    def test_tokenize_substrings(self, matcher):
        """测试子串分词"""
        text = "pathfinding"
        tokens = matcher._tokenize(text)
        # Should generate substrings
        assert "path" in tokens
        assert "find" in tokens

    def test_match_empty_message(self, matcher, sample_skills):
        """测试空消息不匹配任何技能"""
        results = matcher.match_skills("", sample_skills)
        assert len(results) == 0

    def test_match_irrelevant_message(self, matcher, sample_skills):
        """测试无关消息不匹配技能"""
        results = matcher.match_skills("今天天气真好", sample_skills)
        assert len(results) == 0


class TestSkillMatcherDesignPatterns:
    """测试设计模式技能匹配"""

    @pytest.fixture
    def matcher(self):
        return SkillMatcher()

    @pytest.fixture
    def skills(self, sample_skills):
        return sample_skills

    def test_match_state_machine_chinese(self, matcher, skills):
        """测试中文状态机关键词匹配"""
        results = matcher.match_skills("如何在Godot中实现状态机模式？", skills)
        assert len(results) > 0
        assert results[0].skill_name == "godot-design-patterns"

    def test_match_state_machine_english(self, matcher, skills):
        """测试英文状态机关键词匹配"""
        results = matcher.match_skills("How to create a state machine pattern in Godot?", skills)
        assert len(results) > 0
        assert results[0].skill_name == "godot-design-patterns"

    def test_match_object_pool(self, matcher, skills):
        """测试对象池关键词匹配"""
        results = matcher.match_skills("Godot对象池怎么实现？", skills)
        matched = [r for r in results if r.skill_name == "godot-design-patterns"]
        assert len(matched) > 0

    def test_match_event_bus(self, matcher, skills):
        """测试事件总线关键词匹配"""
        results = matcher.match_skills("事件总线如何设计？", skills)
        matched = [r for r in results if r.skill_name == "godot-design-patterns"]
        assert len(matched) > 0

    def test_match_save_system(self, matcher, skills):
        """测试存档系统关键词匹配"""
        results = matcher.match_skills("Godot加密存档系统怎么做？", skills)
        matched = [r for r in results if r.skill_name == "godot-design-patterns"]
        assert len(matched) > 0


class TestSkillMatcherRPGSystems:
    """测试RPG系统技能匹配"""

    @pytest.fixture
    def matcher(self):
        return SkillMatcher()

    @pytest.fixture
    def skills(self, sample_skills):
        return sample_skills + [
            {
                "name": "godot-rpg-systems",
                "description": "RPG属性效果系统",
                "instructions": "## godot-rpg-systems\n属性管理、效果系统",
                "icon": "sword",
                "category": "godot"
            }
        ]

    def test_match_attributes(self, matcher, skills):
        """测试属性关键词匹配"""
        results = matcher.match_skills("RPG属性系统怎么实现？", skills)
        matched = [r for r in results if r.skill_name == "godot-rpg-systems"]
        assert len(matched) > 0

    def test_match_buff_debuff(self, matcher, skills):
        """测试buff/debuff关键词匹配"""
        results = matcher.match_skills("buff和debuff效果如何实现？", skills)
        matched = [r for r in results if r.skill_name == "godot-rpg-systems"]
        assert len(matched) > 0

    def test_match_damage_formula(self, matcher, skills):
        """测试伤害公式关键词匹配"""
        results = matcher.match_skills("RPG伤害公式和暴击计算", skills)
        matched = [r for r in results if r.skill_name == "godot-rpg-systems"]
        assert len(matched) > 0

    def test_match_health_system(self, matcher, skills):
        """测试生命值关键词匹配"""
        results = matcher.match_skills("如何实现生命值和法力值系统？", skills)
        matched = [r for r in results if r.skill_name == "godot-rpg-systems"]
        assert len(matched) > 0


class TestSkillMatcherCombat:
    """测试战斗系统技能匹配"""

    @pytest.fixture
    def matcher(self):
        return SkillMatcher()

    @pytest.fixture
    def skills(self, sample_skills):
        return sample_skills + [
            {
                "name": "godot-combat-systems",
                "description": "战斗系统",
                "instructions": "## godot-combat-systems\n命中框、连击",
                "icon": "target",
                "category": "godot"
            }
        ]

    def test_match_hitbox_hurtbox(self, matcher, skills):
        """测试命中框/受伤框匹配"""
        results = matcher.match_skills("hitbox和hurtbox战斗系统怎么做？", skills)
        matched = [r for r in results if r.skill_name == "godot-combat-systems"]
        assert len(matched) > 0

    def test_match_combo(self, matcher, skills):
        """测试连击关键词匹配"""
        results = matcher.match_skills("连击系统怎么实现？", skills)
        matched = [r for r in results if r.skill_name == "godot-combat-systems"]
        assert len(matched) > 0

    def test_match_invincibility(self, matcher, skills):
        """测试无敌帧关键词匹配"""
        results = matcher.match_skills("无敌帧和闪避机制怎么实现？", skills)
        matched = [r for r in results if r.skill_name == "godot-combat-systems"]
        assert len(matched) > 0

    def test_match_knockback(self, matcher, skills):
        """测试击退关键词匹配"""
        results = matcher.match_skills("击退效果和击飞怎么实现？", skills)
        matched = [r for r in results if r.skill_name == "godot-combat-systems"]
        assert len(matched) > 0

    def test_match_damage_numbers(self, matcher, skills):
        """测试伤害数字关键词匹配"""
        results = matcher.match_scripts("伤害数字浮动文字效果", skills) if hasattr(matcher, 'match_scripts') else matcher.match_skills("伤害数字浮动文字效果", skills)
        matched = [r for r in results if r.skill_name == "godot-combat-systems"]
        assert len(matched) > 0


class TestSkillMatcherInventoryQuest:
    """测试背包任务系统技能匹配"""

    @pytest.fixture
    def matcher(self):
        return SkillMatcher()

    @pytest.fixture
    def skills(self, sample_skills):
        return sample_skills + [
            {
                "name": "godot-inventory-quest",
                "description": "背包任务系统",
                "instructions": "## godot-inventory-quest\n背包、物品、任务",
                "icon": "backpack",
                "category": "godot"
            }
        ]

    def test_match_inventory(self, matcher, skills):
        """测试背包关键词匹配"""
        results = matcher.match_skills("Godot背包系统怎么实现？", skills)
        matched = [r for r in results if r.skill_name == "godot-inventory-quest"]
        assert len(matched) > 0

    def test_match_items(self, matcher, skills):
        """测试物品关键词匹配"""
        results = matcher.match_skills("物品栏堆叠和拖放功能", skills)
        matched = [r for r in results if r.skill_name == "godot-inventory-quest"]
        assert len(matched) > 0

    def test_match_quest(self, matcher, skills):
        """测试任务关键词匹配"""
        results = matcher.match_skills("任务系统和目标追踪", skills)
        matched = [r for r in results if r.skill_name == "godot-inventory-quest"]
        assert len(matched) > 0

    def test_match_equipment(self, matcher, skills):
        """测试装备关键词匹配"""
        results = matcher.match_skills("装备系统和武器稀有度", skills)
        matched = [r for r in results if r.skill_name == "godot-inventory-quest"]
        assert len(matched) > 0

    def test_match_shop(self, matcher, skills):
        """测试商店关键词匹配"""
        results = matcher.match_skills("商店交易和购买出售功能", skills)
        matched = [r for r in results if r.skill_name == "godot-inventory-quest"]
        assert len(matched) > 0


class TestSkillMatcherSaveScene:
    """测试存档场景技能匹配"""

    @pytest.fixture
    def matcher(self):
        return SkillMatcher()

    @pytest.fixture
    def skills(self, sample_skills):
        return sample_skills + [
            {
                "name": "godot-save-scene",
                "description": "存档场景管理",
                "instructions": "## godot-save-scene\n存档、场景切换",
                "icon": "save",
                "category": "godot"
            }
        ]

    def test_match_save_load(self, matcher, skills):
        """测试存档读档匹配"""
        results = matcher.match_skills("存档读档功能，JSON序列化", skills)
        matched = [r for r in results if r.skill_name == "godot-save-scene"]
        assert len(matched) > 0

    def test_match_encrypted_save(self, matcher, skills):
        """测试加密存档匹配"""
        results = matcher.match_skills("加密存档和存档槽管理", skills)
        matched = [r for r in results if r.skill_name == "godot-save-scene"]
        assert len(matched) > 0

    def test_match_scene_change(self, matcher, skills):
        """测试场景切换匹配"""
        results = matcher.match_skills("场景切换和异步加载进度", skills)
        matched = [r for r in results if r.skill_name == "godot-save-scene"]
        assert len(matched) > 0

    def test_match_transition(self, matcher, skills):
        """测试过渡动画匹配"""
        results = matcher.match_skills("场景过渡动画淡入淡出", skills)
        matched = [r for r in results if r.skill_name == "godot-save-scene"]
        assert len(matched) > 0


class TestSkillMatcherAIPathfinding:
    """测试AI寻路技能匹配"""

    @pytest.fixture
    def matcher(self):
        return SkillMatcher()

    @pytest.fixture
    def skills(self, sample_skills):
        return sample_skills + [
            {
                "name": "godot-ai-pathfinding",
                "description": "AI寻路",
                "instructions": "## godot-ai-pathfinding\n寻路、行为树",
                "icon": "route",
                "category": "godot"
            }
        ]

    def test_match_pathfinding(self, matcher, skills):
        """测试寻路匹配"""
        results = matcher.match_skills("AI寻路 navigation agent 行为树", skills)
        matched = [r for r in results if r.skill_name == "godot-ai-pathfinding"]
        assert len(matched) > 0

    def test_match_navmesh(self, matcher, skills):
        """测试导航网格匹配"""
        results = matcher.match_skills("NavigationAgent寻路和navmesh导航网格", skills)
        matched = [r for r in results if r.skill_name == "godot-ai-pathfinding"]
        assert len(matched) > 0

    def test_match_patrol_chase(self, matcher, skills):
        """测试巡逻追击匹配"""
        results = matcher.match_skills("敌人AI巡逻追踪追击行为", skills)
        matched = [r for r in results if r.skill_name == "godot-ai-pathfinding"]
        assert len(matched) > 0

    def test_match_perception(self, matcher, skills):
        """测试感知系统匹配"""
        results = matcher.match_skills("AI感知系统视野和警戒搜索", skills)
        matched = [r for r in results if r.skill_name == "godot-ai-pathfinding"]
        assert len(matched) > 0

    def test_match_astar(self, matcher, skills):
        """测试A*算法匹配"""
        results = matcher.match_skills("A*算法和路点系统", skills)
        matched = [r for r in results if r.skill_name == "godot-ai-pathfinding"]
        assert len(matched) > 0


class TestSkillMatcherProceduralGen:
    """测试程序化生成技能匹配"""

    @pytest.fixture
    def matcher(self):
        return SkillMatcher()

    @pytest.fixture
    def skills(self, sample_skills):
        return sample_skills + [
            {
                "name": "godot-procedural-gen",
                "description": "程序化生成",
                "instructions": "## godot-procedural-gen\n程序化、随机生成",
                "icon": "dice",
                "category": "godot"
            }
        ]

    def test_match_procedural(self, matcher, skills):
        """测试程序化匹配"""
        results = matcher.match_skills("随机生成地牢 procedural generation", skills)
        matched = [r for r in results if r.skill_name == "godot-procedural-gen"]
        assert len(matched) > 0

    def test_match_noise(self, matcher, skills):
        """测试噪声匹配"""
        results = matcher.match_skills("FastNoiseLite噪声地形生成", skills)
        matched = [r for r in results if r.skill_name == "godot-procedural-gen"]
        assert len(matched) > 0

    def test_match_dungeon(self, matcher, skills):
        """测试地牢生成匹配"""
        results = matcher.match_skills("BSP地牢生成和房间生成算法", skills)
        matched = [r for r in results if r.skill_name == "godot-procedural-gen"]
        assert len(matched) > 0

    def test_match_wfc(self, matcher, skills):
        """测试波函数坍缩匹配"""
        results = matcher.match_skills("波函数坍缩WFC算法", skills)
        matched = [r for r in results if r.skill_name == "godot-procedural-gen"]
        assert len(matched) > 0

    def test_match_infinite_world(self, matcher, skills):
        """测试无限世界匹配"""
        results = matcher.match_skills("分块流式加载无限世界生成", skills)
        matched = [r for r in results if r.skill_name == "godot-procedural-gen"]
        assert len(matched) > 0


class TestSkillMatcherTestingCI:
    """测试测试CI技能匹配"""

    @pytest.fixture
    def matcher(self):
        return SkillMatcher()

    @pytest.fixture
    def skills(self, sample_skills):
        return sample_skills + [
            {
                "name": "godot-testing-ci",
                "description": "测试CI/CD",
                "instructions": "## godot-testing-ci\n测试、CI/CD",
                "icon": "test-tube",
                "category": "godot"
            }
        ]

    def test_match_testing(self, matcher, skills):
        """测试测试关键词匹配"""
        results = matcher.match_skills("单元测试 GUT CI/CD github actions", skills)
        matched = [r for r in results if r.skill_name == "godot-testing-ci"]
        assert len(matched) > 0

    def test_match_export(self, matcher, skills):
        """测试导出匹配"""
        results = matcher.match_skills("游戏导出和构建发布", skills)
        matched = [r for r in results if r.skill_name == "godot-testing-ci"]
        assert len(matched) > 0

    def test_match_gdunit(self, matcher, skills):
        """测试GdUnit匹配"""
        results = matcher.match_skills("GdUnit4测试框架和断言", skills)
        matched = [r for r in results if r.skill_name == "godot-testing-ci"]
        assert len(matched) > 0

    def test_match_deployment(self, matcher, skills):
        """测试部署匹配"""
        results = matcher.match_skills("Vercel和GitHub Pages部署", skills)
        matched = [r for r in results if r.skill_name == "godot-testing-ci"]
        assert len(matched) > 0


class TestSkillMatcher3D:
    """测试3D专家技能匹配"""

    @pytest.fixture
    def matcher(self):
        return SkillMatcher()

    @pytest.fixture
    def skills(self, sample_skills):
        return sample_skills + [
            {
                "name": "godot-3d-expert",
                "description": "3D开发",
                "instructions": "## godot-3d-expert\n3D、网格、光照",
                "icon": "cube",
                "category": "godot"
            }
        ]

    def test_match_3d_lighting(self, matcher, skills):
        """测试3D光照匹配"""
        results = matcher.match_skills("3D光照和材质怎么设置？", skills)
        matched = [r for r in results if r.skill_name == "godot-3d-expert"]
        assert len(matched) > 0

    def test_match_mesh(self, matcher, skills):
        """测试网格匹配"""
        results = matcher.match_skills("网格Mesh和节点变换", skills)
        matched = [r for r in results if r.skill_name == "godot-3d-expert"]
        assert len(matched) > 0

    def test_match_gi(self, matcher, skills):
        """测试全局光照匹配"""
        results = matcher.match_skills("全局光照GI和SDFGI烘焙", skills)
        matched = [r for r in results if r.skill_name == "godot-3d-expert"]
        assert len(matched) > 0

    def test_match_physics_3d(self, matcher, skills):
        """测试3D物理匹配"""
        results = matcher.match_skills("RigidBody3D刚体碰撞物理", skills)
        matched = [r for r in results if r.skill_name == "godot-3d-expert"]
        assert len(matched) > 0


class TestSkillMatcherUI:
    """测试UI设计师技能匹配"""

    @pytest.fixture
    def matcher(self):
        return SkillMatcher()

    @pytest.fixture
    def skills(self, sample_skills):
        return sample_skills + [
            {
                "name": "godot-ui-designer",
                "description": "UI设计",
                "instructions": "## godot-ui-designer\nUI、布局、控件",
                "icon": "layout",
                "category": "godot"
            }
        ]

    def test_match_ui_layout(self, matcher, skills):
        """测试UI布局匹配"""
        results = matcher.match_skills("UI布局和主题定制", skills)
        matched = [r for r in results if r.skill_name == "godot-ui-designer"]
        assert len(matched) > 0

    def test_match_controls(self, matcher, skills):
        """测试控件匹配"""
        results = matcher.match_skills("按钮Label和输入框控件", skills)
        matched = [r for r in results if r.skill_name == "godot-ui-designer"]
        assert len(matched) > 0

    def test_match_containers(self, matcher, skills):
        """测试容器匹配"""
        results = matcher.match_skills("HBox VBox Grid容器布局", skills)
        matched = [r for r in results if r.skill_name == "godot-ui-designer"]
        assert len(matched) > 0

    def test_match_responsive(self, matcher, skills):
        """测试响应式匹配"""
        results = matcher.match_skills("响应式UI和自适应分辨率", skills)
        matched = [r for r in results if r.skill_name == "godot-ui-designer"]
        assert len(matched) > 0


class TestSkillMatcherAdvanced:
    """测试高级匹配功能"""

    @pytest.fixture
    def matcher(self):
        return SkillMatcher()

    @pytest.fixture
    def full_skills(self, sample_skills):
        return sample_skills + [
            {
                "name": "godot-rpg-systems",
                "description": "RPG属性效果系统",
                "instructions": "## godot-rpg-systems\n属性管理、效果系统",
                "icon": "sword",
                "category": "godot"
            },
            {
                "name": "godot-combat-systems",
                "description": "战斗系统",
                "instructions": "## godot-combat-systems\n命中框、连击",
                "icon": "target",
                "category": "godot"
            },
            {
                "name": "godot-3d-expert",
                "description": "3D开发",
                "instructions": "## godot-3d-expert\n3D、网格、光照",
                "icon": "cube",
                "category": "godot"
            },
        ]

    def test_max_matches_limit(self, matcher, full_skills):
        """测试最大匹配数量限制"""
        # 使用通用消息可能匹配多个技能
        results = matcher.match_skills("Godot游戏开发", full_skills, max_matches=2)
        assert len(results) <= 2

    def test_min_score_filter(self, matcher, full_skills):
        """测试最低分数过滤"""
        results = matcher.match_skills("Godot游戏开发", full_skills, min_score=0.5)
        for result in results:
            assert result.relevance_score >= 0.5

    def test_score_ranking(self, matcher, full_skills):
        """测试分数排序"""
        results = matcher.match_skills("RPG属性系统和战斗命中框", full_skills)
        if len(results) >= 2:
            assert results[0].relevance_score >= results[1].relevance_score

    def test_matched_keywords_populated(self, matcher, full_skills):
        """测试匹配关键词不为空"""
        results = matcher.match_skills("如何实现状态机和对象池设计模式？", full_skills)
        for result in results:
            assert len(result.matched_keywords) > 0

    def test_relevance_score_normalized(self, matcher, full_skills):
        """测试相关度分数归一化到0-1"""
        results = matcher.match_skills("RPG属性系统怎么实现？", full_skills)
        for result in results:
            assert 0 <= result.relevance_score <= 1.0

    def test_no_skills_available(self, matcher):
        """测试无可用技能"""
        results = matcher.match_skills("如何实现状态机？", [])
        assert len(results) == 0

    def test_skill_not_in_map(self, matcher):
        """测试技能不在触发映射中"""
        unknown_skills = [
            {
                "name": "unknown-skill",
                "description": "未知技能",
                "instructions": "无",
                "icon": "unknown",
                "category": "unknown"
            }
        ]
        results = matcher.match_skills("如何实现状态机？", unknown_skills)
        assert len(results) == 0


class TestGlobalSkillMatcher:
    """测试全局技能匹配器实例"""

    def test_singleton_instance(self):
        """测试全局实例可用"""
        assert skill_matcher is not None
        assert isinstance(skill_matcher, SkillMatcher)

    def test_global_match(self, sample_skills):
        """测试全局匹配"""
        results = skill_matcher.match_skills("如何实现状态机模式？", sample_skills)
        assert len(results) > 0


class TestEdgeCases:
    """测试边界情况"""

    @pytest.fixture
    def matcher(self):
        return SkillMatcher()

    def test_unicode_message(self, matcher, sample_skills):
        """测试Unicode消息"""
        results = matcher.match_skills("🎮 Godot游戏开发 ️", sample_skills)
        # Should not crash
        assert isinstance(results, list)

    def test_very_long_message(self, matcher, sample_skills):
        """测试超长消息"""
        long_msg = "如何实现" + "状态机" * 100 + "和对象池？"
        results = matcher.match_skills(long_msg, sample_skills)
        assert isinstance(results, list)

    def test_special_characters(self, matcher, sample_skills):
        """测试特殊字符"""
        results = matcher.match_skills("<script>alert('test')</script>", sample_skills)
        assert isinstance(results, list)

    def test_numbers_only(self, matcher, sample_skills):
        """测试纯数字消息"""
        results = matcher.match_skills("12345", sample_skills)
        assert len(results) == 0

    def test_case_insensitive_english(self, matcher, sample_skills):
        """测试英文大小写不敏感"""
        results_lower = matcher.match_skills("state machine", sample_skills)
        results_upper = matcher.match_skills("STATE MACHINE", sample_skills)
        if results_lower and results_upper:
            assert results_lower[0].skill_name == results_upper[0].skill_name

    def test_partial_keyword_match(self, matcher, sample_skills):
        """测试部分关键词匹配"""
        results = matcher.match_skills("状态", sample_skills)
        # "状态" should partially match "状态机"
        assert isinstance(results, list)

    def test_category_boost_effect(self, matcher, sample_skills):
        """测试类别加成效果"""
        results_with_boost = matcher.match_skills("设计模式状态机", sample_skills)
        if results_with_boost:
            # Should have matched keywords
            assert len(results_with_boost[0].matched_keywords) > 0
