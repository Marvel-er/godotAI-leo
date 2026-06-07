from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import List

from app.models.database import get_db, Skill
from app.models.schemas import SkillCreate, SkillUpdate, SkillResponse

router = APIRouter(prefix="/skills", tags=["skills"])

SYSTEM_SKILLS = [
    {"name": "gdscript-assistant", "description": "GDScript代码生成、审查和调试。提供Godot 4.x最佳实践、节点系统、信号处理、场景管理等专业技能。", "icon": "code", "category": "godot", "is_godot": True, "instructions": """## gdscript-assistant 技能文档

### 技能概述
本技能专注于GDScript语言的核心编程能力，提供代码生成、审查、调试和最佳实践指导。适用于Godot 4.x版本。

### 触发条件
当用户询问以下类型问题时自动激活：
- GDScript语法和语言特性
- 变量声明和类型注解
- 函数定义和参数传递
- 类和继承（class_name、extends）
- 信号连接和发射（signal、emit、connect）
- 节点获取（$、get_node、%路径）
- 脚本生命周期（_ready、_process、_physics_process）
- @export和@onready注解
- 数组和字典操作
- 错误处理和调试技巧
- 代码优化和重构建议

### 前置要求
- 已安装Godot 4.x引擎
- 了解基本编程概念
- 熟悉GDScript基础语法（可选）

### 使用步骤

#### 1. 代码生成流程
1. 描述所需功能或节点类型
2. 说明具体的输入/输出需求
3. 指定Godot版本（如适用）
4. 提供相关上下文（节点类型、父节点等）

#### 2. 代码审查流程
1. 粘贴待审查代码
2. 说明代码的预期行为
3. 指出具体问题或疑虑
4. 请求性能或最佳实践建议

#### 3. 调试流程
1. 提供错误信息或异常输出
2. 说明复现步骤
3. 分享相关代码片段
4. 描述预期vs实际行为

### 常见用例

#### 节点获取最佳实践
```gdscript
# 推荐：使用@onready
@onready var sprite: Sprite2D = $Sprite2D
@onready var label: Label = %MyLabel  # 使用唯一名称

# 不推荐：在_ready外获取
var sprite = $Sprite2D  # 可能在节点未加载时执行

# 动态获取
func get_child_by_type(node: Node, type: Variant) -> Node:
    for child in node.get_children():
        if child is type:
            return child
    return null
```

#### 信号系统
```gdscript
# 定义信号
signal health_changed(new_health: int)
signal player_died

# 连接信号
func _ready():
    player.health_changed.connect(_on_health_changed)
    # 带绑定参数
    button.pressed.connect(_on_button_pressed.bind("extra_arg"))

# 发射信号
func take_damage(amount: int):
    health -= amount
    health_changed.emit(health)
```

#### @export变量
```gdscript
@export var speed: float = 200.0
@export var player_name: String = "Hero"
@export var max_health: int = 100
@export var items: Array[String] = []
@export var target_node: NodePath
@export_group("Combat Settings")
@export var attack_power: float = 10.0
@export var attack_cooldown: float = 1.0
@export_subgroup("Special Abilities")
@export var can_double_jump: bool = false
```

### 故障排除

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 节点获取为null | 节点未加载或路径错误 | 使用@onready，检查节点路径 |
| 类型错误 | 类型注解不匹配 | 检查变量类型，使用as强制转换 |
| 信号未触发 | 连接失败或名称错误 | 检查connect调用，确认信号名称 |
| 函数未找到 | 方法名拼写错误 | 检查方法名，确认函数存在 |
| 循环引用 | 两个脚本互相引用 | 使用信号解耦，避免直接引用 |

### 性能考虑
- 缓存频繁访问的节点引用
- 避免在_process中创建新对象
- 使用类型注解提高性能
- 合理使用静态类型
- 预加载资源而非运行时加载
- 使用对象池管理频繁创建的对象
""",
    },
    {"name": "godot-3d-expert", "description": "Godot 3D开发专家。涵盖Node3D变换、MeshInstance3D、光照系统、3D物理和碰撞、材质和着色器等。", "icon": "cube", "category": "godot", "is_godot": True, "instructions": """## godot-3d-expert 技能文档

### 技能概述
本技能专注于Godot 3D开发的核心技术，涵盖3D场景构建、变换系统、光照、物理、材质和渲染优化。

### 触发条件
当用户询问以下类型问题时自动激活：
- Node3D变换（位置、旋转、缩放）
- MeshInstance3D网格和材质
- 3D相机控制和投影
- DirectionalLight3D、OmniLight3D、SpotLight3D
- 3D碰撞体和物理刚体
- 3D场景组织和优化
- 材质和纹理设置
- 3D动画和骨骼动画
- 天空盒和环境设置
- 3D性能优化技巧

### 前置要求
- 已安装Godot 4.x引擎
- 了解基础3D概念（坐标、向量、矩阵）
- 熟悉Godot 2D开发（推荐）

### 使用步骤

#### 1. 3D场景构建
1. 创建Node3D作为根节点
2. 添加MeshInstance3D作为可见对象
3. 配置CollisionShape3D用于物理
4. 添加光照和环境
5. 调整相机视角

#### 2. 变换操作
- 位置：`position = Vector3(x, y, z)`
- 旋转：`rotation = Vector3(x, y, z)` 或使用 `rotate_y(angle)`
- 缩放：`scale = Vector3(x, y, z)`
- 全局变换：`global_position`、`global_rotation`

### 常见用例

#### 3D角色移动
```gdscript
extends CharacterBody3D

@export var speed: float = 5.0
@export var jump_velocity: float = 4.5

func _physics_process(delta: float) -> void:
    var input_dir = Input.get_vector("move_left", "move_right", "move_forward", "move_backward")
    var direction = (transform.basis * Vector3(input_dir.x, 0, input_dir.y)).normalized()
    
    if direction:
        velocity.x = direction.x * speed
        velocity.z = direction.z * speed
    else:
        velocity.x = move_toward(velocity.x, 0, speed)
        velocity.z = move_toward(velocity.z, 0, speed)
    
    move_and_slide()
```

#### 3D光照配置
```gdscript
# DirectionalLight3D（太阳光）
var sun = DirectionalLight3D.new()
sun.light_color = Color(1, 0.95, 0.8)
sun.energy = 1.0
sun.shadow_enabled = true
sun.shadow_max_distance = 50.0
add_child(sun)
```

### 故障排除

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 网格不显示 | 缺少材质或不可见 | 检查material_override，确认可见性 |
| 阴影异常 | 光照配置错误 | 调整shadow_max_distance和bias |
| 物理穿透 | 碰撞体配置错误 | 检查CollisionShape3D大小和位置 |
| 相机抖动 | 物理与渲染不同步 | 使用InterpolatedCamera3D |

### 性能考虑
- 使用LOD系统减少远处网格细节
- 合并静态网格减少绘制调用
- 合理设置阴影距离
- 使用光照贴图烘焙静态光照
- 限制可见的3D对象数量
- 使用可见性检测器优化更新
""",
    },
    {"name": "godot-performance", "description": "Godot性能优化专家。涵盖渲染优化、物理优化、脚本优化、内存管理、对象池模式、LOD、批处理等。", "icon": "zap", "category": "godot", "is_godot": True, "instructions": """## godot-performance 技能文档

### 技能概述
本技能专注于Godot游戏性能优化，涵盖渲染、物理、脚本、内存管理和架构层面的优化策略。

### 触发条件
当用户询问以下类型问题时自动激活：
- FPS下降和性能瓶颈分析
- 渲染优化（批处理、LOD、实例化）
- 物理系统优化
- 内存管理和泄漏排查
- 对象池实现
- 脚本性能优化
- 资源加载优化
- 多线程和异步处理
- 性能监控和调试工具
- 移动设备优化

### 前置要求
- 已安装Godot 4.x引擎
- 有基本的Godot开发经验
- 了解性能优化基础概念

### 使用步骤

#### 1. 性能分析流程
1. 使用性能监控器（FPS、绘制调用、内存）
2. 识别瓶颈（CPU/GPU/内存）
3. 使用Godot内置Profiler分析
4. 实施针对性优化
5. 验证优化效果

#### 2. 常见优化模式
- 对象池模式
- 懒加载模式
- 空间分区优化
- 可见性裁剪

### 常见用例

#### 对象池实现
```gdscript
extends Node

@export var pooled_scene: PackedScene
@export var pool_size: int = 20

var _pool: Array[Node] = []
var _active: Array[Node] = []

func _ready():
    for i in pool_size:
        var instance = pooled_scene.instantiate()
        instance.visible = false
        add_child(instance)
        _pool.append(instance)

func get_instance() -> Node:
    var instance: Node = null
    if _pool.size() > 0:
        instance = _pool.pop_back()
    else:
        instance = pooled_scene.instantiate()
        add_child(instance)
    
    instance.visible = true
    _active.append(instance)
    return instance

func return_instance(instance: Node):
    instance.visible = false
    _active.erase(instance)
    _pool.append(instance)
```

#### 性能监控
```gdscript
func print_performance_stats():
    var fps = Performance.get_monitor(Performance.TIME_FPS)
    var frame_time = Performance.get_monitor(Performance.TIME_PROCESS)
    var draw_calls = Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
    var memory = Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0
    
    print("FPS: %.1f | Frame: %.2fms | Draw Calls: %d | Memory: %.1fMB" % [
        fps, frame_time, draw_calls, memory
    ])
```

### 故障排除

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| FPS波动大 | 垃圾回收 | 避免频繁创建/销毁对象 |
| 内存持续增长 | 内存泄漏 | 使用queue_free()，断开信号 |
| 绘制调用过高 | 未使用批处理 | 合并材质，使用相同纹理 |
| 加载时间过长 | 资源过大 | 使用异步加载，压缩资源 |

### 性能考虑
- 目标FPS：60fps（PC/主机），30fps（移动）
- 绘制调用：<1000（移动端<200）
- 内存使用：<500MB（PC），<200MB（移动）
- 帧时间：<16.67ms（60fps）
- 使用对象池管理频繁创建的对象
- 预加载而非运行时加载
- 合理使用visible属性控制更新
""",
    },
    {"name": "godot-ui-designer", "description": "Godot UI设计专家。涵盖Control节点布局、Container布局容器、Theme主题系统、响应式UI设计等。", "icon": "layout", "category": "godot", "is_godot": True, "instructions": """## godot-ui-designer 技能文档

### 技能概述
本技能专注于Godot UI系统设计，涵盖Control节点、布局容器、主题系统、响应式设计和动画交互。

### 触发条件
当用户询问以下类型问题时自动激活：
- Control节点使用和配置
- HBoxContainer/VBoxContainer/GridContainer布局
- 锚点和边距设置
- Theme主题和样式定制
- 按钮、标签、进度条等UI元素
- 响应式UI适配
- UI动画和过渡效果
- 输入处理和焦点管理
- UI缩放和DPI适配
- 自定义UI控件开发

### 前置要求
- 已安装Godot 4.x引擎
- 了解基础UI概念
- 熟悉Godot节点系统

### 使用步骤

#### 1. UI创建流程
1. 添加Control节点作为根
2. 选择合适的Container布局
3. 设置锚点和边距
4. 配置主题和样式
5. 添加交互逻辑

#### 2. 布局选择指南
- HBoxContainer：水平排列
- VBoxContainer：垂直排列
- GridContainer：网格布局
- MarginContainer：边距控制
- CenterContainer：居中对齐
- AspectRatioContainer：比例保持

### 常见用例

#### 响应式游戏HUD
```gdscript
extends Control

@onready var health_bar: ProgressBar = $MarginContainer/VBoxContainer/HealthBar
@onready var score_label: Label = $MarginContainer/VBoxContainer/ScoreLabel

func _ready():
    # 设置锚点
    anchors_preset = Control.PRESET_FULL_RECT
    
func update_health(current: float, max_health: float):
    health_bar.value = (current / max_health) * 100

func update_score(score: int):
    score_label.text = "Score: %d" % score
```

#### 主题配置
```gdscript
# 代码创建主题
var theme = Theme.new()
theme.set_color("font_color", "Label", Color.WHITE)
theme.set_font_size("font_size", "Label", 16)
theme.set_color("font_color", "Button", Color(0.9, 0.9, 0.9))
theme.set_constant("corner_radius", "Button", 4)
```

### 故障排除

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 控件重叠 | 布局配置错误 | 检查Container设置和边距 |
| UI不跟随窗口 | 锚点设置错误 | 使用预设锚点或手动设置 |
| 文字不显示 | 字体缺失或颜色问题 | 检查字体文件，调整颜色 |
| 按钮无响应 | 焦点或输入问题 | 检查mouse_filter属性 |

### 性能考虑
- 避免在UI中使用复杂Shader
- 使用纹理图集减少绘制调用
- 合理设置UI更新频率
- 使用VisibilityNotifier控制更新
- 预加载UI资源
""",
    },
    {"name": "godot-animator", "description": "Godot动画专家。涵盖AnimationPlayer关键帧、AnimationTree状态机、Tween补间、AnimatedSprite2D帧动画等。", "icon": "animation", "category": "godot", "is_godot": True, "instructions": """## godot-animator 技能文档

### 技能概述
本技能专注于Godot动画系统，涵盖AnimationPlayer、AnimationTree、Tween补间动画、帧动画和动画混合。

### 触发条件
当用户询问以下类型问题时自动激活：
- AnimationPlayer关键帧动画
- AnimationTree状态机和混合
- Tween补间动画创建
- AnimatedSprite2D帧动画
- 骨骼动画和Skeleton2D
- 动画混合和过渡
- 动画回调和信号
- 代码驱动动画
- 动画性能优化
- 动画编辑器使用技巧

### 前置要求
- 已安装Godot 4.x引擎
- 了解基础动画概念
- 熟悉Godot节点系统

### 使用步骤

#### 1. AnimationPlayer使用
1. 添加AnimationPlayer节点
2. 创建新动画
3. 添加关键帧（位置、旋转、缩放等）
4. 设置过渡曲线
5. 配置循环和混合

#### 2. Tween使用
1. 创建Tween：`create_tween()`
2. 添加属性动画
3. 设置持续时间和缓动
4. 链式调用创建序列

### 常见用例

#### Tween补间动画
```gdscript
func animate_position(target_pos: Vector2, duration: float = 1.0):
    var tween = create_tween()
    tween.set_trans(Tween.TRANS_CUBIC)
    tween.set_ease(Tween.EASE_OUT)
    tween.tween_property(self, "position", target_pos, duration)
    return tween

func animate_fade_in(duration: float = 0.5):
    var tween = create_tween()
    tween.tween_property(self, "modulate:a", 1.0, duration)

# 链式动画
func animate_sequence():
    var tween = create_tween()
    tween.tween_property($Sprite, "scale", Vector2(1.2, 1.2), 0.3)
    tween.tween_property($Sprite, "scale", Vector2(1.0, 1.0), 0.3)
    tween.tween_callback(func(): print("动画完成"))
```

#### AnimationTree控制
```gdscript
@onready var anim_tree: AnimationTree = $AnimationTree
@onready var state_machine = anim_tree["parameters/playback"]

func _ready():
    anim_tree.active = true

func play_idle():
    state_machine.travel("Idle")

func play_run():
    state_machine.travel("Run")

func play_attack():
    state_machine.travel("Attack")
    # 等待动画完成
    await anim_tree.animation_finished
    state_machine.travel("Idle")
```

### 故障排除

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 动画不播放 | AnimationTree未激活 | 检查active属性 |
| 关键帧不生效 | 轨道配置错误 | 检查属性路径 |
| Tween异常 | 属性类型不匹配 | 确保值类型匹配 |
| 动画卡顿 | 关键帧间隔过大 | 增加关键帧密度 |

### 性能考虑
- 使用AnimationTree替代多个AnimationPlayer
- 缓存动画引用避免重复创建
- 合理设置动画更新频率
- 使用Tween替代代码动画
- 预加载动画资源
""",
    },
    {"name": "godot-multiplayer", "description": "Godot网络开发专家。涵盖SceneMultiplayer、RPC远程调用、MultiplayerSynchronizer、客户端-服务器架构等。", "icon": "network", "category": "godot", "is_godot": True, "instructions": """## godot-multiplayer 技能文档

### 技能概述
本技能专注于Godot多人游戏开发，涵盖网络架构、RPC远程调用、同步机制、客户端-服务器模式和网络优化。

### 触发条件
当用户询问以下类型问题时自动激活：
- SceneMultiplayerPeer配置
- RPC远程调用（@rpc注解）
- MultiplayerSynchronizer同步
- 客户端-服务器架构
- P2P网络模式
- 网络延迟和丢包处理
- 玩家加入和离开管理
- 网络房间和匹配系统
- 网络性能优化
- 网络安全和反作弊

### 前置要求
- 已安装Godot 4.x引擎
- 了解基础网络概念
- 熟悉Godot单玩家开发

### 使用步骤

#### 1. 服务器创建
1. 创建ENetMultiplayerPeer
2. 创建服务器或连接到服务器
3. 设置multiplayer.multiplayer_peer
4. 加载游戏场景

#### 2. RPC配置
- @rpc("authority", "call_remote", "reliable")
- @rpc("any_peer", "call_remote", "unreliable")
- @rpc("authority", "call_local", "reliable")

### 常见用例

#### 创建多人游戏服务器
```gdscript
extends Node

const PORT = 9000
const MAX_PLAYERS = 4

func create_server():
    var peer = ENetMultiplayerPeer.new()
    var error = peer.create_server(PORT, MAX_PLAYERS)
    if error != OK:
        print("创建服务器失败")
        return
    
    multiplayer.multiplayer_peer = peer
    multiplayer.peer_connected.connect(_on_player连接)
    multiplayer.peer_disconnected.connect(_on玩家离开)
    
    # 加载游戏场景
    get_tree().change_scene_to_file("res://scenes/game.tscn")

func join_server(address: String):
    var peer = ENetMultiplayerPeer.new()
    var error = peer.create_client(address, PORT)
    if error != OK:
        print("连接失败")
        return
    
    multiplayer.multiplayer_peer = peer

func _on_player连接(id: int):
    print("玩家 %d 加入" % id)

func _on玩家离开(id: int):
    print("玩家 %d 离开" % id)
```

#### RPC远程调用
```gdscript
@rpc("authority", "call_remote", "reliable")
func player_jumped():
    # 在所有客户端播放跳跃动画
    $AnimationPlayer.play("jump")

@rpc("any_peer", "call_remote", "unreliable")
func update_position(new_pos: Vector3):
    # 同步位置
    position = new_pos

func _physics_process(delta):
    if is_multiplayer_authority():
        # 只有权威端发送更新
        update_position.rpc(position)
```

### 故障排除

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| RPC未调用 | 权限配置错误 | 检查@rpc参数和authority |
| 同步延迟大 | 网络配置问题 | 使用ENet，优化同步频率 |
| 玩家不同步 | 权威设置错误 | 确保正确的multiplayer_authority |
| 连接失败 | 端口或防火墙 | 检查端口，配置防火墙 |

### 性能考虑
- 使用ENet而非WebSocket
- 优化同步频率（10-20Hz）
- 使用不可靠传输用于位置更新
- 实现客户端预测
- 使用插值平滑同步
""",
    },
    {"name": "godot-shader", "description": "Godot着色器编程专家。涵盖Spatial/CanvasItem着色器、Uniform参数、内置变量和函数、视觉效果等。", "icon": "palette", "category": "godot", "is_godot": True, "instructions": """## godot-shader 技能文档

### 技能概述
本技能专注于Godot着色器编程，涵盖2D/3D着色器、Uniform参数、内置变量、纹理操作和视觉效果实现。

### 触发条件
当用户询问以下类型问题时自动激活：
- CanvasItem着色器（2D）
- Spatial着色器（3D）
- Particle着色器
- Uniform参数和注解
- 内置变量（UV、TIME、VERTEX等）
- 纹理采样和操作
- 数学函数和噪声
- 后处理效果
- 着色器性能优化
- ShaderMaterial创建和使用

### 前置要求
- 已安装Godot 4.x引擎
- 了解基础着色器概念
- 熟悉线性代数和三角函数

### 使用步骤

#### 1. 创建着色器
1. 创建ShaderMaterial
2. 新建Shader资源
3. 编写着色器代码
4. 配置Uniform参数
5. 应用到材质

#### 2. 着色器类型
- canvas_item：2D节点
- spatial：3D网格
- particles：粒子系统

### 常见用例

#### 2D溶解效果
```glsl
shader_type canvas_item;

uniform sampler2D noise_texture;
uniform float dissolve_amount: hint_range(0.0, 1.0) = 0.0;
uniform vec4 edge_color: source_color = vec4(1.0, 0.5, 0.0, 1.0);

void fragment() {
    vec4 texture_color = texture(TEXTURE, UV);
    float noise = texture(noise_texture, UV).r;
    
    if (noise < dissolve_amount) {
        discard;
    }
    
    // 边缘发光
    float edge = smoothstep(dissolve_amount, dissolve_amount + 0.1, noise);
    vec3 color = mix(edge_color.rgb, texture_color.rgb, edge);
    
    COLOR = vec4(color, texture_color.a);
}
```

#### 3D水面效果
```glsl
shader_type spatial;

uniform float wave_speed = 1.0;
uniform float wave_height = 0.1;
uniform float wave_frequency = 2.0;

void vertex() {
    vec3 pos = VERTEX;
    float wave = sin(pos.x * wave_frequency + TIME * wave_speed) * 
                 cos(pos.z * wave_frequency + TIME * wave_speed) * wave_height;
    pos.y += wave;
    VERTEX = pos;
}
```

### 故障排除

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 着色器不生效 | 材质未应用 | 检查material属性 |
| UV错误 | UV通道未启用 | 使用正确的UV通道 |
| 性能问题 | 复杂计算 | 简化算法，使用纹理 |
| 颜色异常 | 颜色空间错误 | 检查sRGB设置 |

### 性能考虑
- 避免在着色器中使用复杂分支
- 使用纹理替代复杂计算
- 合理设置Uniform更新频率
- 使用低精度类型（float vs half）
- 预计算静态值
""",
    },
    {"name": "godot-plugin-dev", "description": "Godot插件开发专家。涵盖EditorPlugin编辑器插件、@tool脚本、自定义Inspector、自定义节点类型等。", "icon": "puzzle", "category": "godot", "is_godot": True, "instructions": """## godot-plugin-dev 技能文档

### 技能概述
本技能专注于Godot编辑器插件开发，涵盖EditorPlugin、@tool脚本、自定义Inspector、自定义节点和编辑器扩展。

### 触发条件
当用户询问以下类型问题时自动激活：
- EditorPlugin创建和配置
- @tool脚本使用
- 自定义Inspector属性
- 自定义节点类型
- 编辑器菜单扩展
- 插件配置和打包
- 编辑器快捷键
- 自定义资源类型
- 编辑器对话框
- 插件发布和共享

### 前置要求
- 已安装Godot 4.x引擎
- 熟悉Godot基础和GDScript
- 了解编辑器界面

### 使用步骤

#### 1. 创建插件
1. 创建插件目录结构
2. 编写plugin.cfg配置文件
3. 创建主插件脚本
4. 实现_editor_entered和_editor_exited
5. 启用插件测试

#### 2. 目录结构
```
addons/
  my_plugin/
    plugin.cfg
    my_plugin.gd
    icons/
      icon.svg
```

### 常见用例

#### 基础插件模板
```gdscript
@tool
extends EditorPlugin

const PLUGIN_NAME = "My Custom Plugin"

func _enter_tree():
    # 添加自定义节点类型
    add_custom_type("MyNode", "Node2D", preload("my_node.gd"), preload("icon.svg"))
    
    # 添加菜单项
    add_tool_menu_item("My Tool", self._on_tool_activated)
    
    print(PLUGIN_NAME + " 已启用")

func _exit_tree():
    # 清理资源
    remove_custom_type("MyNode")
    remove_tool_menu_item("My Tool")
    
    print(PLUGIN_NAME + " 已禁用")

func _on_tool_activated():
    print("工具被激活")
```

#### 自定义Inspector
```gdscript
@tool
extends EditorInspectorPlugin

func _can_handle(object):
    return object is MyCustomNode

func _parse_property(object, type, name, hint_type, hint_string, usage_flags, wide):
    if name == "my_property":
        # 添加自定义编辑器
        var editor = MyPropertyEditor.new()
        add_property_editor("my_property", editor)
        return true
    return false
```

### 故障排除

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 插件未加载 | 配置错误 | 检查plugin.cfg格式 |
| @tool不执行 | 脚本未标记 | 添加@tool注解 |
| 自定义节点异常 | 类型未注册 | 检查add_custom_type |
| 编辑器崩溃 | 无限循环 | 检查_tool脚本逻辑 |

### 性能考虑
- 避免在编辑器中执行重计算
- 使用@onready缓存节点
- 合理处理编辑器状态
- 及时清理资源
""",
    },
    {"name": "godot-advanced-architecture", "description": "Godot高级架构设计专家。涵盖状态机（分层/推送）、行为树、效用AI、多人同步优化、网络延迟减少、物理引擎高级应用等。", "icon": "cpu", "category": "godot", "is_godot": True, "instructions": """## godot-advanced-architecture 技能文档

### 技能概述
本技能专注于Godot高级架构设计，涵盖复杂状态机、AI行为系统、网络优化、物理引擎高级应用、渲染优化和存档系统设计。

### 触发条件
当用户询问以下类型问题时自动激活：
- 分层状态机（Hierarchical State Machine）
- 推送状态机（Pushdown State Machine）
- 行为树（Behavior Tree）实现
- 效用AI（Utility AI）设计
- 群体AI行为（Flocking）
- 多人同步优化策略
- 网络延迟减少技术
- 物理引擎高级应用
- 高级渲染技术
- 存档系统设计
- 数据管理和序列化
- 复杂游戏架构模式

### 前置要求
- 已安装Godot 4.x引擎
- 熟悉Godot基础开发
- 了解设计模式和架构概念
- 有实际项目开发经验

### 使用步骤

#### 1. 架构设计流程
1. 分析游戏需求和复杂度
2. 选择合适的架构模式
3. 设计核心系统接口
4. 实现和测试各个模块
5. 集成和优化整体系统

#### 2. 架构选择指南
- 简单游戏：状态模式
- 复杂AI：行为树或效用AI
- 多人游戏：客户端-服务器+预测
- 物理密集：自定义物理管理
- 大型项目：模块化+信号解耦

### 常见用例

#### 分层状态机
```gdscript
class_name HierarchicalStateMachine extends Node

var current_parent_state: String = ""
var current_child_state: String = ""
var parent_states: Dictionary = {}
var child_states: Dictionary = {}

func register_parent_state(name: String, state_data: Dictionary):
    parent_states[name] = state_data

func register_child_state(parent: String, name: String, state_data: Dictionary):
    if not child_states.has(parent):
        child_states[parent] = {}
    child_states[parent][name] = state_data

func transition_to_parent(new_parent: String):
    if current_parent_state:
        _exit_parent_state(current_parent_state)
    current_parent_state = new_parent
    current_child_state = ""
    _enter_parent_state(new_parent)

func transition_to_child(parent: String, new_child: String):
    if current_child_state:
        _exit_child_state(current_parent_state, current_child_state)
    current_parent_state = parent
    current_child_state = new_child
    _enter_child_state(parent, new_child)
```

#### 行为树实现
```gdscript
class_name BehaviorTree extends Node

var root: BehaviorNode
var blackboard: Dictionary = {}

func _process(delta):
    root.tick(self, blackboard)

class_name BehaviorNode extends Node

enum State { SUCCESS, FAILURE, RUNNING }

func tick(tree: BehaviorTree, blackboard: Dictionary) -> State:
    return State.SUCCESS
```

### 故障排除

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 状态转换异常 | 转换条件错误 | 检查状态守卫 |
| AI行为异常 | 行为树配置错误 | 检查节点优先级 |
| 网络不同步 | 同步频率问题 | 优化同步策略 |
| 物理不稳定 | 力施加错误 | 检查物理参数 |

### 性能考虑
- 使用对象池管理状态实例
- 优化AI更新频率
- 使用空间分区优化查询
- 实现增量存档
- 合理使用异步操作
""",
    },
    {"name": "godot-beginners-guide", "description": "Godot 4新手入门指南。基于《Godot 4 for Beginners》教程，涵盖编辑器操作、资源系统、瓦片地图、相机控制、场景管理、寻路、光照、粒子特效、游戏架构等完整开发流程。", "icon": "book", "category": "godot", "is_godot": True, "instructions": """## godot-beginners-guide 技能文档

### 技能概述
本技能基于《Godot 4 for Beginners》教程，为新手提供从零基础到完整游戏开发的系统化指导。涵盖编辑器使用、核心系统操作、最佳实践和常见问题解决。

### 触发条件
当用户询问以下类型问题时自动激活：
- Godot编辑器操作和界面使用
- 项目创建和初始设置
- 节点添加、配置和场景管理
- 资源系统使用（preload、load、res://、user://）
- TileMap瓦片地图创建和编辑
- Camera2D相机控制和视口设置
- 场景切换和异步加载
- NavigationAgent寻路系统
- 光照和阴影配置
- 粒子系统创建和调整
- 游戏架构和组织建议
- 新手常见问题和错误排查

### 前置要求
- 已安装Godot 4.x引擎
- 了解基本编程概念（变量、函数、条件判断）
- 无需Godot使用经验

### 使用步骤

#### 1. 基础操作流程
1. 创建新项目：选择渲染器（Forward+/Mobile）和2D/3D模式
2. 配置项目设置：窗口大小、输入映射、自动加载、物理参数
3. 创建第一个场景：添加根节点、配置子节点、保存场景
4. 编写第一个脚本：使用@export、@onready注解、实现基础移动
5. 测试和调试：F5运行、查看输出面板、使用断点

#### 2. 编辑器核心操作
- 创建节点：Ctrl+A 或点击"添加节点"按钮
- 重命名：F2 或双击节点名
- 复制/粘贴：Ctrl+C / Ctrl+V
- 保存场景：Ctrl+S
- 运行：F5（完整项目）/ F6（当前场景）
- 调试：F8（远程场景树）

#### 3. 资源管理
```gdscript
# 预加载（编译时加载，推荐用于已知资源）
var player_texture = preload("res://assets/player.png")
var enemy_scene = preload("res://scenes/enemy.tscn")

# 运行时加载（用于动态加载）
var resource = load("res://data/item.tres")

# 路径规则
# res:// - 只读资源路径
# user:// - 可写用户数据路径（存档、配置）
```

### 常见用例

#### 创建2D平台游戏
1. 创建CharacterBody2D作为玩家
2. 添加Sprite2D和CollisionShape2D
3. 实现移动和跳跃逻辑
4. 配置TileMap作为关卡
5. 添加Camera2D跟随玩家

#### 创建瓦片地图关卡
1. 添加TileMap节点
2. 创建TileSet资源
3. 配置瓦片大小和碰撞形状
4. 使用绘制工具编辑地图
5. 添加导航层用于寻路

#### 实现场景切换
```gdscript
# 基本切换
get_tree().change_scene_to_file("res://scenes/level2.tscn")

# 带过渡效果
func transition_with_fade(target_scene: String, duration: float = 0.5):
    var overlay = ColorRect.new()
    overlay.color = Color.BLACK
    overlay.rect_size = get_viewport_rect().size
    add_child(overlay)
    
    var tween = create_tween()
    tween.tween_property(overlay, "modulate:a", 1, duration / 2)
    await tween.finished
    
    get_tree().change_scene_to_file(target_scene)
```

### 故障排除

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 节点获取失败 | 路径错误或节点未加载 | 使用@onready、检查节点路径 |
| 碰撞不生效 | 层/掩码配置错误 | 检查collision_layer和collision_mask |
| 信号未触发 | 连接错误或名称不匹配 | 检查connect调用和信号名称 |
| 物理异常 | 在_process处理移动 | 改用_physics_process |
| 内存泄漏 | 使用free()删除节点 | 改用queue_free() |
| 资源加载失败 | 路径错误或文件不存在 | 检查res://路径，确认文件存在 |

### 性能考虑
- 避免在_process中做复杂计算
- 使用信号替代轮询
- 预加载常用资源
- 使用对象池管理频繁创建/销毁的对象
- 合理设置物理层减少碰撞检测
- 使用VisibilityNotifier控制更新逻辑

### 学习路径建议
1. 从2D简单游戏开始（如平台跳跃、顶部射击）
2. 掌握场景树结构和节点系统
3. 理解信号系统和节点间通信
4. 学习GDScript基础语法和类型系统
5. 实践项目组织和代码复用
6. 逐步过渡到3D开发和高级主题
""",
    },
    {"name": "godot-cookbook-expert", "description": "Godot 4 Cookbook实战专家。基于《Godot 4 Game Development Cookbook》，涵盖GDScript 2.0高级特性、Vulkan渲染、着色器、音频系统、物理引擎、TileMap、Blender导入、动画编辑器、多人游戏等50+实战配方。", "icon": "book-open", "category": "godot", "is_godot": True, "instructions": """## godot-cookbook-expert 技能文档

### 技能概述
本技能基于《Godot 4 Game Development Cookbook》(Jeff Johnson著)，提供50+实战配方，涵盖GDScript 2.0、Vulkan渲染、着色器增强、音频系统、2D/3D物理、TileMap系统、Blender导入、动画编辑器、多人游戏工作流等核心技术领域。

### 触发条件
当用户询问以下类型问题时自动激活：

**GDScript 2.0高级特性（关键词）**：
- @export注解、@export_range、@export_enum、@export_flags
- @onready、@rpc、@icon、@tool注解
- 属性getters和setters、property
- await关键字、协程、异步操作
- super关键字、类继承
- 类型化数组 Array[T]
- Lambda函数、匿名函数
- Callable与信号连接

**Vulkan渲染（关键词）**：
- Forward+渲染器、Mobile渲染器、Compatibility渲染器
- 2D光照、2D后处理、SDF字体
- DirectionalLight3D、OmniLight3D、SpotLight3D
- 光照贴图烘焙、LightmapGI
- SSAO、SSR、SDFGI、屏幕空间效果
- Compute Shader、Vulkan优化
- 渲染器选择、批处理、LOD

**着色器增强（关键词）**：
- CanvasItem着色器、Spatial着色器、Particle着色器
- 溶解效果、水波纹效果、PBR材质
- 地形着色器、多纹理混合
- 后处理着色器、SCREEN_TEXTURE
- 着色器优化、hint注解
- smoothstep、mix、textureLod

**音频系统（关键词）**：
- AudioStreamPlayer、AudioStreamPlayer2D、AudioStreamPlayer3D
- 音频总线、AudioServer
- 音乐管理、淡入淡出、fade
- 音效池、SoundPool
- 空间音频、3D音频
- 音频导入、WAV、OGG
- 动态音频、音频区域

**物理系统（关键词）**：
- CharacterBody2D/3D、RigidBody2D/3D、StaticBody2D/3D、Area2D/3D
- 物理材质、PhysicsMaterial
- 碰撞检测、射线检测、intersect_ray
- move_and_slide、move_toward
- 物理层、collision_layer、collision_mask
- 物理优化、物理调试

**TileMap系统（关键词）**：
- TileSet、TileSetAtlasSource
- 多层TileMap、图层
- 地形系统、Terrain
- 瓦片碰撞、One-Way Collision
- TileMap导航、NavigationAgent2D
- set_cell、get_cell、erase_cell

**Blender导入（关键词）**：
- GLTF导出、.glb、.gltf
- Blender导出设置、Apply Transform
- Godot导入配置、Import Meshes、Import Animations
- 骨骼动画、Skeleton3D
- 导入后处理、材质导入
- 导入优化、LOD生成

**动画系统（关键词）**：
- AnimationPlayer、AnimationTree
- 动画混合、AnimationNodeBlend2
- 状态机、AnimationNodeStateMachine
- 骨骼动画轨道、TYPE_SKELETON
- 动画回调、TYPE_METHOD
- Tween、程序化动画
- 动画优化、关键帧

**多人游戏（关键词）**：
- ENetMultiplayerPeer、SceneMultiplayer
- RPC、@rpc注解、authority、any_peer
- MultiplayerSynchronizer、MultiplayerSpawner
- UPnP、P2P网络
- 无头模式、headless、dedicated_server
- 客户端预测、插值同步
- 房间管理、匹配系统

### 前置要求
- 已安装Godot 4.x引擎
- 了解Godot基础操作和GDScript语法
- 有简单项目开发经验
- 推荐先掌握godot-beginners-guide技能内容

### 使用步骤

#### 1. 查询特定技术配方
描述你需要的具体技术实现，例如：
- "如何实现溶解效果的着色器？"
- "如何设置音频总线控制音量？"
- "如何配置TileMap的多层系统？"

#### 2. 请求代码示例
请求特定功能的完整代码示例：
- "给我GDScript 2.0属性getters/setters的示例"
- "如何创建音效池管理多个音效？"
- "AnimationTree状态机如何配置？"

#### 3. 故障排查
描述遇到的问题：
- "导入的Blender模型缩放不正确"
- "RPC调用没有生效"
- "物理碰撞检测不准确"

### 常见用例

#### GDScript 2.0注解系统
```gdscript
@export var health: int = 100
@export_range(0, 100, 5) var speed: float
@export_enum("Warrior", "Mage", "Rogue") var char_class: String
@export_flags("Fire", "Water", "Earth", "Wind") var elements: int
@export_group("Combat")
@export var attack_power: float = 10.0
@export_subgroup("Special")
@export var ultimate_damage: float = 100.0
```

#### Vulkan渲染器配置
```gdscript
# Forward+渲染器（高端PC）
# 支持1000+光源、Compute Shader

# Mobile渲染器（移动设备）
# 性能优化、兼容性好

# Compatibility渲染器（老旧硬件）
# OpenGL ES 3.0兼容
```

#### 音频总线控制
```gdscript
func set_music_volume(db: float):
    var bus_idx = AudioServer.get_bus_index("Music")
    AudioServer.set_bus_volume_db(bus_idx, db)

func toggle_mute(bus_name: String, muted: bool):
    var bus_idx = AudioServer.get_bus_index(bus_name)
    AudioServer.set_bus_mute(bus_idx, muted)
```

#### TileMap多层配置
```gdscript
# 层0: 背景层
tile_map.set_cell(0, Vector2i(0, 0), 0, Vector2i(0, 0))
# 层1: 装饰层
tile_map.set_cell(1, Vector2i(0, 0), 0, Vector2i(1, 0))
# 层2: 前景层
tile_map.set_cell(2, Vector2i(0, 0), 0, Vector2i(2, 0))
```

#### RPC远程调用
```gdscript
@rpc("authority", "call_remote", "reliable")
func player_jumped():
    $AnimationPlayer.play("jump")

@rpc("any_peer", "call_remote", "unreliable")
func update_position(pos: Vector3):
    position = pos
```

### 故障排除

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 模型导入缩放错误 | Blender未应用变换 | Ctrl+A > Scale应用变换 |
| RPC未调用 | 权限配置错误 | 检查@rpc参数和authority |
| 材质丢失 | 纹理路径错误 | 确保纹理路径正确，重新导入 |
| 物理穿透 | 碰撞体配置错误 | 检查CollisionShape大小和位置 |
| 动画不播放 | AnimationTree未激活 | 检查active属性 |
| TileMap瓦片不显示 | 源ID或坐标错误 | 检查source_id和atlas_coords |
| 音频无声 | 总线静音或音量过低 | 检查AudioServer总线设置 |
| 着色器不生效 | 材质未应用 | 检查material属性 |

### 性能考虑
- 根据目标平台选择合适渲染器
- 使用音效池管理并发音效
- 优化TileMap层数和瓦片尺寸
- 使用简单碰撞形状减少物理计算
- 预加载动画和着色器资源
- 使用ENet获得低延迟多人游戏体验
- 优化同步频率和传输类型
- 使用光照贴图减少实时光源

### Cookbook章节映射
- 第1章: Godot 4编辑器探索
- 第2章: GDScript 2.0迁移
- 第3章: Vulkan 2D/3D渲染
- 第4章: 着色器增强
- 第5章: 音频系统
- 第6章: 2D/3D物理
- 第7章: TileSet/TileMap
- 第8章: Blender导入
- 第9章: 动画编辑器
- 第10章: 多人游戏工作流
""",
    },
    {"name": "godot-design-patterns", "description": "Godot 4 GDScript核心设计模式专家。涵盖状态机（FSM/HSM）、对象池、组件系统、Autoload单例、事件总线、Resource数据化、存档系统等7大生产级模式，源自randroids-dojo/skills和antigravity-awesome-skills项目。", "icon": "boxes", "category": "godot", "is_godot": True, "instructions": """## godot-design-patterns 技能文档

### 技能概述
本技能整合了多个开源项目中最成熟的Godot 4 GDScript设计模式，提供可直接复用的生产级代码模板。

### 触发条件
- 状态机设计（角色状态、AI行为、游戏流程）
- 对象池实现（子弹、粒子、敌人复用）
- 组件化架构（HealthComponent、HitboxComponent）
- 全局事件总线设计
- Resource数据驱动设计
- 存档/读档系统实现
- Autoload单例管理

### 核心模式

#### 1. 状态机模式
```gdscript
class_name StateMachine extends Node

@export var initial_state: State
var current_state: State
var states: Dictionary = {}

func _ready() -> void:
    for child in get_children():
        if child is State:
            states[child.name.to_lower()] = child
            child.state_machine = self
    if initial_state:
        current_state = initial_state
        current_state.enter()

func _process(delta: float) -> void:
    if current_state:
        current_state.update(delta)

func _physics_process(delta: float) -> void:
    if current_state:
        current_state.physics_update(delta)

func transition_to(new_state_name: String) -> void:
    if not states.has(new_state_name):
        return
    current_state.exit()
    current_state = states[new_state_name]
    current_state.enter()

class_name State extends Node
var state_machine: StateMachine
func enter() -> void: pass
func exit() -> void: pass
func update(_delta: float) -> void: pass
func physics_update(_delta: float) -> void: pass
func handle_input(_event: InputEvent) -> void: pass
```

#### 2. 对象池模式
```gdscript
class_name ObjectPool extends Node

@export var scene: PackedScene
@export var pool_size: int = 20
var pool: Array[Node] = []

func _ready() -> void:
    for i in pool_size:
        var obj = scene.instantiate()
        obj.visible = false
        obj.process_mode = Node.PROCESS_MODE_DISABLED
        add_child(obj)
        pool.append(obj)

func spawn() -> Node:
    for obj in pool:
        if not obj.visible:
            obj.visible = true
            obj.process_mode = Node.PROCESS_MODE_INHERIT
            if obj.has_method("on_spawn"):
                obj.on_spawn()
            return obj
    var new_obj = scene.instantiate()
    add_child(new_obj)
    pool.append(new_obj)
    return new_obj

func despawn(obj: Node) -> void:
    obj.visible = false
    obj.process_mode = Node.PROCESS_MODE_DISABLED
    if obj.has_method("on_despawn"):
        obj.on_despawn()
```

#### 3. 组件系统
```gdscript
class_name HealthComponent extends Node

signal health_changed(new_health: float, max_health: float)
signal died

@export var max_health: float = 100.0
var current_health: float
var is_invulnerable: bool = false

func _ready() -> void:
    current_health = max_health

func take_damage(amount: float) -> void:
    if is_invulnerable:
        return
    current_health = clampf(current_health - amount, 0.0, max_health)
    health_changed.emit(current_health, max_health)
    if current_health <= 0.0:
        died.emit()

func heal(amount: float) -> void:
    current_health = clampf(current_health + amount, 0.0, max_health)
    health_changed.emit(current_health, max_health)
```

#### 4. 事件总线（Autoload）
```gdscript
extends Node

signal player_hit(damage: float, source: Node)
signal enemy_killed(enemy: Node, position: Vector2)
signal item_picked_up(item_id: StringName)
signal level_completed(level_id: int)
signal game_over(reason: String)
```

#### 5. Resource数据驱动
```gdscript
class_name CharacterStats extends Resource

@export var max_health: float = 100.0
@export var move_speed: float = 200.0
@export var attack_power: float = 10.0
@export var defense: float = 5.0
@export var attack_speed: float = 1.0

func duplicate_for_runtime() -> CharacterStats:
    return duplicate(true)
```

#### 6. 存档系统
```gdscript
class_name SaveSystem extends Node

const SAVE_PATH = "user://save.dat"
const SAVE_KEY = "my_secret_key"

func save_game(data: Dictionary) -> Error:
    var json_str = JSON.stringify(data)
    var file = FileAccess.open_encrypted_with_pass(SAVE_PATH, FileAccess.WRITE, SAVE_KEY)
    if not file:
        return FileAccess.get_open_error()
    file.store_string(json_str)
    file.close()
    return OK

func load_game() -> Variant:
    if not FileAccess.file_exists(SAVE_PATH):
        return null
    var file = FileAccess.open_encrypted_with_pass(SAVE_PATH, FileAccess.READ, SAVE_KEY)
    if not file:
        return null
    var json_str = file.get_as_text()
    file.close()
    var json = JSON.new()
    if json.parse(json_str) != OK:
        return null
    return json.data
```

### 反模式
- 不要在_process中频繁创建新对象，使用对象池
- 不要使用深层继承链，优先组合模式
- 不要让节点直接引用其他节点的内部状态，使用信号解耦
- 不要在Autoload中存储过多状态，使用Resource数据化
""",
    },
    {"name": "godot-rpg-systems", "description": "Godot 4 RPG属性与效果系统专家。涵盖属性管理（生命/法力/攻击/防御）、Buff/Debuff效果系统、伤害公式计算器、等级系统、标签系统等，源自godot-attributes和forge-godot项目。", "icon": "shield", "category": "godot", "is_godot": True, "instructions": """## godot-rpg-systems 技能文档

### 技能概述
本技能提供完整的RPG属性管理系统，包括属性定义、效果应用、伤害计算、堆叠策略等。

### 触发条件
- RPG属性系统设计（HP/MP/ATK/DEF）
- Buff/Debuff效果实现
- 伤害公式计算
- 等级和经验系统
- 标签系统设计
- 效果堆叠策略

### 核心系统

#### 1. 属性系统（Attribute）
```gdscript
class_name GameAttribute extends RefCounted

signal value_changed(old_value: float, new_value: float)

var id: StringName
var base_value: float
var current_value: float
var min_value: float = 0.0
var max_value: float = INF
var modifiers: Array[AttributeModifier] = []

func _init(p_id: StringName, p_base: float) -> void:
    id = p_id
    base_value = p_base
    _recalculate()

func add_modifier(mod: AttributeModifier) -> void:
    modifiers.append(mod)
    _recalculate()

func remove_modifier(mod: AttributeModifier) -> void:
    modifiers.erase(mod)
    _recalculate()

func _recalculate() -> void:
    var old = current_value
    var flat_bonus := 0.0
    var percent_bonus := 0.0
    for mod in modifiers:
        match mod.type:
            0: flat_bonus += mod.value
            1: percent_bonus += mod.value
    current_value = clampf(base_value * (1.0 + percent_bonus) + flat_bonus, min_value, max_value)
    if old != current_value:
        value_changed.emit(old, current_value)
```

#### 2. 效果系统（Effect）
```gdscript
class_name GameEffect extends Resource

enum DurationType { INSTANT, TIMED, INFINITE }
enum StackMode { DENY, SEPARATE, COMBINE }

@export var id: StringName
@export var display_name: String
@export var duration_type: DurationType
@export var duration: float = 0.0
@export var period: float = 0.0
@export var stack_mode: StackMode
@export var max_stacks: int = 1
@export var modifiers: Array[AttributeModifier] = []

class ActiveEffect:
    var effect: GameEffect
    var remaining_duration: float
    var stack_count: int = 1
    var time_since_last_tick: float = 0.0
```

#### 3. 伤害公式
```gdscript
static func calculate_damage(
    attack: float, defense: float, 
    crit_rate: float, crit_damage: float,
    element_multiplier: float = 1.0
) -> Dictionary:
    var is_crit = randf() < crit_rate
    var base_damage = maxf(attack - defense * 0.5, 1.0)
    var crit_mult = crit_damage if is_crit else 1.0
    var final_damage = base_damage * crit_mult * element_multiplier
    return {"damage": roundi(final_damage), "is_critical": is_crit}
```

### 反模式
- 不要直接修改属性值，始终通过效果系统
- 不要在每帧计算属性，使用脏标记按需重算
- 不要忽略效果的清理（移除时必须撤销所有修改）
""",
    },
    {"name": "godot-combat-systems", "description": "Godot 4战斗系统专家。涵盖命中框/受伤框架构、连击系统、无敌帧、击退效果、弹幕系统等，源自gd-agentic-skills项目。", "icon": "swords", "category": "godot", "is_godot": True, "instructions": """## godot-combat-systems 技能文档

### 技能概述
本技能提供完整的2D/3D战斗系统实现方案。

### 触发条件
- 命中框/受伤框设计
- 连击系统实现
- 无敌帧和闪避
- 击退和击飞效果
- 弹幕系统
- 伤害数字显示

### 核心组件

#### 1. 命中框（Hitbox）
```gdscript
class_name Hitbox extends Area2D

signal hit_landed(hurtbox: Hurtbox, damage_data: DamageData)

@export var damage: float = 10.0
@export var knockback_force: float = 200.0
@export var knockback_direction: Vector2 = Vector2.RIGHT
@export var hitstun_duration: float = 0.2

func _ready() -> void:
    area_entered.connect(_on_area_entered)

func _on_area_entered(area: Area2D) -> void:
    if area is Hurtbox:
        var data = DamageData.new()
        data.damage = damage
        data.knockback = knockback_direction * knockback_force
        data.hitstun = hitstun_duration
        data.source = get_parent()
        area.take_damage(data)
        hit_landed.emit(area, data)
```

#### 2. 受伤框（Hurtbox）
```gdscript
class_name Hurtbox extends Area2D

signal damage_taken(data: DamageData)
signal invulnerability_started
signal invulnerability_ended

@export var health_component: HealthComponent
@export var invulnerability_time: float = 0.5
var is_invulnerable: bool = false

func take_damage(data: DamageData) -> void:
    if is_invulnerable:
        return
    if health_component:
        health_component.take_damage(data.damage)
    damage_taken.emit(data)
    if invulnerability_time > 0:
        start_invulnerability()

func start_invulnerability() -> void:
    is_invulnerable = true
    invulnerability_started.emit()
    await get_tree().create_timer(invulnerability_time).timeout
    is_invulnerable = false
    invulnerability_ended.emit()
```

#### 3. 连击系统
```gdscript
class_name ComboSystem extends Node

signal combo_updated(combo_count: int)
signal combo_reset

@export var combo_window: float = 1.0
var combo_count: int = 0
var combo_timer: float = 0.0

func register_hit() -> void:
    combo_count += 1
    combo_timer = combo_window
    combo_updated.emit(combo_count)

func _process(delta: float) -> void:
    if combo_count > 0:
        combo_timer -= delta
        if combo_timer <= 0:
            combo_count = 0
            combo_reset.emit()
```

### 反模式
- 不要在碰撞回调中直接修改节点位置，使用物理引擎
- 不要忽略击退方向的归一化
- 不要用Timer节点替代短暂的等待，用await更简洁
""",
    },
    {"name": "godot-inventory-quest", "description": "Godot 4背包与任务系统专家。涵盖格子背包、物品堆叠、装备系统、拖放UI、任务追踪、目标进度、奖励发放等，源自gd-agentic-skills项目。", "icon": "package", "category": "godot", "is_godot": True, "instructions": """## godot-inventory-quest 技能文档

### 技能概述
本技能提供完整的背包和任务系统实现方案。

### 触发条件
- 背包系统设计（格子、堆叠、容量）
- 物品数据定义
- 装备系统
- 拖放UI交互
- 任务追踪系统
- 目标进度管理

### 核心系统

#### 1. 物品数据（Resource）
```gdscript
class_name ItemData extends Resource

enum ItemType { CONSUMABLE, EQUIPMENT, MATERIAL, QUEST }
enum EquipSlot { WEAPON, ARMOR, HELMET, BOOTS, ACCESSORY }

@export var id: StringName
@export var display_name: String
@export var description: String
@export var icon: Texture2D
@export var item_type: ItemType
@export var max_stack: int = 1
@export var equip_slot: EquipSlot
@export var stats: Dictionary = {}
```

#### 2. 背包系统
```gdscript
class_name Inventory extends Resource

signal inventory_changed

@export var size: int = 20
var slots: Array[InventorySlot] = []

func _init() -> void:
    for i in size:
        slots.append(InventorySlot.new())

func add_item(item: ItemData, amount: int = 1) -> int:
    var remaining = amount
    for slot in slots:
        if slot.item == item and slot.amount < item.max_stack:
            var can_add = mini(remaining, item.max_stack - slot.amount)
            slot.amount += can_add
            remaining -= can_add
            if remaining <= 0:
                break
    if remaining > 0:
        for slot in slots:
            if slot.item == null:
                slot.item = item
                slot.amount = mini(remaining, item.max_stack)
                remaining -= slot.amount
                if remaining <= 0:
                    break
    inventory_changed.emit()
    return remaining

func remove_item(item: ItemData, amount: int = 1) -> bool:
    var remaining = amount
    for slot in slots:
        if slot.item == item:
            var remove = mini(remaining, slot.amount)
            slot.amount -= remove
            remaining -= remove
            if slot.amount <= 0:
                slot.item = null
            if remaining <= 0:
                break
    inventory_changed.emit()
    return remaining <= 0
```

#### 3. 任务系统
```gdscript
class_name Quest extends Resource

enum QuestState { NOT_STARTED, ACTIVE, COMPLETED, FAILED }

@export var id: StringName
@export var title: String
@export var description: String
@export var objectives: Array[QuestObjective] = []
@export var rewards: Dictionary = {}
var state: QuestState = QuestState.NOT_STARTED

func check_completion() -> bool:
    for obj in objectives:
        if not obj.is_completed:
            return false
    return true

class_name QuestObjective extends Resource
@export var description: String
@export var target_count: int = 1
var current_count: int = 0
var is_completed: bool = false

func progress(amount: int = 1) -> void:
    current_count = mini(current_count + amount, target_count)
    is_completed = current_count >= target_count
```

### 反模式
- 不要使用数组嵌套数组实现背包，用专门的Slot类
- 不要在UI层直接操作背包数据，通过信号驱动
- 不要忽略物品的空值检查
""",
    },
    {"name": "godot-save-scene", "description": "Godot 4存档与场景管理专家。涵盖JSON/二进制序列化、加密存档、版本迁移、异步场景加载、过渡动画、场景缓存等，源自gd-agentic-skills和antigravity项目。", "icon": "database", "category": "godot", "is_godot": True, "instructions": """## godot-save-scene 技能文档

### 技能概述
本技能提供完整的存档系统和场景管理方案。

### 触发条件
- 存档/读档功能实现
- 游戏数据序列化
- 场景异步加载
- 场景过渡动画
- 场景缓存管理

### 核心系统

#### 1. 存档管理器
```gdscript
class_name SaveManager extends Node

const SAVE_DIR = "user://saves/"
const MAX_SLOTS = 5

func save_to_slot(slot: int, data: Dictionary) -> Error:
    DirAccess.make_dir_recursive_absolute(SAVE_DIR)
    var path = SAVE_DIR + "slot_%d.save" % slot
    var file = FileAccess.open(path, FileAccess.WRITE)
    if not file:
        return FileAccess.get_open_error()
    data["_version"] = 1
    data["_timestamp"] = Time.get_unix_time_from_system()
    file.store_var(data)
    file.close()
    return OK

func load_from_slot(slot: int) -> Variant:
    var path = SAVE_DIR + "slot_%d.save" % slot
    if not FileAccess.file_exists(path):
        return null
    var file = FileAccess.open(path, FileAccess.READ)
    if not file:
        return null
    var data = file.get_var()
    file.close()
    if data is Dictionary:
        data = _migrate_save(data)
    return data

func _migrate_save(data: Dictionary) -> Dictionary:
    var version = data.get("_version", 0)
    if version < 1:
        pass
    return data
```

#### 2. 场景管理器
```gdscript
class_name SceneManager extends Node

signal scene_loading(progress: float)
signal scene_loaded

@export var transition_scene: PackedScene
var _loaded_scenes: Dictionary = {}

func change_scene(path: String, use_transition: bool = true) -> void:
    if use_transition and transition_scene:
        var trans = transition_scene.instantiate()
        get_tree().root.add_child(trans)
        await trans.fade_in()
    
    if _loaded_scenes.has(path):
        get_tree().change_scene_to_packed(_loaded_scenes[path])
    else:
        ResourceLoader.load_threaded_request(path)
        while true:
            var progress_array: Array[float] = []
            var status = ResourceLoader.load_threaded_get_status(path, progress_array)
            if status == ResourceLoader.THREAD_LOAD_LOADED:
                var packed = ResourceLoader.load_threaded_get(path)
                _loaded_scenes[path] = packed
                get_tree().change_scene_to_packed(packed)
                break
            elif status == ResourceLoader.THREAD_LOAD_FAILED:
                push_error("Failed to load scene: " + path)
                break
            scene_loading.emit(progress_array[0] if progress_array.size() > 0 else 0.0)
            await get_tree().process_frame
    
    if use_transition and transition_scene:
        var trans = get_tree().root.get_child(-1)
        if trans.has_method("fade_out"):
            await trans.fade_out()
    scene_loaded.emit()
```

### 反模式
- 不要在主线程中同步加载大场景，使用异步加载
- 不要忘记处理存档版本迁移
- 不要存储Node引用，存储路径或ID
""",
    },
    {"name": "godot-ai-pathfinding", "description": "Godot 4 AI与寻路系统专家。涵盖NavigationAgent2D/3D、行为树、效用AI、A*寻路、RVO避障、AI感知系统等，源自gd-agentic-skills和forge-godot项目。", "icon": "brain", "category": "godot", "is_godot": True, "instructions": """## godot-ai-pathfinding 技能文档

### 技能概述
本技能提供完整的AI系统和寻路方案。

### 触发条件
- AI寻路系统设计
- 行为树实现
- 效用AI系统
- 巡逻/追踪/逃跑行为
- 感知系统（视觉、听觉）

### 核心系统

#### 1. NavigationAgent寻路
```gdscript
extends CharacterBody2D

@export var speed: float = 150.0
@onready var nav_agent: NavigationAgent2D = $NavigationAgent2D

var target_position: Vector2

func move_to(target: Vector2) -> void:
    nav_agent.target_position = target

func _physics_process(_delta: float) -> void:
    if nav_agent.is_navigation_finished():
        return
    var next_pos = nav_agent.get_next_path_position()
    var direction = global_position.direction_to(next_pos)
    velocity = direction * speed
    move_and_slide()
```

#### 2. 简单行为树
```gdscript
class_name BTNode extends Node

enum Status { RUNNING, SUCCESS, FAILURE }

func tick(actor: Node, blackboard: Dictionary) -> Status:
    return Status.FAILURE

class_name BTSelector extends BTNode
func tick(actor: Node, blackboard: Dictionary) -> Status:
    for child in get_children():
        var status = child.tick(actor, blackboard)
        if status != Status.FAILURE:
            return status
    return Status.FAILURE

class_name BTSequence extends BTNode
func tick(actor: Node, blackboard: Dictionary) -> Status:
    for child in get_children():
        var status = child.tick(actor, blackboard)
        if status != Status.SUCCESS:
            return status
    return Status.SUCCESS

class_name BTCondition extends BTNode
@export var check_key: String
func tick(_actor: Node, blackboard: Dictionary) -> Status:
    return Status.SUCCESS if blackboard.get(check_key, false) else Status.FAILURE
```

#### 3. AI感知系统
```gdscript
class_name AIPerception extends Node

signal target_detected(target: Node2D)
signal target_lost

@export var detection_range: float = 200.0
@export var detection_angle: float = 90.0
@export var detection_layer: int = 1

var detected_target: Node2D = null

func _physics_process(_delta: float) -> void:
    var space = get_world_2d().direct_space_state
    var targets = get_tree().get_nodes_in_group("player")
    for target in targets:
        if _can_see(target, space):
            if detected_target != target:
                detected_target = target
                target_detected.emit(target)
            return
    if detected_target:
        detected_target = null
        target_lost.emit()

func _can_see(target: Node2D, space: PhysicsDirectSpaceState2D) -> bool:
    var dir = global_position.direction_to(target.global_position)
    var angle = rad_to_deg(dir.angle_to(transform.x))
    if absf(angle) > detection_angle / 2.0:
        return false
    if global_position.distance_to(target.global_position) > detection_range:
        return false
    var query = PhysicsRayQueryParameters2D.create(global_position, target.global_position, detection_layer)
    var result = space.intersect_ray(query)
    return result.is_empty()
```

### 反模式
- 不要每帧重新计算路径，仅在目标变化时计算
- 不要在行为树中使用sleep/wait，用RUNNING状态
- 不要忽略NavigationRegion的烘焙
""",
    },
    {"name": "godot-procedural-gen", "description": "Godot 4程序化生成专家。涵盖FastNoiseLite噪声、瓦片地图生成、地牢生成、波函数坍缩(WFC)、分块流式加载等，源自gd-agentic-skills项目。", "icon": "shuffle", "category": "godot", "is_godot": True, "instructions": """## godot-procedural-gen 技能文档

### 技能概述
本技能提供各种程序化内容生成方案。

### 触发条件
- 随机地图/关卡生成
- 噪声地形生成
- 地牢/房间生成
- 分块世界加载
- 种子化随机

### 核心系统

#### 1. 噪声地形生成
```gdscript
extends TileMapLayer

@export var width: int = 100
@export var height: int = 100
@export var noise_seed: int = 0
@export var scale: float = 0.05
@export var water_level: float = -0.2
@export var mountain_level: float = 0.5

var noise = FastNoiseLite.new()

func _ready() -> void:
    noise.seed = noise_seed
    noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
    generate()

func generate() -> void:
    for x in width:
        for y in height:
            var val = noise.get_noise_2d(x * scale, y * scale)
            var tile: Vector2i
            if val < water_level:
                tile = Vector2i(0, 0)  # water
            elif val < mountain_level:
                tile = Vector2i(1, 0)  # grass
            else:
                tile = Vector2i(2, 0)  # mountain
            set_cell(Vector2i(x, y), 0, tile)
```

#### 2. BSP地牢生成
```gdscript
class_name DungeonGenerator extends RefCounted

var rooms: Array[Rect2i] = []
var corridors: Array[Array] = []

func generate(map_width: int, map_height: int, min_room: int, max_room: int, max_rooms: int) -> Array:
    var rng = RandomNumberGenerator.new()
    for i in max_rooms:
        var w = rng.randi_range(min_room, max_room)
        var h = rng.randi_range(min_room, max_room)
        var x = rng.randi_range(1, map_width - w - 1)
        var y = rng.randi_range(1, map_height - h - 1)
        var new_room = Rect2i(x, y, w, h)
        var overlaps = false
        for room in rooms:
            if new_room.intersects(room):
                overlaps = true
                break
        if not overlaps:
            rooms.append(new_room)
    for i in range(1, rooms.size()):
        var prev_center = rooms[i - 1].get_center()
        var curr_center = rooms[i].get_center()
        corridors.append([prev_center, curr_center])
    return [rooms, corridors]
```

### 反模式
- 不要使用randi()/randf()，使用RandomNumberGenerator保持种子一致性
- 不要在生成过程中阻塞主线程，分帧生成
- 不要忽略边界检查
""",
    },
    {"name": "godot-testing-ci", "description": "Godot 4测试与CI/CD专家。涵盖GUT单元测试、GdUnit4测试、PlayGodot自动化测试、无头导出、GitHub Actions集成等，源自randroids-dojo/skills和gd-agentic-skills项目。", "icon": "check-circle", "category": "godot", "is_godot": True, "instructions": """## godot-testing-ci 技能文档

### 技能概述
本技能提供完整的测试框架和CI/CD集成方案。

### 触发条件
- 单元测试编写
- 自动化测试配置
- CI/CD流水线搭建
- 无头构建和导出
- 测试覆盖率分析

### 核心系统

#### 1. GUT单元测试
```gdscript
extends GutTest

func test_health_damage():
    var health = HealthComponent.new()
    health.max_health = 100.0
    health._ready()
    health.take_damage(30.0)
    assert_eq(health.current_health, 70.0, "Health should be 70 after 30 damage")

func test_health_cannot_go_negative():
    var health = HealthComponent.new()
    health.max_health = 100.0
    health._ready()
    health.take_damage(150.0)
    assert_eq(health.current_health, 0.0, "Health should not go below 0")

func test_invulnerability():
    var health = HealthComponent.new()
    health.max_health = 100.0
    health._ready()
    health.is_invulnerable = true
    health.take_damage(50.0)
    assert_eq(health.current_health, 100.0, "Invulnerable entity should not take damage")
```

#### 2. GitHub Actions配置
```yaml
name: Godot CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: chickensoft-games/setup-godot@v2
        with:
          version: 4.3.0
      - name: Run Tests
        run: godot --headless -s res://addons/gdUnit4/bin/GdUnitCmdTool.gd --run
      - name: Export Web
        run: godot --headless --export-release "Web" build/web/index.html
```

#### 3. 无头导出
```bash
# 导出Web版本
godot --headless --export-release "Web" build/web/index.html

# 导出Windows版本
godot --headless --export-release "Windows" build/windows/game.exe

# 导出Linux版本
godot --headless --export-release "Linux" build/linux/game.x86_64
```

### 反模式
- 不要跳过测试直接部署
- 不要在测试中依赖特定的执行顺序
- 不要忽略CI失败的构建
""",
    },
    {"name": "cli-hub-meta-skill", "description": "Discover agent-native CLIs for professional software. Access the live catalog to find tools for creative workflows, productivity, AI, and more.", "icon": "terminal", "category": "cli", "is_godot": False},
    {"name": "cli-anything-zoom", "description": "Command-line interface for Zoom - CLI harness for Zoom manage meetings, participants, and recordings from the command line.", "icon": "terminal", "category": "cli", "is_godot": False},
    {"name": "cli-anything-zotero", "description": "CLI harness for Zotero reference management.", "icon": "terminal", "category": "cli", "is_godot": False},
    {"name": "web-dev", "description": "Create production-grade web interfaces with high design quality. Build websites, web apps, and web-based games from scratch.", "icon": "code", "category": "web", "is_godot": False},
    {"name": "ui-ux-pro-max", "description": "UI/UX design intelligence for web and mobile. Includes 50+ styles, 161 color palettes, 57 font pairings across 10 stacks.", "icon": "layout", "category": "design", "is_godot": False},
    {"name": "gstack", "description": "GStack turns AI into a virtual software development team. 25 specialist roles as slash commands.", "icon": "team", "category": "workflow", "is_godot": False},
    {"name": "superpowers", "description": "A complete software development workflow for coding agents with brainstorming, TDD, systematic debugging, and more.", "icon": "rocket", "category": "workflow", "is_godot": False},
    {"name": "imagegen-frontend-web", "description": "Elite frontend image-direction skill for generating premium, conversion-aware website design references.", "icon": "image", "category": "design", "is_godot": False},
]


_system_skills_initialized = False


async def _ensure_system_skills(db: AsyncSession):
    global _system_skills_initialized
    if _system_skills_initialized:
        return

    result = await db.execute(select(Skill).where(Skill.is_system == True))
    existing = {s.name for s in result.scalars().all()}
    skills_to_add = []
    for sk in SYSTEM_SKILLS:
        if sk["name"] not in existing:
            skill = Skill(
                name=sk["name"],
                description=sk["description"],
                icon=sk["icon"],
                category=sk["category"],
                is_godot=sk["is_godot"],
                is_system=True,
            )
            skills_to_add.append(skill)
    if skills_to_add:
        db.add_all(skills_to_add)
        await db.commit()
    _system_skills_initialized = True


@router.get("", response_model=List[SkillResponse])
async def list_skills(db: AsyncSession = Depends(get_db)):
    await _ensure_system_skills(db)
    result = await db.execute(select(Skill).order_by(Skill.is_system.desc(), Skill.created_at.desc()))
    skills = result.scalars().all()
    return [
        SkillResponse(
            id=s.id,
            name=s.name,
            description=s.description,
            instructions=s.instructions,
            icon=s.icon,
            category=s.category,
            is_godot=s.is_godot,
            is_system=s.is_system,
            owner_id=s.owner_id,
            created_at=s.created_at,
            updated_at=s.updated_at,
        )
        for s in skills
    ]


@router.post("", response_model=SkillResponse, status_code=201)
async def create_skill(data: SkillCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Skill).where(Skill.name == data.name))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="技能名称已存在")

    skill = Skill(
        name=data.name,
        description=data.description,
        instructions=data.instructions,
        icon=data.icon,
        category=data.category,
        is_godot=data.is_godot,
        is_system=False,
    )
    db.add(skill)
    await db.commit()
    await db.refresh(skill)
    return SkillResponse(
        id=skill.id,
        name=skill.name,
        description=skill.description,
        instructions=skill.instructions,
        icon=skill.icon,
        category=skill.category,
        is_godot=skill.is_godot,
        is_system=skill.is_system,
        owner_id=skill.owner_id,
        created_at=skill.created_at,
        updated_at=skill.updated_at,
    )


@router.put("/{skill_id}", response_model=SkillResponse)
async def update_skill(skill_id: str, data: SkillUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Skill).where(Skill.id == skill_id))
    skill = result.scalar_one_or_none()
    if not skill:
        raise HTTPException(status_code=404, detail="技能不存在")
    if skill.is_system:
        raise HTTPException(status_code=403, detail="系统技能不可编辑")

    ALLOWED_UPDATE_FIELDS = {"name", "description", "instructions", "icon", "category", "is_godot"}

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field in ALLOWED_UPDATE_FIELDS:
            setattr(skill, field, value)

    await db.commit()
    await db.refresh(skill)
    return SkillResponse(
        id=skill.id,
        name=skill.name,
        description=skill.description,
        instructions=skill.instructions,
        icon=skill.icon,
        category=skill.category,
        is_godot=skill.is_godot,
        is_system=skill.is_system,
        owner_id=skill.owner_id,
        created_at=skill.created_at,
        updated_at=skill.updated_at,
    )


@router.delete("/{skill_id}")
async def delete_skill(skill_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Skill).where(Skill.id == skill_id))
    skill = result.scalar_one_or_none()
    if not skill:
        raise HTTPException(status_code=404, detail="技能不存在")
    if skill.is_system:
        raise HTTPException(status_code=403, detail="系统技能不可删除")

    await db.execute(delete(Skill).where(Skill.id == skill_id))
    await db.commit()
    return {"message": "技能已删除"}
