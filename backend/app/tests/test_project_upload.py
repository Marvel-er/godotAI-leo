"""
Godot项目上传功能测试
测试场景文件解析、脚本文件解析、项目上传等功能
"""
import pytest
from app.services.tscn_parser import TSCNParser, GodotNode, ParsedScene
from app.services.gd_parser import GDParser, GDFunction, GDVariable, GDSignal, GDClass, ParsedScript


class TestTSCNParser:
    """测试.tscn场景文件解析器"""

    def setup_method(self):
        self.parser = TSCNParser()

    def test_parse_basic_scene(self):
        """测试解析基础场景"""
        content = '''[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://player.gd" id="1"]

[node name="MainScene" type="Node2D"]

[node name="Player" type="Sprite2D" parent="."]
script = ExtResource("1")
position = Vector2(100, 200)

[node name="Camera" type="Camera2D" parent="."]
'''
        scene = self.parser.parse("res://main.tscn", content)
        
        assert scene.scene_name == "main"
        assert scene.node_count == 3
        assert scene.root_node is not None
        assert scene.root_node.name == "MainScene"
        assert scene.root_node.type == "Node2D"
        assert len(scene.script_references) == 1
        assert "res://player.gd" in scene.script_references

    def test_parse_node_hierarchy(self):
        """测试解析节点层级关系"""
        content = '''[gd_scene format=3]

[node name="Root" type="Node2D"]

[node name="Child1" type="Sprite2D" parent="."]

[node name="Child2" type="Sprite2D" parent="."]

[node name="GrandChild" type="Sprite2D" parent="Child1"]
'''
        scene = self.parser.parse("res://hierarchy.tscn", content)
        
        assert scene.node_count == 4
        assert "Child1" in scene.root_node.children
        assert "Child2" in scene.root_node.children
        assert "GrandChild" in scene.nodes["Child1"].children

    def test_parse_node_properties(self):
        """测试解析节点属性"""
        content = '''[gd_scene format=3]

[node name="Root" type="Node2D"]

[node name="Sprite" type="Sprite2D" parent="."]
position = Vector2(100, 200)
scale = Vector2(2, 2)
visible = true
modulate = Color(1, 0, 0, 1)
'''
        scene = self.parser.parse("res://props.tscn", content)
        
        sprite = scene.nodes["Sprite"]
        assert sprite.properties.get("visible") == True
        assert isinstance(sprite.properties.get("position"), dict)
        assert sprite.properties["position"]["x"] == 100.0

    def test_parse_signal_connections(self):
        """测试解析信号连接"""
        content = '''[gd_scene format=3]

[node name="Root" type="Node2D"]

[node name="Button" type="Button" parent="."]

[node name="Handler" type="Node" parent="."]

[connection signal="pressed" from="Button" to="Handler" method="_on_button_pressed"]
'''
        scene = self.parser.parse("res://signals.tscn", content)
        
        assert "connections" in scene.metadata
        assert len(scene.metadata["connections"]) == 1
        conn = scene.metadata["connections"][0]
        assert conn["signal"] == "pressed"
        assert conn["from"] == "Button"
        assert conn["to"] == "Handler"
        assert conn["method"] == "_on_button_pressed"

    def test_parse_resources(self):
        """测试解析外部资源"""
        content = '''[gd_scene load_steps=3 format=3]

[ext_resource type="Script" path="res://player.gd" id="1"]
[ext_resource type="Texture2D" path="res://icon.png" id="2"]

[node name="Player" type="Sprite2D"]
script = ExtResource("1")
texture = ExtResource("2")
'''
        scene = self.parser.parse("res://resources.tscn", content)
        
        assert len(scene.resources) == 2
        assert any(r["path"] == "res://player.gd" for r in scene.resources)
        assert any(r["path"] == "res://icon.png" for r in scene.resources)

    def test_extract_scene_tree(self):
        """测试提取场景树结构"""
        content = '''[gd_scene format=3]

[node name="Root" type="Node2D"]

[node name="Child1" type="Sprite2D" parent="."]
position = Vector2(0, 0)

[node name="Child2" type="Sprite2D" parent="."]

[node name="GrandChild" type="Label" parent="Child1"]
text = "Hello"
'''
        scene = self.parser.parse("res://tree.tscn", content)
        tree = self.parser.extract_scene_tree(scene)
        
        assert tree["name"] == "Root"
        assert tree["type"] == "Node2D"
        assert len(tree["children"]) == 2
        
        child1 = next(c for c in tree["children"] if c["name"] == "Child1")
        assert len(child1["children"]) == 1
        assert child1["children"][0]["name"] == "GrandChild"

    def test_parse_empty_scene(self):
        """测试解析空场景"""
        content = '''[gd_scene format=3]

[node name="Root" type="Node"]
'''
        scene = self.parser.parse("res://empty.tscn", content)
        
        assert scene.node_count == 1
        assert scene.root_node.name == "Root"

    def test_parse_value_types(self):
        """测试解析不同类型的值"""
        assert self.parser._parse_value("true") == True
        assert self.parser._parse_value("false") == False
        assert self.parser._parse_value("null") is None
        assert self.parser._parse_value("42") == 42
        assert self.parser._parse_value("3.14") == 3.14
        assert self.parser._parse_value('"hello"') == "hello"

    def test_parse_vector_values(self):
        """测试解析向量值"""
        result = self.parser._parse_value("Vector2(10, 20)")
        assert result["type"] == "Vector2"
        assert result["x"] == 10.0
        assert result["y"] == 20.0

    def test_parse_color_values(self):
        """测试解析颜色值"""
        result = self.parser._parse_value("Color(1, 0, 0, 1)")
        assert result["type"] == "Color"
        assert result["r"] == 1.0
        assert result["g"] == 0.0
        assert result["b"] == 0.0
        assert result["a"] == 1.0


class TestGDParser:
    """测试.gd脚本文件解析器"""

    def setup_method(self):
        self.parser = GDParser()

    def test_parse_basic_script(self):
        """测试解析基础脚本"""
        content = '''extends CharacterBody2D

class_name Player

const SPEED = 300.0
const JUMP_VELOCITY = -400.0

var health: int = 100
var is_alive: bool = true

signal player_died
signal health_changed(new_health)

func _ready():
    pass

func _physics_process(delta):
    if not is_on_floor():
        velocity.y += gravity * delta
'''
        script = self.parser.parse("res://player.gd", content)
        
        assert script.class_info.extends == "CharacterBody2D"
        assert script.class_info.class_name == "Player"
        assert len(script.class_info.signals) == 2
        assert len(script.class_info.variables) == 2
        assert len(script.class_info.functions) == 2

    def test_parse_functions(self):
        """测试解析函数"""
        content = '''extends Node

func _ready():
    print("Ready")

func move_to(target: Vector2) -> void:
    position = target

func get_health() -> int:
    return 100

static func create_instance() -> Node:
    return Node.new()
'''
        script = self.parser.parse("res://funcs.gd", content)
        
        assert len(script.class_info.functions) == 4
        
        ready_func = next(f for f in script.class_info.functions if f.name == "_ready")
        assert ready_func.is_virtual == True
        
        move_func = next(f for f in script.class_info.functions if f.name == "move_to")
        assert len(move_func.parameters) == 1
        assert move_func.parameters[0]["name"] == "target"
        assert move_func.parameters[0]["type"] == "Vector2"
        assert move_func.return_type == "void"
        
        get_func = next(f for f in script.class_info.functions if f.name == "get_health")
        assert get_func.return_type == "int"

    def test_parse_signals(self):
        """测试解析信号"""
        content = '''extends Node

signal health_changed(new_health: int)
signal died
signal attack(target: Node, damage: float)
'''
        script = self.parser.parse("res://signals.gd", content)
        
        assert len(script.class_info.signals) == 3
        
        health_signal = next(s for s in script.class_info.signals if s.name == "health_changed")
        assert len(health_signal.parameters) == 1
        assert health_signal.parameters[0]["name"] == "new_health"
        
        attack_signal = next(s for s in script.class_info.signals if s.name == "attack")
        assert len(attack_signal.parameters) == 2

    def test_parse_variables(self):
        """测试解析变量"""
        content = '''extends Node

@export var speed: float = 100.0
@export var health: int = 100
@onready var sprite = $Sprite2D
var velocity: Vector2 = Vector2.ZERO
'''
        script = self.parser.parse("res://vars.gd", content)
        
        assert len(script.class_info.variables) == 4
        
        speed_var = next(v for v in script.class_info.variables if v.name == "speed")
        assert speed_var.is_export == True
        assert speed_var.type == "float"
        
        sprite_var = next(v for v in script.class_info.variables if v.name == "sprite")
        assert sprite_var.is_onready == True

    def test_parse_tool_script(self):
        """测试解析@tool脚本"""
        content = '''@tool
extends Node

func _ready():
    pass
'''
        script = self.parser.parse("res://tool.gd", content)
        
        assert script.class_info.is_tool == True

    def test_extract_class_summary(self):
        """测试提取类摘要"""
        content = '''extends CharacterBody2D

class_name Player

@export var speed: float = 100.0

signal died

func _ready():
    pass

func move(direction: Vector2):
    pass

func _on_hit():
    pass
'''
        script = self.parser.parse("res://summary.gd", content)
        summary = self.parser.extract_class_summary(script)
        
        assert summary["name"] == "Player"
        assert summary["extends"] == "CharacterBody2D"
        assert summary["function_count"] == 3
        assert summary["variable_count"] == 1
        assert summary["signal_count"] == 1
        assert "move" in summary["public_functions"]
        assert "_ready" in summary["virtual_functions"]

    def test_get_node_references(self):
        """测试获取节点引用"""
        content = '''extends Node

func _ready():
    var sprite = $Sprite2D
    var camera = get_node("Camera2D")
    var label = $UI/Label
'''
        script = self.parser.parse("res://refs.gd", content)
        refs = self.parser.get_node_references(script)
        
        assert "Sprite2D" in refs
        assert "Camera2D" in refs
        assert "UI/Label" in refs

    def test_parse_empty_script(self):
        """测试解析空脚本"""
        content = '''extends Node
'''
        script = self.parser.parse("res://empty.gd", content)
        
        assert script.class_info.extends == "Node"
        assert len(script.class_info.functions) == 0

    def test_parse_script_complexity(self):
        """测试脚本复杂度计算"""
        content = '''extends Node

func complex_function():
    if true:
        for i in range(10):
            while false:
                match 1:
                    1:
                        pass
'''
        script = self.parser.parse("res://complex.gd", content)
        
        assert script.complexity_score > 0

    def test_parse_virtual_functions(self):
        """测试识别虚函数"""
        content = '''extends Node

func _ready():
    pass

func _process(delta):
    pass

func _physics_process(delta):
    pass

func _input(event):
    pass

func custom_func():
    pass
'''
        script = self.parser.parse("res://virtual.gd", content)
        
        virtual_funcs = [f for f in script.class_info.functions if f.is_virtual]
        assert len(virtual_funcs) == 4
        
        custom_func = next(f for f in script.class_info.functions if f.name == "custom_func")
        assert custom_func.is_virtual == False


class TestProjectStructure:
    """测试项目结构相关功能"""

    def test_tscn_parser_singleton(self):
        """测试TSCN解析器单例"""
        from app.services.tscn_parser import tscn_parser
        assert tscn_parser is not None
        assert isinstance(tscn_parser, TSCNParser)

    def test_gd_parser_singleton(self):
        """测试GD解析器单例"""
        from app.services.gd_parser import gd_parser
        assert gd_parser is not None
        assert isinstance(gd_parser, GDParser)

    def test_godot_node_dataclass(self):
        """测试GodotNode数据类"""
        node = GodotNode(
            name="TestNode",
            type="Sprite2D",
            parent="Root"
        )
        
        assert node.name == "TestNode"
        assert node.type == "Sprite2D"
        assert node.parent == "Root"
        assert node.properties == {}
        assert node.children == []
        assert node.script is None

    def test_parsed_scene_dataclass(self):
        """测试ParsedScene数据类"""
        scene = ParsedScene(
            file_path="res://test.tscn",
            scene_name="test"
        )
        
        assert scene.file_path == "res://test.tscn"
        assert scene.scene_name == "test"
        assert scene.root_node is None
        assert scene.nodes == {}
        assert scene.node_count == 0

    def test_gd_function_dataclass(self):
        """测试GDFunction数据类"""
        func = GDFunction(
            name="test_func",
            parameters=[{"name": "arg1", "type": "int"}],
            return_type="void",
            is_virtual=False
        )
        
        assert func.name == "test_func"
        assert len(func.parameters) == 1
        assert func.return_type == "void"
        assert func.is_virtual == False

    def test_gd_variable_dataclass(self):
        """测试GDVariable数据类"""
        var = GDVariable(
            name="speed",
            type="float",
            default_value="100.0",
            is_export=True
        )
        
        assert var.name == "speed"
        assert var.type == "float"
        assert var.is_export == True

    def test_gd_signal_dataclass(self):
        """测试GDSignal数据类"""
        signal = GDSignal(
            name="health_changed",
            parameters=[{"name": "new_health", "type": "int"}]
        )
        
        assert signal.name == "health_changed"
        assert len(signal.parameters) == 1


class TestEdgeCases:
    """测试边界情况"""

    def setup_method(self):
        self.parser = TSCNParser()
        self.gd_parser = GDParser()

    def test_parse_malformed_tscn(self):
        """测试解析格式错误的tscn"""
        content = '''[gd_scene format=3
invalid content here
[node name="Root" type="Node2D"
'''
        scene = self.parser.parse("res://malformed.tscn", content)
        assert scene.scene_name == "malformed"

    def test_parse_script_with_comments(self):
        """测试解析带注释的脚本"""
        content = '''extends Node
# This is a comment
## This is a docstring

func _ready():
    # Another comment
    pass
'''
        script = self.gd_parser.parse("res://comments.gd", content)
        assert script.class_info.extends == "Node"

    def test_parse_unicode_content(self):
        """测试解析Unicode内容"""
        content = '''extends Node

var 名称: String = "测试"
signal 状态改变

func 初始化():
    pass
'''
        script = self.gd_parser.parse("res://unicode.gd", content)
        assert len(script.class_info.variables) == 1

    def test_parse_large_scene(self):
        """测试解析大型场景"""
        content = '''[gd_scene format=3]

[node name="Root" type="Node2D"]
'''
        for i in range(100):
            content += f'\n[node name="Node{i}" type="Sprite2D" parent="."]'
        
        scene = self.parser.parse("res://large.tscn", content)
        assert scene.node_count == 101

    def test_parse_nested_vectors(self):
        """测试解析嵌套向量"""
        result = self.parser._parse_value("Vector2(1.5, 2.5)")
        assert result["x"] == 1.5
        assert result["y"] == 2.5

    def test_parse_ext_resource_reference(self):
        """测试解析ExtResource引用"""
        result = self.parser._parse_value('ExtResource("1")')
        assert result == 'ExtResource("1")'

    def test_parse_sub_resource_reference(self):
        """测试解析SubResource引用"""
        result = self.parser._parse_value('SubResource("1")')
        assert result == 'SubResource("1")'


class TestIntegration:
    """集成测试"""

    def test_full_scene_parsing_workflow(self):
        """测试完整场景解析工作流"""
        parser = TSCNParser()
        
        content = '''[gd_scene load_steps=3 format=3]

[ext_resource type="Script" path="res://player.gd" id="1"]
[ext_resource type="Texture2D" path="res://icon.png" id="2"]

[node name="GameScene" type="Node2D"]

[node name="Player" type="CharacterBody2D" parent="."]
script = ExtResource("1")
position = Vector2(100, 200)

[node name="Sprite" type="Sprite2D" parent="Player"]
texture = ExtResource("2")

[node name="CollisionShape" type="CollisionShape2D" parent="Player"]

[node name="UI" type="CanvasLayer" parent="."]

[node name="HealthBar" type="ProgressBar" parent="UI"]
value = 75.0

[connection signal="health_changed" from="Player" to="HealthBar" method="update_health"]
'''
        scene = parser.parse("res://game.tscn", content)
        tree = parser.extract_scene_tree(scene)
        deps = parser.get_node_dependencies(scene)
        
        assert scene.node_count == 6
        assert len(scene.script_references) == 1
        assert len(scene.metadata.get("connections", [])) == 1
        assert tree["name"] == "GameScene"
        assert len(tree["children"]) > 0

    def test_full_script_parsing_workflow(self):
        """测试完整脚本解析工作流"""
        parser = GDParser()
        
        content = '''extends CharacterBody2D

class_name Player

## 玩家角色控制脚本

@export var speed: float = 300.0
@export var jump_force: float = -400.0
@onready var sprite: Sprite2D = $Sprite2D
@onready var anim: AnimationPlayer = $AnimationPlayer

const GRAVITY = 980.0

signal health_changed(new_health: int)
signal died

var health: int = 100
var is_jumping: bool = false

func _ready():
    初始化()

func _physics_process(delta: float):
    处理移动(delta)
    处理跳跃()
    move_and_slide()

func 处理移动(delta: float):
    var direction = Input.get_axis("ui_left", "ui_right")
    velocity.x = direction * speed

func 处理跳跃():
    if Input.is_action_just_pressed("ui_accept") and is_on_floor():
        velocity.y = jump_force
        is_jumping = true

func take_damage(amount: int):
    health -= amount
    health_changed.emit(health)
    if health <= 0:
        die()

func die():
    died.emit()
    queue_free()

func 初始化():
    health = 100
'''
        script = parser.parse("res://player.gd", content)
        summary = parser.extract_class_summary(script)
        node_refs = parser.get_node_references(script)
        
        assert script.class_info.class_name == "Player"
        assert script.class_info.extends == "CharacterBody2D"
        assert len(script.class_info.signals) == 2
        assert len(script.class_info.variables) >= 4
        assert len(script.class_info.functions) >= 6
        assert summary["name"] == "Player"
        assert "Sprite2D" in node_refs
        assert "AnimationPlayer" in node_refs
