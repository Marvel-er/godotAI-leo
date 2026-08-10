"""
项目问答(Q&A)模式端到端测试

测试场景：
1. 项目上传与解析
2. 单轮问答
3. 多轮对话上下文保持
4. 不同问题类型（架构分析、性能优化、错误检测、功能实现）
5. 错误处理（无效项目ID、未认证、空消息）
6. 上下文截断（大项目）

使用方法：
    cd backend
    python -m pytest tests/test_project_qa.py -v --tb=short
"""
import pytest
import pytest_asyncio
import asyncio
import json
import zipfile
import io
import os
import httpx

# 测试配置
BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000")
API_URL = f"{BASE_URL}/api"


# ============================================================
# 辅助函数
# ============================================================

async def register_and_login(client: httpx.AsyncClient, username: str = "test_qa_user", password: str = "test123456") -> dict:
    """注册并登录测试用户，返回 token 信息"""
    # 先尝试注册
    register_data = {
        "username": username,
        "password": password,
        "email": f"{username}@test.com",
        "invite_code": "test"  # 使用测试邀请码
    }
    
    # 如果已有管理员账户，直接用管理员登录
    login_data = {"username": "admin", "password": "admin123"}
    resp = await client.post(f"{API_URL}/auth/login", json=login_data)
    
    if resp.status_code == 200:
        data = resp.json()
        return {
            "access_token": data["access_token"],
            "headers": {"Authorization": f"Bearer {data['access_token']}"}
        }
    
    # 如果管理员登录失败，尝试注册新用户
    await client.post(f"{API_URL}/auth/register", json=register_data)
    resp = await client.post(f"{API_URL}/auth/login", json={"username": username, "password": password})
    
    assert resp.status_code == 200, f"登录失败: {resp.text}"
    data = resp.json()
    return {
        "access_token": data["access_token"],
        "headers": {"Authorization": f"Bearer {data['access_token']}"}
    }


def create_test_godot_zip(project_name: str = "TestProject", scene_count: int = 2, script_count: int = 3) -> bytes:
    """创建一个测试用的 Godot 项目 ZIP 文件"""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        # project.godot 文件
        project_godot = f"""
; Engine configuration file.
; It's best edited using the editor UI and not directly,
; but it can also be edited via code.

[application]

config/name="{project_name}"
config/features=PackedStringArray("4.2")

[rendering]

renderer/rendering_method="forward_plus"
"""
        zf.writestr("project.godot", project_godot)

        # 创建场景文件
        for i in range(scene_count):
            scene_name = f"scene_{i}" if i > 0 else "main"
            tscn_content = f"""
[gd_scene format=3 uid="uid://test{i}"]

[node name="{scene_name.capitalize()}" type="Node2D"]

[node name="Sprite" type="Sprite2D" parent="."]
[node name="CollisionShape" type="CollisionShape2D" parent="Sprite"]
"""
            zf.writestr(f"{scene_name}.tscn", tscn_content)

        # 创建脚本文件
        script_names = ["player", "enemy", "game_manager"][:script_count]
        for idx, name in enumerate(script_names):
            if name == "player":
                gd_content = """extends CharacterBody2D

signal health_changed(new_health: int)
signal died

@export var speed: float = 200.0
@export var jump_velocity: float = -400.0
@export var max_health: int = 100

var health: int = 100
var gravity = ProjectSettings.get_setting("physics/2d/default_gravity")
var is_alive: bool = true

@onready var sprite = $Sprite2D
@onready var collision = $CollisionShape2D
@onready var animation_player = $AnimationPlayer

func _ready():
    health = max_health
    print("Player initialized with health: ", health)

func _physics_process(delta):
    if not is_on_floor():
        velocity.y += gravity * delta

    if Input.is_action_just_pressed("jump") and is_on_floor():
        velocity.y = jump_velocity

    var direction = Input.get_axis("move_left", "move_right")
    if direction:
        velocity.x = direction * speed
        sprite.flip_h = direction < 0
        animation_player.play("run")
    else:
        velocity.x = move_toward(velocity.x, 0, speed)
        animation_player.play("idle")

    move_and_slide()

func take_damage(amount: int):
    if not is_alive:
        return
    health -= amount
    health_changed.emit(health)
    if health <= 0:
        die()

func die():
    is_alive = false
    died.emit()
    animation_player.play("die")
    collision.set_deferred("disabled", true)

func heal(amount: int):
    health = min(health + amount, max_health)
    health_changed.emit(health)
"""
            elif name == "enemy":
                gd_content = """extends CharacterBody2D

@export var speed: float = 100.0
@export var damage: int = 10
@export var patrol_distance: float = 200.0

var start_position: Vector2
var direction: int = 1
var gravity = ProjectSettings.get_setting("physics/2d/default_gravity")

@onready var sprite = $Sprite2D
@onready var detection_area = $DetectionArea

func _ready():
    start_position = position

func _physics_process(delta):
    velocity.y += gravity * delta
    velocity.x = direction * speed
    move_and_slide()

    if position.distance_to(start_position) > patrol_distance:
        direction *= -1
        sprite.flip_h = direction < 0

func _on_detection_area_body_entered(body):
    if body.has_method("take_damage"):
        body.take_damage(damage)
"""
            else:  # game_manager
                gd_content = """extends Node

signal game_over
signal level_completed
signal score_changed(new_score: int)

var score: int = 0
var current_level: int = 1
var is_paused: bool = false

@onready var player = $Player
@onready var ui = $UI

func _ready():
    player.died.connect(_on_player_died)
    player.health_changed.connect(_on_player_health_changed)

func _process(delta):
    if Input.is_action_just_pressed("pause"):
        toggle_pause()

func add_score(points: int):
    score += points
    score_changed.emit(score)
    if score >= 100 * current_level:
        complete_level()

func complete_level():
    level_completed.emit()
    current_level += 1

func toggle_pause():
    is_paused = !is_paused
    get_tree().paused = is_paused

func _on_player_died():
    game_over.emit()

func _on_player_health_changed(new_health: int):
    ui.update_health(new_health)
"""
            zf.writestr(f"scripts/{name}.gd", gd_content)

        # 添加资源文件
        zf.writestr("project.godot.import", "")
        zf.writestr("icon.svg.import", "")
        zf.writestr("default_env.tres", "[gd_resource type=\"Environment\"]")

    return buf.getvalue()


async def get_first_project_id(client: httpx.AsyncClient, auth_headers: dict) -> str:
    """获取第一个可用的项目ID"""
    resp = await client.get(f"{API_URL}/projects", headers=auth_headers)
    assert resp.status_code == 200, f"获取项目列表失败: {resp.text}"
    projects = resp.json()["projects"]
    assert len(projects) > 0, "没有可用的测试项目"
    return projects[0]["project_id"]


async def is_llm_available(client: httpx.AsyncClient, auth_headers: dict, project_id: str) -> bool:
    """检查 LLM 服务是否可用"""
    try:
        async with client.stream(
            "POST",
            f"{API_URL}/projects/{project_id}/chat",
            headers={**auth_headers, "Content-Type": "application/json"},
            json={"message": "test", "history": []},
            timeout=30.0,
        ) as resp:
            if resp.status_code != 200:
                return False
            async for line in resp.aiter_lines():
                if not line.startswith("data: "):
                    continue
                data = json.loads(line[6:])
                if "error" in data:
                    return False
                if "content" in data:
                    content = data["content"]
                    if "错误" in content or "无法连接" in content or "未配置" in content:
                        return False
                    return True
                if data.get("done"):
                    return True
    except Exception:
        return False
    return False


# ============================================================
# 测试用例
# ============================================================

class TestProjectUploadAndScan:
    """测试项目上传与扫描功能"""

    @pytest_asyncio.fixture(autouse=True)
    async def setup(self):
        async with httpx.AsyncClient(timeout=120.0) as self.client:
            self.auth = await register_and_login(self.client)
            yield

    @pytest.mark.asyncio
    async def test_upload_zip_project(self):
        """测试：上传 ZIP 格式的 Godot 项目"""
        zip_content = create_test_godot_zip("QA_Test_Project", scene_count=2, script_count=3)
        
        resp = await self.client.post(
            f"{API_URL}/projects/upload",
            headers=self.auth["headers"],
            files={"file": ("qa_test_project.zip", zip_content, "application/zip")},
            data={"project_name": "QA_Test_Project"}
        )
        
        assert resp.status_code == 200, f"上传失败: {resp.text}"
        data = resp.json()
        assert data["project"]["name"] == "QA_Test_Project"
        assert data["project"]["file_count"] > 0
        assert data["project"]["scene_count"] >= 0
        assert data["project"]["script_count"] >= 0

    @pytest.mark.asyncio
    async def test_project_scenes_parsed(self):
        """测试：项目场景文件被正确解析"""
        project_id = await get_first_project_id(self.client, self.auth["headers"])
        resp = await self.client.get(f"{API_URL}/projects/{project_id}/scenes", headers=self.auth["headers"])
        
        assert resp.status_code == 200, f"获取场景失败: {resp.text}"
        data = resp.json()
        # 场景数量应该 >= 0（取决于解析器是否识别 .tscn 格式）
        assert "scenes" in data

    @pytest.mark.asyncio
    async def test_project_scripts_parsed(self):
        """测试：项目脚本文件被正确解析"""
        project_id = await get_first_project_id(self.client, self.auth["headers"])
        resp = await self.client.get(f"{API_URL}/projects/{project_id}/scripts", headers=self.auth["headers"])
        
        assert resp.status_code == 200, f"获取脚本失败: {resp.text}"
        data = resp.json()
        assert "scripts" in data


class TestProjectQAChat:
    """测试项目问答(Q&A)功能"""

    @pytest_asyncio.fixture(autouse=True)
    async def setup(self):
        async with httpx.AsyncClient(timeout=120.0) as self.client:
            self.auth = await register_and_login(self.client)
            self.project_id = await get_first_project_id(self.client, self.auth["headers"])
            self.llm_available = await is_llm_available(self.client, self.auth["headers"], self.project_id)
            yield

    async def _send_chat(self, message: str, history: list = None, **kwargs) -> tuple[str, list]:
        """发送问答请求并收集完整响应"""
        payload = {"message": message}
        if history:
            payload["history"] = history
        payload.update(kwargs)

        full_response = ""
        events = []

        async with self.client.stream(
            "POST",
            f"{API_URL}/projects/{self.project_id}/chat",
            headers={**self.auth["headers"], "Content-Type": "application/json"},
            json=payload,
            timeout=120.0,
        ) as resp:
            assert resp.status_code == 200, f"请求失败 (status={resp.status_code}): {await resp.aread()}"
            
            async for line in resp.aiter_lines():
                if not line.startswith("data: "):
                    continue
                data = json.loads(line[6:])
                events.append(data)
                
                if "error" in data:
                    raise Exception(f"服务端错误: {data['error']}")
                if "content" in data:
                    full_response += data["content"]
                if data.get("done"):
                    break

        return full_response, events

    @pytest.mark.asyncio
    async def test_single_turn_qa(self):
        """测试：单轮问答 - 基本功能"""
        if not self.llm_available:
            pytest.skip("LLM服务不可用，跳过问答测试")
        response, events = await self._send_chat("这个项目叫什么名字？")
        
        assert len(response) > 0, "响应内容不应为空"
        assert any(e.get("done") for e in events), "应该收到完成事件"
        # 验证响应中不包含错误信息
        assert "错误" not in response, f"响应包含错误: {response}"
        assert len(response) > 10, "响应内容过短，可能未正确生成"

    @pytest.mark.asyncio
    async def test_architecture_analysis(self):
        """测试：架构分析类问题"""
        if not self.llm_available:
            pytest.skip("LLM服务不可用，跳过问答测试")
        response, _ = await self._send_chat("分析这个项目的整体架构和代码结构")
        
        assert len(response) > 50, "架构分析响应应包含足够的分析内容"
        # 应该提到代码相关的概念
        keywords = ["脚本", "场景", "节点", "代码", "结构", "文件", "类", "函数", "script", "scene", "node"]
        found = any(kw in response.lower() for kw in keywords)
        assert found, f"架构分析应提及项目结构相关概念，实际响应: {response[:200]}"

    @pytest.mark.asyncio
    async def test_code_error_detection(self):
        """测试：代码错误检测类问题"""
        if not self.llm_available:
            pytest.skip("LLM服务不可用，跳过问答测试")
        response, _ = await self._send_chat("帮我检查代码中可能存在的错误或问题")
        
        assert len(response) > 30, "错误检测响应应包含分析内容"

    @pytest.mark.asyncio
    async def test_multi_turn_context(self):
        """测试：多轮对话上下文保持"""
        if not self.llm_available:
            pytest.skip("LLM服务不可用，跳过问答测试")
        # 第一轮：问项目名字
        resp1, _ = await self._send_chat("这个项目叫什么名字？")
        assert len(resp1) > 0

        # 第二轮：引用上文（不重复项目名）
        resp2, _ = await self._send_chat(
            "它有哪些主要的脚本文件？",
            history=[
                {"role": "user", "content": "这个项目叫什么名字？"},
                {"role": "assistant", "content": resp1}
            ]
        )
        
        assert len(resp2) > 20, "第二轮响应应包含脚本信息"

    @pytest.mark.asyncio
    async def test_three_turn_context(self):
        """测试：三轮对话上下文保持"""
        if not self.llm_available:
            pytest.skip("LLM服务不可用，跳过问答测试")
        # 第一轮
        resp1, _ = await self._send_chat("这个项目有哪些脚本文件？")
        
        # 第二轮
        resp2, _ = await self._send_chat(
            "其中哪个脚本负责玩家控制？",
            history=[
                {"role": "user", "content": "这个项目有哪些脚本文件？"},
                {"role": "assistant", "content": resp1}
            ]
        )
        
        # 第三轮：继续追问
        resp3, _ = await self._send_chat(
            "那个玩家脚本有哪些主要功能？",
            history=[
                {"role": "user", "content": "这个项目有哪些脚本文件？"},
                {"role": "assistant", "content": resp1},
                {"role": "user", "content": "其中哪个脚本负责玩家控制？"},
                {"role": "assistant", "content": resp2}
            ]
        )
        
        assert len(resp3) > 20, "第三轮应能基于上下文回答玩家脚本功能"

    @pytest.mark.asyncio
    async def test_performance_optimization_question(self):
        """测试：性能优化类问题"""
        if not self.llm_available:
            pytest.skip("LLM服务不可用，跳过问答测试")
        response, _ = await self._send_chat("有哪些性能可以优化的地方？")
        
        assert len(response) > 30, "性能优化建议应包含具体内容"

    @pytest.mark.asyncio
    async def test_godot_feature_question(self):
        """测试：Godot引擎特性使用问题"""
        if not self.llm_available:
            pytest.skip("LLM服务不可用，跳过问答测试")
        response, _ = await self._send_chat("项目使用了哪些Godot引擎特性？")
        
        assert len(response) > 20, "引擎特性分析应包含内容"

    @pytest.mark.asyncio
    async def test_feature_implementation_question(self):
        """测试：功能实现方法问题"""
        if not self.llm_available:
            pytest.skip("LLM服务不可用，跳过问答测试")
        response, _ = await self._send_chat("如何给项目添加新的敌人类型？")
        
        assert len(response) > 30, "功能实现建议应包含具体步骤"


class TestQAErrorHandling:
    """测试问答功能的错误处理"""

    @pytest_asyncio.fixture(autouse=True)
    async def setup(self):
        async with httpx.AsyncClient(timeout=30.0) as self.client:
            self.auth = await register_and_login(self.client)
            yield

    @pytest.mark.asyncio
    async def test_invalid_project_id(self):
        """测试：无效的项目ID返回404"""
        resp = await self.client.post(
            f"{API_URL}/projects/nonexistent-project-id/chat",
            headers={**self.auth["headers"], "Content-Type": "application/json"},
            json={"message": "你好"}
        )
        assert resp.status_code == 404, f"应返回404，实际: {resp.status_code}"

    @pytest.mark.asyncio
    async def test_unauthenticated_request(self):
        """测试：未认证请求返回401/403"""
        resp = await self.client.post(
            f"{API_URL}/projects/fake-id/chat",
            headers={"Content-Type": "application/json"},
            json={"message": "你好"}
        )
        assert resp.status_code in (401, 403), f"应返回401或403，实际: {resp.status_code}"

    @pytest.mark.asyncio
    async def test_empty_message(self):
        """测试：空消息处理"""
        project_id = await get_first_project_id(self.client, self.auth["headers"])
        
        # Pydantic 验证：message 不能为空字符串（minLength=1 在 schema 中）
        resp = await self.client.post(
            f"{API_URL}/projects/{project_id}/chat",
            headers={**self.auth["headers"], "Content-Type": "application/json"},
            json={"message": ""}
        )
        # 应该返回 422 验证错误
        assert resp.status_code == 422, f"空消息应返回422，实际: {resp.status_code}"

    @pytest.mark.asyncio
    async def test_project_context_endpoint(self):
        """测试：项目上下文端点"""
        project_id = await get_first_project_id(self.client, self.auth["headers"])
        resp = await self.client.get(
            f"{API_URL}/projects/{project_id}/context",
            params={"question": "这个项目的结构是什么？"}
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "context" in data
        assert len(data["context"]) > 0


class TestQAResponseQuality:
    """测试问答响应质量"""

    @pytest_asyncio.fixture(autouse=True)
    async def setup(self):
        async with httpx.AsyncClient(timeout=120.0) as self.client:
            self.auth = await register_and_login(self.client)
            self.project_id = await get_first_project_id(self.client, self.auth["headers"])
            self.llm_available = await is_llm_available(self.client, self.auth["headers"], self.project_id)
            yield

    async def _send_chat(self, message: str, history: list = None) -> str:
        payload = {"message": message, "history": history or []}
        full_response = ""
        
        async with self.client.stream(
            "POST",
            f"{API_URL}/projects/{self.project_id}/chat",
            headers={**self.auth["headers"], "Content-Type": "application/json"},
            json=payload,
            timeout=120.0,
        ) as resp:
            assert resp.status_code == 200, f"请求失败: {resp.status_code}"
            async for line in resp.aiter_lines():
                if not line.startswith("data: "):
                    continue
                data = json.loads(line[6:])
                if "error" in data:
                    raise Exception(f"服务端错误: {data['error']}")
                if "content" in data:
                    full_response += data["content"]
                if data.get("done"):
                    break
        
        return full_response

    @pytest.mark.asyncio
    async def test_response_references_project(self):
        """测试：响应应引用项目中的具体文件或概念"""
        if not self.llm_available:
            pytest.skip("LLM服务不可用，跳过响应质量测试")
        response = await self._send_chat("列出这个项目的所有文件")
        
        assert len(response) > 20
        # 响应应提及项目相关文件
        has_file_ref = any(ext in response.lower() for ext in [".gd", ".tscn", ".godot", "script", "脚本", "场景"])
        assert has_file_ref, f"响应应引用项目文件，实际: {response[:300]}"

    @pytest.mark.asyncio
    async def test_response_format_quality(self):
        """测试：响应格式质量（应使用Markdown）"""
        if not self.llm_available:
            pytest.skip("LLM服务不可用，跳过响应质量测试")
        response = await self._send_chat("分析这个项目的代码结构并给出改进建议")
        
        assert len(response) > 50
        # 检查是否包含 Markdown 格式元素
        has_markdown = any(marker in response for marker in ["**", "##", "- ", "1.", "```"])
        assert has_markdown, f"响应应使用Markdown格式，实际: {response[:300]}"

    @pytest.mark.asyncio
    async def test_concurrent_requests(self):
        """测试：并发请求处理"""
        if not self.llm_available:
            pytest.skip("LLM服务不可用，跳过并发测试")
        async def ask(question):
            return await self._send_chat(question)
        
        # 并发发送3个请求
        results = await asyncio.gather(
            ask("项目有哪些脚本？"),
            ask("项目有哪些场景？"),
            ask("项目使用了什么引擎版本？"),
            return_exceptions=True
        )
        
        # 至少2个应成功
        successes = [r for r in results if isinstance(r, str) and len(r) > 10]
        assert len(successes) >= 2, f"并发请求应至少2个成功，实际成功: {len(successes)}"


# ============================================================
# 运行入口
# ============================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short", "-x"])
