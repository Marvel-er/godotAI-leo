GODOT_KNOWLEDGE_BASE = [
    {
        "id": "gdscript_basics",
        "category": "GDScript",
        "title": "GDScript基础语法",
        "content": """GDScript是Godot引擎的原生脚本语言，语法类似Python。

基础语法：
- 变量声明：var health = 100
- 常量：const MAX_SPEED = 200
- 类型注解：var speed: float = 10.0
- 函数定义：func _ready(): 或 func move(direction: Vector2) -> void:
- 信号：signal health_changed
- 导出变量：@export var speed: float = 100.0

控制流：
- if/elif/else
- for i in range(10):
- while condition:
- match value:
  1:
    print("one")
  2:
    print("two")""",
        "keywords": ["gdscript", "变量", "函数", "信号", "语法", "基础"]
    },
    {
        "id": "scene_tree",
        "category": "场景系统",
        "title": "场景树和节点",
        "content": """Godot使用场景树结构组织游戏元素。

核心概念：
- Node：场景树的基本单位
- Scene：节点的集合，可以实例化
- Root：场景树的根节点
- Children：节点的子节点

常用节点类型：
- Node2D：2D变换节点
- Sprite2D：2D精灵
- CharacterBody2D：2D角色体
- RigidBody2D：2D刚体
- Area2D：2D区域
- Camera2D：2D相机
- TileMap：瓦片地图
- AnimationPlayer：动画播放器
- AudioStreamPlayer：音频播放器

节点操作：
- add_child(node)：添加子节点
- remove_child(node)：移除子节点
- get_node("path")：获取节点
- queue_free()：延迟删除节点""",
        "keywords": ["场景", "节点", "树", "Node", "Scene", "2D"]
    },
    {
        "id": "physics_2d",
        "category": "物理系统",
        "title": "2D物理系统",
        "content": """Godot的2D物理系统用于处理碰撞和物理模拟。

CharacterBody2D（角色体）：
- 用于玩家和NPC等可控角色
- 使用velocity属性控制移动
- move_and_slide()：移动并处理碰撞
- is_on_floor()：检测是否在地面
- is_on_wall()：检测是否碰墙

RigidBody2D（刚体）：
- 受物理引擎控制
- gravity_scale：重力缩放
- linear_velocity：线速度
- apply_central_force(force)：施加力

Area2D（区域）：
- 用于检测物体进出
- body_entered信号
- body_exited信号
- monitoring/monitorable属性

碰撞层和掩码：
- collision_layer：物体所在的层
- collision_mask：物体检测的层
- 通过层和掩码控制碰撞关系""",
        "keywords": ["物理", "碰撞", "2D", "CharacterBody", "RigidBody", "Area"]
    },
    {
        "id": "input_handling",
        "category": "输入系统",
        "title": "输入处理",
        "content": """Godot的输入系统支持键盘、鼠标、手柄等多种输入方式。

输入映射（InputMap）：
- 在项目设置中定义动作
- Action：抽象的输入动作
- 可以绑定多个物理按键

输入检测：
- Input.is_action_pressed("ui_accept")：检测动作是否按下
- Input.is_action_just_pressed("jump")：检测动作是否刚按下
- Input.is_action_just_released("jump")：检测动作是否刚释放
- Input.get_axis("move_left", "move_right")：获取轴输入
- Input.get_vector("left", "right", "up", "down")：获取向量输入

鼠标输入：
- event is InputEventMouseButton
- event.button_index == MOUSE_BUTTON_LEFT
- event.position：鼠标位置

_input(event)：处理所有输入
_unhandled_input(event)：处理未处理的输入""",
        "keywords": ["输入", "键盘", "鼠标", "手柄", "Input", "按键"]
    },
    {
        "id": "signals",
        "category": "信号系统",
        "title": "信号和连接",
        "content": """信号是Godot的观察者模式实现，用于节点间通信。

定义信号：
signal health_changed(new_health)
signal died

发送信号：
health_changed.emit(current_health)
emit_signal("health_changed", current_health)

连接信号：
- 代码连接：node.signal_name.connect(callable)
- 编辑器连接：在节点面板的信号选项卡中

Callable：
- Callable(self, "_on_health_changed")
- func_name.bind(arg1, arg2)：绑定参数

await信号：
await signal_name
await get_tree().create_timer(1.0).timeout

常见内置信号：
- ready：节点准备好
- tree_entered：进入场景树
- tree_exiting：退出场景树
- process(delta)：每帧调用""",
        "keywords": ["信号", "Signal", "连接", "观察者", "通信", "emit"]
    },
    {
        "id": "animation",
        "category": "动画系统",
        "title": "动画系统",
        "content": """Godot提供强大的动画系统。

AnimationPlayer：
- 创建和播放动画
- 可以动画化任何属性
- 支持关键帧、贝塞尔曲线
- 可以调用方法

Tween动画：
var tween = create_tween()
tween.tween_property(sprite, "position", Vector2(100, 0), 1.0)
tween.tween_property(sprite, "modulate:a", 0, 0.5)

AnimationTree：
- 用于复杂的动画状态机
- 支持混合、过渡
- StateMachine：状态机模式
- BlendTree：混合树模式

帧动画（AnimatedSprite2D）：
- 使用SpriteFrames资源
- 可以定义多个动画
- play("run")播放动画""",
        "keywords": ["动画", "Animation", "Tween", "AnimationPlayer", "关键帧"]
    },
    {
        "id": "ui_system",
        "category": "UI系统",
        "title": "UI控件系统",
        "content": """Godot的UI系统基于Control节点。

常用UI控件：
- Label：文本标签
- Button：按钮
- TextEdit：文本编辑
- LineEdit：单行输入
- RichTextLabel：富文本
- TextureRect：图片显示
- Panel：面板
- Container：布局容器
- HBoxContainer：水平布局
- VBoxContainer：垂直布局
- GridContainer：网格布局
- TabContainer：选项卡容器

锚点和边距：
- anchor_left/top/right/bottom
- offset_left/top/right/bottom
- grow_horizontal/grow_vertical

主题系统：
- 自定义主题资源
- 设置字体、颜色、样式
- 覆盖特定控件的主题

信号：
- pressed：按钮按下
- text_changed：文本变化
- item_selected：列表项选择""",
        "keywords": ["UI", "界面", "控件", "Button", "Label", "Container", "布局"]
    },
    {
        "id": "3d_basics",
        "category": "3D开发",
        "title": "3D开发基础",
        "content": """Godot支持完整的3D游戏开发。

3D节点类型：
- Node3D：3D基础节点
- MeshInstance3D：3D网格
- Camera3D：3D相机
- DirectionalLight3D：方向光
- OmniLight3D：点光源
- SpotLight3D：聚光灯
- CharacterBody3D：3D角色体
- RigidBody3D：3D刚体
- StaticBody3D：静态体

3D变换：
- position：位置（Vector3）
- rotation：旋转（Vector3，弧度）
- scale：缩放（Vector3）
- global_position：全局位置

材质和着色器：
- StandardMaterial3D：标准材质
- ShaderMaterial：自定义着色器
- 纹理、法线贴图、高光

导入3D模型：
- 支持glTF、FBX、OBJ等格式
- 导入设置中配置
- 可以自定义导入后处理""",
        "keywords": ["3D", "Node3D", "Mesh", "Camera", "Light", "模型", "材质"]
    },
    {
        "id": "project_structure",
        "category": "项目管理",
        "title": "项目文件结构",
        "content": """Godot项目的标准文件结构：

project.godot：项目配置文件
- 渲染设置
- 输入映射
- 自动加载
- 窗口设置

.godot/：引擎缓存目录
- 导入的资源缓存
- 不应提交到版本控制

.tscn：场景文件
- 文本格式的场景描述
- 包含节点树和资源引用

.gd：GDScript脚本文件
.res/.tres：二进制资源文件
.import：导入配置文件
.cfg：配置文件

推荐结构：
res://
├── scenes/      # 场景文件
├── scripts/     # 脚本文件
├── assets/      # 资源文件
│   ├── sprites/ # 精灵图
│   ├── audio/   # 音频
│   └── fonts/   # 字体
├── addons/      # 插件
└── data/        # 数据文件""",
        "keywords": ["项目", "文件", "结构", "目录", "组织", "管理"]
    },
    {
        "id": "performance",
        "category": "性能优化",
        "title": "性能优化技巧",
        "content": """Godot性能优化的关键领域：

渲染优化：
- 使用LOD（细节层次）
- 启用遮挡剔除
- 减少绘制调用（Batching）
- 使用MultiMeshInstance3D
- 合理使用材质和纹理

物理优化：
- 简化碰撞形状
- 使用静态体
- 合理设置物理层
- 减少活跃的物理体数量

脚本优化：
- 避免在_process中做复杂计算
- 使用信号代替轮询
- 对象池模式重用节点
- 使用call_deferred延迟调用

内存管理：
- 及时释放不用的资源
- queue_free()删除节点
- 预加载常用资源preload()
- 使用WeakRef避免循环引用

性能分析：
- 使用监视器面板
- print调试信息
- Profiler分析脚本""",
        "keywords": ["性能", "优化", "渲染", "物理", "内存", "调优", "FPS"]
    },
    {
        "id": "networking",
        "category": "网络",
        "title": "网络游戏开发",
        "content": """Godot的网络功能：

高层API：
- ENetMultiplayerPeer：可靠的UDP
- WebSocketMultiplayerPeer：WebSocket
- SceneMultiplayer：场景同步

RPC远程调用：
@rpc("authority")
func update_score(score):
    # 只在服务端调用，在客户端执行

@rpc("any_peer", "reliable")
func send_message(msg):
    # 任何端都可以调用

节点复制：
- MultiplayerSynchronizer：同步属性
- MultiplayerSpawner：同步生成

权威模式：
- is_multiplayer_authority()：判断是否权威
- multiplayer.get_unique_id()：获取唯一ID
- multiplayer.get_remote_sender_id()：获取发送者ID

常见架构：
- 客户端-服务器模式
- 对等网络模式
- 状态同步 vs 帧同步""",
        "keywords": ["网络", "多人", "联机", "RPC", "同步", "Multiplayer"]
    },
    {
        "id": "addons_plugins",
        "category": "插件系统",
        "title": "编辑器插件开发",
        "content": """Godot支持通过GDScript开发编辑器插件。

插件结构：
addons/
└── my_plugin/
    ├── plugin.cfg      # 插件配置
    ├── plugin.gd       # 插件脚本
    └── ...             # 其他文件

plugin.cfg示例：
[plugin]
name="My Plugin"
description="插件描述"
author="作者"
version="1.0"
script="plugin.gd"

plugin.gd：
@tool
extends EditorPlugin

func _enter_tree():
    # 插件激活时调用
    add_custom_type("MyNode", "Node", preload("my_node.gd"), preload("icon.svg"))

func _exit_tree():
    # 插件停用时调用
    remove_custom_type("MyNode")

自定义Inspector：
- EditorInspectorPlugin
- 自定义属性编辑器

工具模式：
- @tool注解使脚本在编辑器中运行
- Engine.is_editor_hint()判断是否在编辑器""",
        "keywords": ["插件", "Plugin", "编辑器", "工具", "扩展", "Addon"]
    },
    {
        "id": "export_publish",
        "category": "发布",
        "title": "项目导出和发布",
        "content": """Godot项目导出流程：

导出模板：
- 下载并安装导出模板
- 编辑器 > 管理导出模板
- 可以自定义导出模板

导出设置：
- 导出 > 导出项目
- 选择平台（Windows、macOS、Linux、Android、iOS、Web）
- 配置导出选项

平台特定设置：
Windows：
- 可执行文件图标
- 代码签名
- 嵌入PCK

Android：
- 签名密钥
- 包名和版本
- 权限设置

iOS：
- Bundle ID
- 签名证书
- Provisioning Profile

Web：
- 导出为HTML5
- 支持WebAssembly
- 自定义HTML模板

资源导出：
- 导出时排除不需要的资源
- 资源过滤器设置
- PCK文件打包""",
        "keywords": ["导出", "发布", "打包", "平台", "Android", "iOS", "Web"]
    },
    {
        "id": "shader_programming",
        "category": "着色器",
        "title": "着色器编程",
        "content": """Godot使用类GLSL的着色器语言。

着色器类型：
- Spatial：3D空间着色器
- CanvasItem：2D着色器
- Particles：粒子着色器
- Sky：天空着色器
- Fog：雾效着色器

基本结构：
shader_type spatial;

uniform sampler2D texture_albedo : source_color;
uniform float metallic : hint_range(0.0, 1.0) = 0.0;

void vertex() {
    // 顶点变换
}

void fragment() {
    // 片段处理
    ALBEDO = texture(texture_albedo, UV).rgb;
    METALLIC = metallic;
}

void light() {
    // 光照处理
}

常用内置变量：
- ALBEDO：基础颜色
- NORMAL：法线
- METALLIC：金属度
- ROUGHNESS：粗糙度
- UV：纹理坐标
- VERTEX：顶点位置""",
        "keywords": ["着色器", "Shader", "材质", "GLSL", "渲染", "效果"]
    },
    {
        "id": "audio_system",
        "category": "音频",
        "title": "音频系统",
        "content": """Godot的音频系统支持2D和3D音频。

音频节点：
- AudioStreamPlayer：普通音频
- AudioStreamPlayer2D：2D位置音频
- AudioStreamPlayer3D：3D位置音频

音频总线：
- Audio Bus系统
- 可以添加效果（回声、混响等）
- 控制音量和静音

音频格式支持：
- WAV：无压缩
- OGG Vorbis：有损压缩
- MP3：有损压缩

代码控制：
audio_player.stream = preload("res://audio/music.ogg")
audio_player.play()
audio_player.stop()
audio_player.volume_db = -10  # 分贝
audio_player.pitch_scale = 1.5

3D音频设置：
- 衰减模型
- 最大距离
- 多普勒效应

音频效果：
- AudioEffectReverb：混响
- AudioEffectDelay：延迟
- AudioEffectCompressor：压缩器""",
        "keywords": ["音频", "声音", "Audio", "音乐", "音效", "BGM"]
    },
    {
        "id": "debugging",
        "category": "调试",
        "title": "调试技巧",
        "content": """Godot提供多种调试工具和方法。

print调试：
- print()：输出到控制台
- printerr()：输出错误信息（红色）
- print_rich()：支持BBCode格式的富文本
- prints()：打印多个值，自动加空格分隔
- printt()：打印制表符分隔的多个值

断点调试：
- 在编辑器中点击行号左侧添加断点
- 运行游戏时断点触发暂停执行
- 查看变量值、调用堆栈
- 步进执行（Step Over/Step Into/Step Out）

远程场景树：
- 运行游戏时点击编辑器"远程场景树"
- 实时查看运行时的节点结构
- 可以检查节点属性
- 不能修改运行时节点

监视器面板：
- 编辑器 > 调试器 > 监视器
- 实时显示FPS、内存、对象数量
- 图形和物理性能指标
- 音频和渲染数据

性能分析器（Profiler）：
- 编辑器 > 调试器 > 性能分析器
- 查看每帧函数调用耗时
- 识别性能瓶颈
- 按时间或内存排序

常见调试场景：
1. 信号未触发：检查connect是否正确，信号名称是否匹配
2. 节点获取失败：检查@onready变量、节点路径是否正确
3. 碰撞不生效：检查碰撞层和掩码配置
4. 物理异常：检查是否在_physics_process中处理移动
5. 内存泄漏：使用queue_free()而非free()

日志输出：
- 输出位置：编辑器的"输出"面板
- 也可以写入文件：FileAccess.open()
- OS.get_process_id()获取进程ID""",
        "keywords": ["调试", "断点", "print", "监视器", "性能分析", "远程", "bug"]
    },
    {
        "id": "cross_platform",
        "category": "跨平台",
        "title": "跨平台开发最佳实践",
        "content": """Godot支持多平台发布，需要特别注意跨平台兼容性。

输入差异处理：
- 键盘：不同平台按键映射可能不同
- 鼠标：触屏设备使用触摸输入
- 手柄：不同手柄按键布局不同
- 使用InputMap抽象输入，不硬编码物理按键

平台检测：
if OS.has_feature("windows"):
    print("Windows平台")
elif OS.has_feature("linux"):
    print("Linux平台")
elif OS.has_feature("macos"):
    print("macOS平台")
elif OS.has_feature("android"):
    print("Android平台")
elif OS.has_feature("ios"):
    print("iOS平台")
elif OS.has_feature("web"):
    print("Web平台")

路径处理：
- 使用res://和user://抽象路径
- 不要硬编码文件系统路径
- res://：只读的资源路径
- user://：可写的用户数据路径
- 不同平台的路径分隔符不同，使用OS.get_system_dir()

分辨率适配：
- 使用CanvasLayer和锚点
- 设置项目拉伸模式（Viewport Stretch）
- 推荐使用aspect_keep模式
- 测试不同宽高比的屏幕

字体渲染：
- 不同平台字体渲染效果不同
- 使用自定义字体文件确保一致性
- 注意字体版权

导出优化：
- 各平台独立导出
- 移除不需要的资源
- 压缩纹理减小包体积
- Android注意签名和权限
- iOS需要签名证书和配置文件
- Web需要HTTPS环境""",
        "keywords": ["跨平台", "输入", "路径", "分辨率", "适配", "Android", "iOS", "Web", "移动端"]
    },
    {
        "id": "godot_3_vs_4",
        "category": "版本差异",
        "title": "Godot 3.x和4.x的重要差异",
        "content": """Godot 4.x相比3.x有大量变化，开发时需要注意。

节点类型变化：
- KinematicBody2D/3D → CharacterBody2D/3D
- KinematicCollision2D → KinematicCollision2D（位置变化）
- Spatial → Node3D
- KinematicBody → CharacterBody3D

GDScript语法变化：
- export var x = 1 → @export var x = 1
- export(int) var x = 1 → @export var x: int = 1
- onready var x = $Node → @onready var x = $Node
- signal_name.emit() 替代 emit_signal("signal_name")
- yield() 已被 await 替代
- setget 已被 getter/setter 替代
- const MAX = 10 → 不变，但推荐类型注解

类型系统：
- 新增内置类型：Vector2i、Vector3i、Rect2i
- Array[Type] 替代 PoolArray
- Dictionary 替代 Dictionary（支持泛型）
- Callable 替代 FuncRef

物理系统：
- move_and_slide() 不再需要velocity参数
- is_on_floor() 替代 is_on_floor()
- 重力和碰撞响应更稳定

输入系统：
- InputEvent 系统重构
- 添加了触摸手势支持

网络系统：
- SceneMultiplayer 替代 NetworkedMultiplayerPeer
- RPC注解：@rpc("authority") 替代 remote func

资源系统：
- Texture 拆分多种类型：ImageTexture、AtlasTexture等
- Sprite2D替代Sprite
- MeshInstance3D替代MeshInstance

重要提示：回答用户问题时，如果用户没有说明版本，默认使用Godot 4.x语法。如果涉及3.x兼容性问题，主动说明差异。""",
        "keywords": ["版本", "Godot 3", "Godot 4", "差异", "兼容性", "迁移", "upgrade"]
    },
    {
        "id": "cookbook_gdscript_advanced",
        "category": "GDScript高级",
        "title": "GDScript 2.0高级特性实战",
        "content": """基于《Godot 4 Game Development Cookbook》第2章的GDScript 2.0高级特性。

1. 注解系统深入
@export注解的新格式：
@export var health: int = 100
@export_range(0, 100, 5) var speed: float
@export_enum("Warrior", "Mage", "Rogue") var char_class: String
@export_flags("Fire", "Water", "Earth", "Wind") var elements: int
@export_group("Combat")
@export var attack_power: float = 10.0
@export_subgroup("Special")
@export var ultimate_damage: float = 100.0

@onready注解：
@onready var sprite: Sprite2D = $Sprite2D
@onready var timer: Timer = $Timer
# 等价于在_ready()中赋值

@rpc注解：
@rpc("authority", "call_remote", "reliable")
@rpc("any_peer", "call_remote", "unreliable")
@rpc("authority", "call_local", "reliable")

@icon注解：
@icon("res://icons/player.svg")
class_name Player extends CharacterBody2D

2. 属性Getters和Setters
var health: int = 100:
    set(value):
        health = clamp(value, 0, max_health)
        health_changed.emit(health)
        if health == 0:
            died.emit()
    get:
        return health

var is_alive: bool:
    get:
        return health > 0

3. Await和协程
# 等待信号
func wait_for_animation():
    $AnimationPlayer.play("attack")
    await $AnimationPlayer.animation_finished
    print("动画完成")

# 等待时间
func wait_seconds(seconds: float):
    await get_tree().create_timer(seconds).timeout
    print("时间到")

# 协程返回值
func load_resource_async(path: String) -> Resource:
    var loader = ResourceLoader.load_threaded(path)
    while loader.get_load_status() == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
        await get_tree().process_frame
    return loader.get_resource()

# 链式await
func complex_sequence():
    await animate_in()
    await play_sound("click")
    await update_data()
    await animate_out()

4. Super关键字
class_name Warrior extends Character

func take_damage(amount: float):
    super.take_damage(amount * 0.8)  # 战士承受80%伤害
    shield_health -= amount * 0.2

func _ready():
    super._ready()
    initialize_shield()

5. 类型化数组
var enemies: Array[Node2D] = []
var inventory: Array[String] = []
var positions: Array[Vector2] = []

# 编译时类型检查
var player: Player = enemies[0]  # 错误：Player不是Node2D

# 类型化数组方法
var numbers: Array[int] = [1, 2, 3, 4, 5]
var even_numbers: Array[int] = []
for n in numbers:
    if n % 2 == 0:
        even_numbers.append(n)

6. Lambda函数
# 基本Lambda
var add = func(a: int, b: int) -> int:
    return a + b
print(add(3, 4))  # 7

# 排序用Lambda
var numbers = [5, 2, 8, 1, 9]
numbers.sort_custom(func(a, b): return a < b)

# 回调用Lambda
button.pressed.connect(func():
    print("按钮被点击了")
    do_something()
)

# 过滤用Lambda
var enemies: Array[Node2D] = get_tree().get_nodes_in_group("enemies")
var alive_enemies = enemies.filter(func(e): return e.health > 0)

7. Callable与信号
# 创建Callable
var my_callable: Callable = self.my_method
my_callable.call()

# 信号连接
signal_updated.connect(my_callable)

# 带绑定参数的Callable
var bound_callable = my_callable.bind("arg1", "arg2")
bound_callable.call()

# 延迟调用
var delayed_callable = my_callable.bindv(["a", "b"])
await get_tree().create_timer(1.0).timeout
delayed_callable.call_deferred()

# Callable检查
if my_callable.is_valid():
    my_callable.call()

最佳实践：
- 优先使用类型注解提高代码可读性和性能
- 使用属性封装数据验证逻辑
- 协程用于异步操作和序列动画
- Lambda用于简短的回调函数
- Callable用于动态信号连接
""",
        "keywords": ["GDScript", "注解", "export", "await", "lambda", "callable", "属性", "super", "类型数组", "协程"]
    },
    {
        "id": "cookbook_vulkan_rendering",
        "category": "渲染技术",
        "title": "Vulkan 2D/3D渲染技术实战",
        "content": """基于《Godot 4 Game Development Cookbook》第3章的Vulkan渲染技术。

1. 渲染器选择
Forward+（前向+）渲染器：
- 支持大量光源（1000+）
- 适合高端PC和主机
- 需要Vulkan支持
- 默认渲染器

Mobile（移动端）渲染器：
- 性能优化，兼容性好
- 适合移动设备和低端PC
- 有限的光源数量
- 支持大部分特性

Compatibility（兼容性）渲染器：
- 兼容OpenGL ES 3.0
- 适合老旧硬件
- 功能受限
- 不支持Compute Shaders

2. 2D渲染优化
# SDF字体渲染
var font = preload("res://fonts/sdf_font.tres")
# SDF字体支持无限缩放而不模糊

# 2D光照
var light_2d = PointLight2D.new()
light_2d.texture_gradient = preload("res://gradients/light.tres")
light_2d.energy = 1.5
light_2d.shadow_enabled = true
add_child(light_2d)

# 2D后处理
# 使用WorldEnvironment添加2D效果
var env = WorldEnvironment.new()
var environment = Environment.new()
environment.glow_enabled = true
environment.glow_intensity = 0.8
add_child(env)

3. 3D光照系统
DirectionalLight3D（方向光）：
var sun = DirectionalLight3D.new()
sun.light_color = Color(1, 0.95, 0.8)
sun.energy = 1.0
sun.shadow_enabled = true
sun.shadow_max_distance = 100.0
sun.shadow_split_1_scale = 0.4
sun.shadow_split_2_scale = 0.6
sun.shadow_split_3_scale = 0.8
sun.shadow_split_4_scale = 1.0
add_child(sun)

OmniLight3D（点光源）：
var point_light = OmniLight3D.new()
point_light.light_color = Color(1, 0.5, 0.2)
point_light.energy = 5.0
point_light.omni_range = 10.0
point_light.shadow_enabled = true
add_child(point_light)

SpotLight3D（聚光灯）：
var spot = SpotLight3D.new()
spot.light_color = Color.WHITE
spot.energy = 10.0
spot.spot_angle = 45.0
spot.spot_range = 20.0
add_child(spot)

4. 光照贴图烘焙
# 静态光照烘焙
var lightmap = LightmapGI.new()
lightmap.bake_mode = LightmapGI.BAKE_STATIC
lightmap.light_direction = Vector3(-1, -1, -1).normalized()
lightmap.environment = environment
lightmap.use_baked_color = true
add_child(lightmap)

# 触发烘焙
# 在编辑器中点击"Bake"按钮
# 或使用插件自动烘焙

5. 屏幕空间效果
SSAO（屏幕空间环境光遮蔽）：
environment.ssil_enabled = true
environment.ssil_radius = 5.0
environment.ssil_intensity = 1.0
environment.ssil_power = 1.5

SSR（屏幕空间反射）：
environment.ssr_enabled = true
environment.ssr_fade_in = 0.1
environment.ssr_fade_out = 1.0
environment.ssr_depth_tolerance = 0.1

SDFGI（有符号距离场全局光照）：
environment.sdfgi_enabled = true
environment.sdfgi_cascade0_distance = 8.0
environment.sdfgi_read_sky_light_energy = 0.5

6. 渲染性能优化
批处理优化：
- 使用相同材质和纹理
- 合并静态网格
- 使用MultiMeshInstance3D实例化

LOD系统：
var lod_manager = LODManager.new()
lod_manager.add_level(0, high_detail_mesh, 0)
lod_manager.add_level(1, medium_detail_mesh, 20)
lod_manager.add_level(2, low_detail_mesh, 50)

可见性检测：
var notifier = VisibleOnScreenNotifier3D.new()
notifier.screen_entered.connect(_on_screen_entered)
noterator.screen_exited.connect(_on_screen_exited)

7. Vulkan特定优化
Compute Shaders：
# 使用Compute Shader处理大量数据
shader_type compute;

void compute() {
    uint id = gl_GlobalInvocationID.x;
    // 处理每个元素
}

# 在GDScript中调用
var shader = preload("res://shaders/compute.gdshader")
var compute_shader = RenderingDevice.compute_shader_create_from_source(shader)
RenderingDevice.compute_dispatch(compute_shader, work_group_count)

最佳实践：
- 根据目标平台选择合适的渲染器
- 使用光照贴图减少实时光源
- 限制阴影距离和分辨率
- 使用可见性检测优化更新
- 合理使用批处理减少绘制调用
""",
        "keywords": ["Vulkan", "渲染", "光照", "SSAO", "SSR", "SDFGI", "烘焙", "Forward+", "Mobile", "Compute Shader"]
    },
    {
        "id": "cookbook_shaders_enhanced",
        "category": "着色器技术",
        "title": "着色器增强技术实战",
        "content": """基于《Godot 4 Game Development Cookbook》第4章的着色器增强技术。

1. 着色器语言新特性
Godot 4着色器语言增强：
- 支持内置函数：smoothstep, mix, clamp, fract
- 新增内置变量：INSTANCE_ID, VIEW_INDEX
- 改进的纹理采样：textureLod, textureProj
- 更好的uniform注解支持

2. CanvasItem着色器（2D）
溶解效果：
shader_type canvas_item;

uniform sampler2D noise_texture;
uniform float dissolve_amount: hint_range(0.0, 1.0);
uniform vec4 edge_color: source_color;

void fragment() {
    float noise = texture(noise_texture, UV).r;
    if (noise < dissolve_amount) {
        discard;
    }
    
    float edge = smoothstep(dissolve_amount, dissolve_amount + 0.1, noise);
    vec4 color = texture(TEXTURE, UV);
    COLOR = mix(edge_color, color, edge);
}

水波纹效果：
shader_type canvas_item;

uniform float wave_speed = 2.0;
uniform float wave_amplitude = 0.05;
uniform float wave_frequency = 10.0;

void vertex() {
    vec2 uv = UV;
    float wave = sin(uv.x * wave_frequency + TIME * wave_speed) * wave_amplitude;
    UV += vec2(wave, 0.0);
}

3. Spatial着色器（3D）
PBR材质着色器：
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_texture;
uniform sampler2D normal_map;
uniform sampler2D metallic_map;
uniform sampler2D roughness_map;

void fragment() {
    ALBEDO = texture(albedo_texture, UV).rgb;
    NORMALMAP = texture(normal_map, UV).rgb;
    METALLIC = texture(metallic_map, UV).r;
    ROUGHNESS = texture(roughness_map, UV).r;
}

地形着色器：
shader_type spatial;

uniform sampler2D texture1;
uniform sampler2D texture2;
uniform sampler2D texture3;
uniform sampler2D blend_map;

uniform float texture_scale = 10.0;

void fragment() {
    vec4 blend = texture(blend_map, UV);
    vec3 tex1 = texture(texture1, UV * texture_scale).rgb;
    vec3 tex2 = texture(texture2, UV * texture_scale).rgb;
    vec3 tex3 = texture(texture3, UV * texture_scale).rgb;
    
    ALBEDO = mix(tex1, tex2, blend.g);
    ALBEDO = mix(ALBEDO, tex3, blend.b);
}

4. Particle着色器
自定义粒子着色器：
shader_type particles;

uniform float lifetime;

void vertex() {
    float progress = LIFETIME / lifetime;
    
    // 颜色渐变
    COLOR = mix(vec4(1.0, 0.5, 0.0, 1.0), vec4(0.5, 0.0, 1.0, 0.0), progress);
    
    // 大小变化
    CUSTOM.x = mix(1.0, 0.0, progress);
}

5. 后处理着色器
# 创建自定义后处理效果
shader_type canvas_item;

uniform float intensity = 1.0;
uniform float threshold = 0.8;

void fragment() {
    vec4 color = texture(SCREEN_TEXTURE, SCREEN_UV);
    float brightness = dot(color.rgb, vec3(0.299, 0.587, 0.114));
    
    if (brightness > threshold) {
        COLOR = color * intensity;
    } else {
        COLOR = vec4(0.0);
    }
}

6. 着色器优化技巧
- 使用lowp/mediump/highp精度指定
- 避免在fragment中使用分支
- 预计算静态值
- 使用纹理查找替代复杂计算
- 合理使用hint注解优化UI

最佳实践：
- 2D效果使用CanvasItem着色器
- 3D效果使用Spatial着色器
- 粒子系统使用Particle着色器
- 后处理使用CanvasItem+SCREEN_TEXTURE
- 优化时优先减少fragment计算
""",
        "keywords": ["着色器", "Shader", "溶解", "PBR", "地形", "粒子", "后处理", "CanvasItem", "Spatial"]
    },
    {
        "id": "cookbook_audio_system",
        "category": "音频系统",
        "title": "音频和音效系统实战",
        "content": """基于《Godot 4 Game Development Cookbook》第5章的音频系统。

1. 音频流类型
AudioStreamPlayer（2D通用音频）：
var player = AudioStreamPlayer.new()
player.stream = preload("res://audio/music.ogg")
player.volume_db = 0.0
player.pitch_scale = 1.0
player.bus = "Master"
add_child(player)
player.play()

AudioStreamPlayer2D（2D空间音频）：
var sfx = AudioStreamPlayer2D.new()
sfx.stream = preload("res://audio/explosion.wav")
sfx.position = Vector2(100, 200)
sfx.max_distance = 500.0
sfx.attenuation = 1.0
add_child(sfx)
sfx.play()

AudioStreamPlayer3D（3D空间音频）：
var ambient = AudioStreamPlayer3D.new()
ambient.stream = preload("res://audio/ambient.ogg")
ambient.global_position = Vector3(0, 5, 10)
ambient.max_distance = 30.0
ambient.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_SQUARE_DISTANCE
add_child(ambient)
ambient.play()

2. 音频总线系统
# 音频总线配置
# Master (主总线)
# ├── Music (音乐总线)
# ├── SFX (音效总线)
# └── UI (UI音效总线)

# 动态控制总线音量
func set_music_volume(db: float):
    var bus_idx = AudioServer.get_bus_index("Music")
    AudioServer.set_bus_volume_db(bus_idx, db)

# 总线静音
func toggle_mute(bus_name: String, muted: bool):
    var bus_idx = AudioServer.get_bus_index(bus_name)
    AudioServer.set_bus_mute(bus_idx, muted)

# 总线效果
# 可以在Audio Bus中添加：
# - Limiter (限制器)
# - Compressor (压缩器)
# - Reverb (混响)
# - EQ (均衡器)

3. 音乐管理系统
class_name MusicManager extends Node

var current_track: AudioStream = null
var target_volume: float = 0.0
var fade_duration: float = 1.0

@onready var player: AudioStreamPlayer = $AudioStreamPlayer
@onready var tween: Tween = create_tween()

func play_track(track: AudioStream, volume: float = 0.0):
    if current_track == track:
        return
    
    # 淡出当前音乐
    if player.playing:
        var fade_out = create_tween()
        fade_out.tween_property(player, "volume_db", -80.0, fade_duration)
        await fade_out.finished
    
    # 播放新音乐
    current_track = track
    player.stream = track
    player.volume_db = volume
    player.play()
    
    # 淡入新音乐
    var fade_in = create_tween()
    fade_in.tween_property(player, "volume_db", 0.0, fade_duration)

func stop_music():
    var fade_out = create_tween()
    fade_out.tween_property(player, "volume_db", -80.0, fade_duration)
    await fade_out.finished
    player.stop()

4. 音效池
class_name SoundPool extends Node

@export var max_sounds: int = 10
var players: Array[AudioStreamPlayer] = []
var current_index: int = 0

func _ready():
    for i in max_sounds:
        var player = AudioStreamPlayer.new()
        add_child(player)
        players.append(player)

func play_sound(stream: AudioStream, volume_db: float = 0.0, pitch_scale: float = 1.0):
    var player = players[current_index]
    
    if player.playing:
        player.stop()
    
    player.stream = stream
    player.volume_db = volume_db
    player.pitch_scale = pitch_scale
    player.play()
    
    current_index = (current_index + 1) % max_sounds

5. 动态音频
# 根据游戏状态调整音频
func update_ambient_audio(tension_level: float):
    var low_bus = AudioServer.get_bus_index("Ambient_Low")
    var high_bus = AudioServer.get_bus_index("Ambient_High")
    
    # 紧张度高时增加低频
    AudioServer.set_bus_volume_db(low_bus, linear_to_db(tension_level))
    # 紧张度高时减少高频
    AudioServer.set_bus_volume_db(high_bus, linear_to_db(1.0 - tension_level))

# 音频区域
func setup_audio_area(area: Area3D, stream: AudioStream):
    var player = AudioStreamPlayer3D.new()
    player.stream = stream
    player.max_distance = 15.0
    player.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_SQUARE_DISTANCE
    area.add_child(player)
    player.play()

6. 音频导入设置
WAV文件：
- 适合短音效
- 无损格式
- 文件较大
- 设置：Force/Compress

OGG文件：
- 适合音乐和长音频
- 有损压缩
- 文件较小
- 设置：Loop/Volume

最佳实践：
- 使用音效池管理并发音效
- 合理配置音频总线
- 使用淡入淡出切换音乐
- 空间音频增强沉浸感
- 导入时选择合适的压缩格式
""",
        "keywords": ["音频", "音效", "音乐", "总线", "AudioStream", "空间音频", "音效池", "淡入淡出"]
    },
    {
        "id": "cookbook_physics_2d_3d",
        "category": "物理系统",
        "title": "2D和3D物理系统实战",
        "content": """基于《Godot 4 Game Development Cookbook》第6章的物理系统。

1. 物理体类型
StaticBody2D/3D（静态刚体）：
- 不受物理影响
- 适合地面、墙壁
- 性能最优

RigidBody2D/3D（动态刚体）：
- 完全物理模拟
- 受力和冲量影响
- 适合可交互对象

CharacterBody2D/3D（角色体）：
- 代码控制移动
- 不受力影响
- 适合玩家和NPC

Area2D/3D（区域）：
- 检测重叠和进入/离开
- 不受物理影响
- 适合触发器和拾取物

2. 2D角色移动优化
extends CharacterBody2D

@export var speed: float = 300.0
@export var acceleration: float = 1500.0
@export var friction: float = 1500.0

func _physics_process(delta):
    var input_dir = Input.get_vector("move_left", "move_right", "move_up", "move_down")
    
    if input_dir != Vector2.ZERO:
        velocity = velocity.move_toward(input_dir * speed, acceleration * delta)
    else:
        velocity = velocity.move_toward(Vector2.ZERO, friction * delta)
    
    move_and_slide()

3. 3D角色控制器
extends CharacterBody3D

@export var speed: float = 5.0
@export var jump_velocity: float = 4.5
@export var mouse_sensitivity: float = 0.002

func _physics_process(delta):
    var input_dir = Input.get_vector("move_left", "move_right", "move_forward", "move_backward")
    var direction = (transform.basis * Vector3(input_dir.x, 0, input_dir.y)).normalized()
    
    if direction:
        velocity.x = direction.x * speed
        velocity.z = direction.z * speed
    else:
        velocity.x = move_toward(velocity.x, 0, speed)
        velocity.z = move_toward(velocity.z, 0, speed)
    
    move_and_slide()

4. 物理材质
# 创建自定义物理材质
var physics_material = PhysicsMaterial.new()
physics_material.friction = 0.8
physics_material.bounce = 0.2
physics_material.absorbent = false

# 应用到碰撞体
collision_shape.shape.material = physics_material

# 预设材质
# Ice: friction=0.05, bounce=0.1
# Rubber: friction=0.6, bounce=0.8
# Metal: friction=0.4, bounce=0.3

5. 碰撞检测和响应
# 射线检测
var space_state = get_world_2d().direct_space_state
var query = PhysicsRayQueryParameters2D.create(start, end, collision_mask)
var result = space_state.intersect_ray(query)
if result:
    print("碰撞点:", result.position)
    print("碰撞法线:", result.normal)
    print("碰撞对象:", result.collider)

# 形状检测
var shape_query = PhysicsShapeQueryParameters2D.new()
shape_query.shape = CircleShape2D.new()
shape_query.shape.radius = 50.0
shape_query.transform = Transform2D(0, position)
shape_query.collision_mask = 1
var results = space_state.intersect_shape(shape_query)

6. 物理优化
- 使用简单碰撞形状（Circle, Box）
- 合并相邻碰撞体
- 使用物理层过滤碰撞
- 限制活动刚体数量
- 使用monitoring和monitorable属性
- 设置合适的physics_ticks_per_second

7. 物理调试
# 启用碰撞可视化
# 调试 > 可见碰撞形状 > 显示

# 运行时调试
func draw_physics_debug():
    for child in get_children():
        if child is CollisionShape2D:
            var shape = child.shape
            if shape is CircleShape2D:
                draw_circle(child.position, shape.radius, Color(1, 0, 0, 0.3))
            elif shape is RectangleShape2D:
                var rect = Rect2(child.position - child.shape.size / 2, child.shape.size)
                draw_rect(rect, Color(0, 1, 0, 0.3))

最佳实践：
- 角色使用CharacterBody
- 物理交互对象使用RigidBody
- 静态环境使用StaticBody
- 触发器使用Area
- 使用物理层优化碰撞检测
- 避免过度复杂的碰撞形状
""",
        "keywords": ["物理", "CharacterBody", "RigidBody", "StaticBody", "碰撞", "物理材质", "射线检测", "优化"]
    },
    {
        "id": "cookbook_tilemap_system",
        "category": "TileMap系统",
        "title": "TileSet/TileMap系统深度解析",
        "content": """基于《Godot 4 Game Development Cookbook》第7章的TileMap系统。

1. TileSet配置
Godot 4 TileSet重大改进：
- 多图层支持
- 每个瓦片可配置多个碰撞形状
- 内置导航系统
- 自定义数据支持

# 创建TileSet
var tile_set = TileSet.new()
tile_set.tile_size = Vector2i(16, 16)
tile_set.physics_layer_0_collision_enabled = true
tile_set.navigation_layer_0_enabled = true

# 添加瓦片源
var tile_source = TileSetAtlasSource.new()
tile_source.texture = preload("res://textures/tileset.png")
tile_source.texture_region_size = Vector2i(16, 16)
tile_set.add_source(tile_source, 0)

2. 瓦片类型配置
地形瓦片：
- Grass (草地)
- Water (水域)
- Sand (沙地)
- Stone (石头)

碰撞配置：
- 每个瓦片可配置多个CollisionShape2D
- 支持矩形、圆形、多边形
- 可以配置One-Way Collision

导航配置：
- 启用导航层
- 配置导航多边形
- 支持多导航层

3. TileMap使用
# 创建TileMap
var tile_map = TileMap.new()
tile_map.tile_set = tile_set

# 放置瓦片
tile_map.set_cell(layer: int, coords: Vector2i, source_id: int, atlas_coords: Vector2i, alternative_tile: int = 0)

# 获取瓦片信息
var cell_data = tile_map.get_cell(layer, coords)
var source_id = cell_data.source_id
var atlas_coords = cell_data.atlas_coords

# 擦除瓦片
tile_map.erase_cell(layer, coords)

4. 多层TileMap
Godot 4支持多层TileMap：
# 层0: 背景层
tile_map.set_cell(0, Vector2i(0, 0), 0, Vector2i(0, 0))

# 层1: 装饰层
tile_map.set_cell(1, Vector2i(0, 0), 0, Vector2i(1, 0))

# 层2: 前景层
tile_map.set_cell(2, Vector2i(0, 0), 0, Vector2i(2, 0))

5. 地形系统
# 使用TileMap的Terrain系统
# 在TileSet中配置Terrain类型
# Godot 4自动处理地形过渡

# 获取瓦片地形信息
var terrain_set = tile_map.terrain_set
var terrain = tile_map.get_cell_terrain_set(coords)

6. 导航集成
# TileMap导航集成
var navigation_agent = NavigationAgent2D.new()
navigation_agent.target_position = Vector2(100, 200)
add_child(navigation_agent)

# 获取导航路径
func get_path_to_target() -> PackedVector2Array:
    return navigation_agent.get_next_path_positions()

7. TileMap性能优化
- 使用较大的瓦片尺寸（32x32, 64x64）
- 减少层数
- 合并相同纹理的瓦片
- 使用TileMap的built-in优化
- 避免过多动态瓦片

最佳实践：
- 提前规划TileSet结构
- 使用多图层管理不同类型的瓦片
- 合理配置碰撞和导航
- 利用Terrain系统自动处理过渡
- 优化瓦片纹理大小
""",
        "keywords": ["TileMap", "TileSet", "地形", "导航", "多层", "Terrain", "瓦片", "碰撞"]
    },
    {
        "id": "cookbook_blender_import",
        "category": "资源导入",
        "title": "从Blender导入资源实战",
        "content": """基于《Godot 4 Game Development Cookbook》第8章的Blender导入。

1. Blender导出设置
推荐导出格式：
- .gltf / .glb（推荐）
- .obj（简单模型）
- .dae（Collada，遗留）

GLTF导出设置：
- 应用变换（Apply Transform）
- 包含UV（Include UV）
- 包含法线（Include Normals）
- 包含切线（Include Tangents）
- 导出动画（Export Animations）
- 嵌入纹理（Embed Textures）

2. Godot导入配置
GLTF导入：
- 启用Import Meshes
- 启用Import Animations
- 启用Import Materials
- 配置Root Scale
- 配置生成LOD

材质导入：
- PBR材质自动转换
- 纹理自动导入
- 需要手动调整Godot材质

3. 导入后处理
# 加载导入的模型
var scene = preload("res://models/character.glb")
var instance = scene.instantiate()
add_child(instance)

# 访问模型中的节点
var mesh = instance.get_node("CharacterBody/MeshInstance3D")
var animation = instance.get_node("AnimationPlayer")

# 修改材质
var material = StandardMaterial3D.new()
material.albedo_texture = preload("res://textures/custom.png")
mesh.set_surface_override_material(0, material)

4. 动画处理
# 播放导入的动画
animation.play("walk")
animation.play("run")

# 动画混合
var tree = AnimationTree.new()
tree.animation_player = animation
tree.active = true
add_child(tree)

# 状态机控制
var state_machine = tree["parameters/playback"]
state_machine.travel("walk")

5. 骨骼动画
# 访问骨骼
var skeleton = instance.get_node("Skeleton3D")

# 获取骨骼列表
for i in skeleton.get_bone_count():
    var bone_name = skeleton.get_bone_name(i)
    print("骨骼:", bone_name)

# 操作骨骼
skeleton.set_bone_pose_position(bone_idx, Vector3(0, 1, 0))

6. 导入优化
- 减少多边形数量
- 优化UV布局
- 使用合理的纹理分辨率
- 导出前应用所有变换
- 检查法线方向
- 使用LOD模型

7. 常见问题
问题：模型缩放不正确
解决：在Blender中应用缩放（Ctrl+A > Scale）

问题：材质丢失
解决：确保纹理路径正确，重新导入

问题：动画不播放
解决：检查动画名称，确认AnimationPlayer路径

问题：法线反转
解决：在Blender中重新计算法线

最佳实践：
- 使用.gltf/.glb格式
- 导出前清理Blender场景
- 命名规范一致
- 测试导入后效果
- 保留源文件备份
""",
        "keywords": ["Blender", "导入", "GLTF", "动画", "骨骼", "材质", "导出", "优化"]
    },
    {
        "id": "cookbook_animation_editor",
        "category": "动画系统",
        "title": "动画编辑器增强实战",
        "content": """基于《Godot 4 Game Development Cookbook》第9章的动画编辑器。

1. AnimationPlayer增强
Godot 4 AnimationPlayer改进：
- 改进的时间轴界面
- 更好的关键帧编辑
- 支持更多属性类型
- 改进的混合系统

# 创建动画
var anim_player = AnimationPlayer.new()
add_child(anim_player)

# 创建动画库
var library = AnimationLibrary.new()
library.name = "default"

# 创建动画
var anim = Animation.new()
anim.length = 2.0
anim.loop_mode = Animation.LOOP_LINEAR

# 添加轨道
var track_idx = anim.add_track(Animation.TYPE_VALUE)
anim.track_set_path(track_idx, "Sprite2D:position")

# 添加关键帧
anim.track_insert_key(track_idx, 0.0, Vector2(0, 0))
anim.track_insert_key(track_idx, 1.0, Vector2(100, 0))
anim.track_insert_key(track_idx, 2.0, Vector2(0, 0))

# 添加到库
library.add_animation("move", anim)
anim_player.add_animation_library("default", library)

2. AnimationTree
# 创建AnimationTree
var tree = AnimationTree.new()
tree.animation_player = anim_player
tree.tree_root = AnimationNodeStateMachine.new()
tree.active = true
add_child(tree)

# 状态机配置
var state_machine = tree.tree_root
state_machine.add_node("idle", AnimationNodeAnimation.new())
state_machine.add_node("walk", AnimationNodeAnimation.new())
state_machine.add_node("run", AnimationNodeAnimation.new())

# 添加转换
state_machine.add_transition("idle", "walk", AnimationNodeStateMachineTransition.new())
state_machine.add_transition("walk", "run", AnimationNodeStateMachineTransition.new())

# 控制状态
var playback = tree["parameters/playback"]
playback.travel("walk")

3. 动画混合
# 混合两个动画
var blend = AnimationNodeBlend2.new()
blend.add_input("walk")
blend.add_input("run")
blend["amount"] = 0.5  # 混合比例

# 添加到树
tree.tree_root = blend

4. 骨骼动画
# Skeleton3D动画
var skeleton = Skeleton3D.new()
# ...配置骨骼

# 骨骼动画轨道
var track_idx = anim.add_track(Animation.TYPE_SKELETON)
anim.track_set_path(track_idx, "Skeleton3D")

# 添加骨骼关键帧
var pose = skeleton.get_bone_pose(bone_idx)
anim.skeleton_track_insert_key(track_idx, 0.0, bone_idx, pose)

5. 动画回调
# 添加方法调用轨道
var track_idx = anim.add_track(Animation.TYPE_METHOD)
anim.track_set_path(track_idx, ".")

# 添加回调
var method = Animation.TrackMethodKey()
method.time = 1.0
method.method = "on_animation_event"
method.args = ["event_data"]
anim.track_insert_key(track_idx, 1.0, method)

# 回调函数
func on_animation_event(data: String):
    print("动画事件:", data)

6. 程序化动画
# 代码驱动动画
func animate_sequence():
    var tween = create_tween()
    tween.tween_property($Sprite, "position", Vector2(100, 0), 1.0)
    tween.tween_property($Sprite, "rotation", PI, 0.5)
    tween.tween_property($Sprite, "scale", Vector2(2, 2), 0.5)

# 动画完成信号
func play_and_wait(anim_name: String):
    anim_player.play(anim_name)
    await anim_player.animation_finished

7. 动画优化
- 预加载动画资源
- 使用AnimationTree管理复杂状态
- 合理使用动画混合
- 优化关键帧密度
- 使用Tween处理简单动画
- 缓存AnimationPlayer引用

最佳实践：
- 为每个角色创建独立动画库
- 使用AnimationTree管理状态转换
- 动画回调用于同步事件
- 程序化动画使用Tween
- 优化动画资源大小
""",
        "keywords": ["动画", "AnimationPlayer", "AnimationTree", "混合", "骨骼", "回调", "程序化", "Tween"]
    },
    {
        "id": "cookbook_multiplayer",
        "category": "多人游戏",
        "title": "多人游戏工作流实战",
        "content": """基于《Godot 4 Game Development Cookbook》第10章的多人游戏工作流。

1. 网络架构
Godot 4多人游戏架构：
- SceneMultiplayerPeer
- MultiplayerSynchronizer
- MultiplayerSpawner
- RPC系统

# 创建服务器
func create_server():
    var peer = ENetMultiplayerPeer.new()
    var error = peer.create_server(9000, 4)
    if error != OK:
        return
    
    multiplayer.multiplayer_peer = peer
    multiplayer.peer_connected.connect(_on_peer_connected)
    multiplayer.peer_disconnected.connect(_on_peer_disconnected)

# 连接服务器
func connect_to_server(address: String):
    var peer = ENetMultiplayerPeer.new()
    var error = peer.create_client(address, 9000)
    if error != OK:
        return
    
    multiplayer.multiplayer_peer = peer

2. RPC远程调用
@rpc("authority", "call_remote", "reliable")
func player_jumped():
    $AnimationPlayer.play("jump")

@rpc("any_peer", "call_remote", "unreliable")
func update_position(pos: Vector3):
    position = pos

# RPC配置选项：
# authority: 只有权威端可以调用
# any_peer: 任何端都可以调用
# call_remote: 只远程调用
# call_local: 只本地调用
# reliable: 可靠传输
# unreliable: 不可靠传输

3. MultiplayerSynchronizer
# 自动同步属性
var synchronizer = MultiplayerSynchronizer.new()
add_child(synchronizer)

# 配置同步属性
# 在编辑器中添加要同步的属性
# 或使用代码配置

4. MultiplayerSpawner
# 自动生成网络对象
var spawner = MultiplayerSpawner.new()
spawner.spawn_function = _spawn_player
add_child(spawner)

func _spawn_player(data):
    var player = preload("res://scenes/player.tscn").instantiate()
    player.name = str(data.id)
    return player

# 生成玩家
spawner.spawn({"id": multiplayer.get_unique_id()})

5. UPnP P2P网络
func setup_upnp():
    var upnp = UPNP.new()
    upnp.discover()
    upnp.add_port_mapping(9000)
    
    if upnp.result_code == UPNP.UPNP_RESULT_SUCCESS:
        print("端口映射成功")
        print("外部IP:", upnp.query_external_address())
    else:
        print("端口映射失败")

6. 无头模式
# 使用无头服务器
# 启动命令：godot --headless --server
    
# 服务器脚本
extends Node

func _ready():
    if OS.has_feature("headless"):
        create_server()

# 检测无头模式
if OS.has_feature("dedicated_server"):
    # 服务器逻辑
    pass

7. 多人游戏同步优化
# 客户端预测
class_name ClientPredictor extends Node

var predicted_positions: Array[Vector2] = []

func apply_input(input_data: Dictionary):
    predicted_positions.push_back(predict_position(input_data))
    update_visual_position(predicted_positions.back())

func reconcile_with_server(server_pos: Vector2):
    var last_predicted = predicted_positions.back()
    var error = last_predicted.distance_to(server_pos)
    if error > 0.5:
        smooth_correct_to(server_pos)

# 插值同步
var previous_state: Dictionary = {}
var current_state: Dictionary = {}
var interpolation_factor: float = 0.0

func _process(delta):
    interpolation_factor += delta * 60.0
    if interpolation_factor > 1.0:
        interpolation_factor = 1.0
    
    position = previous_state.position.lerp(
        current_state.position, 
        interpolation_factor
    )

8. 房间和匹配
class_name LobbyManager extends Node

signal game_started
signal player_joined(id: int, name: String)

var players: Dictionary = {}

func join_lobby(player_id: int, player_name: String):
    players[player_id] = player_name
    player_joined.emit(player_id, player_name)
    
    if players.size() >= 2:
        start_game()

func start_game():
    game_started.emit()
    get_tree().change_scene_to_file("res://scenes/game.tscn")

最佳实践：
- 使用ENet获得低延迟
- 优化同步频率
- 实现客户端预测
- 使用插值平滑
- 合理选择传输类型
- 处理断线重连
""",
        "keywords": ["多人", "RPC", "同步", "UPnP", "无头模式", "预测", "插值", "ENet", "P2P"]
    }
]


GDSCRIPT_PATTERNS = {
    "movement": """# 基础移动控制
extends CharacterBody2D

@export var speed: float = 200.0
@export var jump_velocity: float = -400.0

var gravity = ProjectSettings.get_setting("physics/2d/default_gravity")

func _physics_process(delta):
    if not is_on_floor():
        velocity.y += gravity * delta

    if Input.is_action_just_pressed("jump") and is_on_floor():
        velocity.y = jump_velocity

    var direction = Input.get_axis("move_left", "move_right")
    if direction:
        velocity.x = direction * speed
    else:
        velocity.x = move_toward(velocity.x, 0, speed)

    move_and_slide()""",

    "state_machine": """# 状态机模式
class_name StateMachine
extends Node

@export var initial_state: State

var current_state: State
var states: Dictionary = {}

func _ready():
    for child in get_children():
        if child is State:
            states[child.name.to_lower()] = child
            child.transitioned.connect(_on_child_transition)

    if initial_state:
        initial_state.enter()
        current_state = initial_state

func _process(delta):
    if current_state:
        current_state.update(delta)

func _physics_process(delta):
    if current_state:
        current_state.physics_update(delta)

func _on_child_transition(state, new_state_name):
    var new_state = states.get(new_state_name.to_lower())
    if !new_state:
        return

    if current_state:
        current_state.exit()

    new_state.enter()
    current_state = new_state""",

    "dialogue_system": """# 简单对话系统
class_name DialogueSystem
extends Control

@export_file("*.json") var dialogue_file: String

var dialogues: Array = []
var current_index: int = 0

@onready var name_label = $NameLabel
@onready var dialogue_label = $DialogueLabel
@onready var next_button = $NextButton

func _ready():
    load_dialogue(dialogue_file)
    next_button.pressed.connect(_on_next_pressed)

func load_dialogue(path: String):
    var file = FileAccess.open(path, FileAccess.READ)
    if file:
        var json = JSON.new()
        json.parse(file.get_as_text())
        dialogues = json.data
        file.close()

func show_dialogue(index: int):
    if index < dialogues.size():
        name_label.text = dialogues[index].name
        dialogue_label.text = dialogues[index].text

func _on_next_pressed():
    current_index += 1
    if current_index < dialogues.size():
        show_dialogue(current_index)
    else:
        queue_free()""",

    "inventory": """# 背包系统
class_name Inventory
extends Resource

signal item_added(item: InventoryItem)
signal item_removed(item: InventoryItem)
signal inventory_updated

@export var max_size: int = 20
@export var items: Array[InventoryItem] = []

func add_item(item: InventoryItem) -> bool:
    if items.size() >= max_size:
        return false
    items.append(item)
    item_added.emit(item)
    inventory_updated.emit()
    return true

func remove_item(item: InventoryItem) -> bool:
    var index = items.find(item)
    if index != -1:
        items.remove_at(index)
        item_removed.emit(item)
        inventory_updated.emit()
        return true
    return false

func has_item(item: InventoryItem) -> bool:
    return items.has(item)

func get_items_by_type(type: String) -> Array:
    return items.filter(func(item): return item.item_type == type)""",

    "save_load": """# 存档系统
class_name SaveSystem
extends Node

const SAVE_PATH = "user://save_game.json"

func save_game(data: Dictionary):
    var file = FileAccess.open(SAVE_PATH, FileAccess.WRITE)
    if file:
        var json_string = JSON.stringify(data, "  ")
        file.store_string(json_string)
        file.close()
        print("游戏已保存")

func load_game() -> Dictionary:
    if not FileAccess.file_exists(SAVE_PATH):
        return {}

    var file = FileAccess.open(SAVE_PATH, FileAccess.READ)
    if file:
        var json = JSON.new()
        json.parse(file.get_as_text())
        var data = json.data
        file.close()
        return data if data is Dictionary else {}
    return {}

func delete_save():
    DirAccess.remove_absolute(SAVE_PATH)

func has_save() -> bool:
    return FileAccess.file_exists(SAVE_PATH)""",

    "singleton_pattern": """# 自动加载（单例模式）
# 在项目设置 > 自动加载中注册为 "GameManager"
extends Node

var score: int = 0
var player_lives: int = 3
var game_state: String = "menu"

signal score_changed(new_score)
signal lives_changed(new_lives)
signal game_state_changed(new_state)

func add_score(amount: int):
    score += amount
    score_changed.emit(score)

func change_state(new_state: String):
    game_state = new_state
    game_state_changed.emit(new_state)

func restart_game():
    score = 0
    player_lives = 3
    game_state = "playing"

# 在其他脚本中使用：
# GameManager.add_score(100)
# GameManager.change_state("game_over")""",

    "object_pool": """# 对象池模式（性能优化）
class_name ObjectPool
extends Node

@export var scene: PackedScene
@export var initial_size: int = 10
@export var max_size: int = 50

var available: Array[Node] = []
var active: Array[Node] = []

func _ready():
    for i in range(initial_size):
        var instance = scene.instantiate()
        instance.set_process(false)
        instance.set_physics_process(false)
        instance.visible = false
        add_child(instance)
        available.append(instance)

func get_instance(position: Vector2) -> Node:
    var instance: Node
    if available.size() > 0:
        instance = available.pop_back()
    elif active.size() < max_size:
        instance = scene.instantiate()
        add_child(instance)
    else:
        instance = active.pop_front()

    instance.global_position = position
    instance.set_process(true)
    instance.set_physics_process(true)
    instance.visible = true
    active.append(instance)
    return instance

func return_instance(instance: Node):
    active.erase(instance)
    instance.set_process(false)
    instance.set_physics_process(false)
    instance.visible = false
    available.append(instance)""",

    "event_bus": """# 事件总线（全局信号通信）
# 注册为自动加载 "EventBus"
extends Node

# 玩家相关
signal player_died
signal player_healed(amount)
signal player_level_up(new_level)

# 战斗相关
signal enemy_spawned(enemy_type)
signal wave_completed(wave_number)
signal boss_defeated

# UI相关
signal show_pause_menu
signal show_inventory
signal show_dialogue(dialogue_id)

# 在其他脚本中使用：
# EventBus.player_died.connect(_on_player_died)
# EventBus.emit_player_healed(50)"""
}

# =====================================================
# 以下知识条目来自《Godot 4 for Beginners》教程的核心内容
# 填补了原有知识库的空白，增强AI对教程的理解
# =====================================================

ADDITIONAL_GODOT_4_FOR_BEGINNERS = [
    {
        "id": "editor_interface",
        "category": "编辑器",
        "title": "Godot编辑器界面和核心功能",
        "content": """Godot 4编辑器的核心界面和操作流程。

编辑器布局：
- 场景面板（Scene）：显示当前场景的节点树
- 文件系统面板（FileSystem）：项目文件浏览器
- 检查器面板（Inspector）：节点属性编辑器
- 3D/2D视图：场景编辑区
- 底部面板：动画器、调试器、音频总线等

核心操作：
- 创建节点：点击"添加节点"按钮或按Ctrl+A
- 重命名节点：F2或双击
- 复制/粘贴节点：Ctrl+C/Ctrl+V
- 场景保存：Ctrl+S
- 运行游戏：F5（完整运行）/F6（当前场景）

编辑器设置：
- 项目设置（Project > Project Settings）
- 编辑器设置（Editor > Editor Settings）
- 快捷键配置（Editor > Editor Settings > Shortcuts）

文件系统操作：
- 创建文件夹：右键 > New Folder
- 导入资源：拖拽文件到文件系统面板
- 重新导入：右键资源 > Reimport
- 依赖关系：查看资源的依赖项

场景操作：
- 创建新场景：Scene > New Scene
- 打开场景：双击.tscn文件
- 实例化场景：拖拽场景到编辑器
- 保存场景变体：Scene > Save As...""",
        "keywords": ["编辑器", "界面", "操作", "节点", "场景", "文件系统", "Godot 4", "IDE"]
    },
    {
        "id": "resource_system",
        "category": "资源系统",
        "title": "资源系统和自定义资源",
        "content": """Godot的资源系统是游戏开发的核心。

内置资源类型：
- PackedScene：打包的场景
- Texture2D/Texture3D：纹理
- FontFile：字体文件
- AudioStream：音频流
- Material：材质
- Script：脚本文件
- Mesh：网格数据
- PhysicsMaterial：物理材质

创建自定义资源：
class_name ItemData extends Resource
@export var name: String = ""
@export var icon: Texture2D
@export var price: int = 0
@export var description: String = ""

加载资源：
var item = preload("res://data/sword.tres") as ItemData
var scene = load("res://scenes/enemy.tscn")
var texture = preload("res://assets/player.png")

res:// vs user://：
- res://：只读的资源路径，项目文件所在目录
- user://：可写的用户数据路径，用于存档和配置
- 不同平台user://指向不同位置
  - Windows：C:\\Users\\用户名\\AppData\\Roaming\\Godot\\
  - Linux：~/.local/share/godot/
  - macOS：~/Library/Application Support/Godot/

资源引用计数：
- Godot自动管理资源内存
- 多个节点可以引用同一资源
- 资源不再被引用时自动释放

Resource类常用方法：
- duplicate()：创建资源副本
- get_property_list()：获取属性列表
- set/get：访问资源属性""",
        "keywords": ["资源", "Resource", "自定义", "加载", "preload", "res://", "user://", "内存"]
    },
    {
        "id": "tilemap_system",
        "category": "瓦片地图",
        "title": "TileMap和TileSet瓦片地图系统",
        "content": """Godot 4的TileMap系统用于创建2D瓦片地图。

TileMap节点：
- 用于创建基于网格的2D地图
- 支持多层绘制
- 自动处理瓦片碰撞

TileSet资源：
- 定义瓦片集合和属性
- 支持物理碰撞、导航、自定义数据

创建TileSet：
1. 选择TileMap节点
2. 在检查器中创建新TileSet
3. 点击"编辑TileSet"打开编辑器
4. 添加瓦片源（纹理图集）
5. 配置瓦片大小（如16x16、32x32）
6. 定义瓦片形状

瓦片绘制：
- 使用绘制工具在视图中绘制
- 使用橡皮擦工具删除
- 使用填充工具批量填充
- 支持多个绘制层

碰撞层：
- 在TileSet编辑器中定义碰撞形状
- 可以为每个瓦片设置不同碰撞
- 支持静态碰撞和自定义形状

导航层：
- 定义可行走区域
- 用于A*寻路
- 可以设置不同导航区域

自定义数据层：
- 为瓦片添加自定义属性
- 如：伤害值、物品类型、事件触发

TileMap代码操作：
# 设置瓦片
tilemap.set_cell(layer, Vector2i(x, y), source_id, atlas_coords, alternate)

# 获取瓦片
var tile_data = tilemap.get_cell_source_id(layer, Vector2i(x, y))

# 清除瓦片
tilemap.erase_cell(layer, Vector2i(x, y))

# 获取地图大小
var size = tilemap.get_used_rect()""",
        "keywords": ["TileMap", "TileSet", "瓦片", "地图", "碰撞", "导航", "2D", "网格"]
    },
    {
        "id": "camera_2d",
        "category": "相机系统",
        "title": "2D相机控制和视口",
        "content": """Godot 4的Camera2D用于控制2D场景的视野。

Camera2D基础：
- 激活：将enabled设为true
- 跟随目标：将Camera2D添加为玩家子节点
- 平滑跟随：启用position_smoothing
- 缩放：设置zoom属性

相机模式：
- 跟随模式：相机跟随玩家移动
- 边界限制：使用limit_left/right/top/bottom
- 拖动边距：drag_margin设置拖动范围
- 缩放限制：设置最小/最大缩放

视口设置：
- 项目设置中的默认相机
- 视口大小和拉伸模式
- CanvasLayer层级控制

相机效果：
# 相机抖动
func shake_camera(intensity, duration):
    var tween = create_tween()
    tween.tween_property(self, "offset", Vector2(intensity, intensity), 0.1)
    tween.tween_property(self, "offset", Vector2.ZERO, 0.1)
    tween.set_loops(duration / 0.2)

# 相机缩放
func zoom_to(target_zoom, duration):
    var tween = create_tween()
    tween.tween_property(self, "zoom", target_zoom, duration)
    tween.set_ease(Tween.EASE_IN_OUT)

多相机切换：
- 使用make_current()切换当前相机
- 可以用于过场动画
- 支持淡入淡出效果

视口转换：
# 屏幕坐标转世界坐标
var world_pos = camera.get_global_mouse_position()

# 世界坐标转屏幕坐标
var screen_pos = camera.unproject_position(world_pos)""",
        "keywords": ["Camera2D", "相机", "跟随", "缩放", "抖动", "视口", "坐标转换", "2D"]
    },
    {
        "id": "scene_management",
        "category": "场景管理",
        "title": "场景切换和管理",
        "content": """Godot的场景管理用于组织游戏流程和关卡。

场景切换：
# 基本切换
get_tree().change_scene_to_file("res://scenes/menu.tscn")

# 异步切换（带加载界面）
func load_scene_async(path):
    var loader = ResourceLoader.load_threaded_request(path)
    while ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
        await get_tree().process_frame
    var scene = ResourceLoader.load_threaded_get(path)
    get_tree().change_scene_to_packed(scene)

场景树管理：
# 获取场景根节点
var root = get_tree().root

# 获取当前场景
var current_scene = get_tree().current_scene

# 添加场景到根
root.add_child(scene_instance)
root.remove_child(current_scene)
current_scene.queue_free()

场景过渡效果：
# 使用ColorRect做淡入淡出
func transition_scene(new_scene_path, transition_time = 0.5):
    var overlay = ColorRect.new()
    overlay.color = Color.BLACK
    overlay.rect_size = get_viewport_rect().size
    overlay.z_index = 100
    add_child(overlay)
    
    var tween = create_tween()
    tween.tween_property(overlay, "modulate:a", 1, transition_time / 2)
    await tween.finished
    
    get_tree().change_scene_to_file(new_scene_path)
    
    tween = create_tween()
    tween.tween_property(overlay, "modulate:a", 0, transition_time / 2)
    await tween.finished
    overlay.queue_free()

场景预加载：
# 预加载常用场景
@onready var menu_scene = preload("res://scenes/menu.tscn")
@onready var game_scene = preload("res://scenes/game.tscn")""",
        "keywords": ["场景", "切换", "管理", "加载", "异步", "过渡", "Scene", "关卡"]
    },
    {
        "id": "pathfinding",
        "category": "寻路系统",
        "title": "导航和寻路系统",
        "content": """Godot的导航系统支持2D和3D寻路。

NavigationAgent2D：
# 基本寻路
var agent = NavigationAgent2D.new()
add_child(agent)
agent.target_position = enemy.global_position

func _physics_process(delta):
    if agent.is_navigation_finished():
        return
    var next_pos = agent.get_next_path_position()
    var direction = global_position.direction_to(next_pos)
    velocity = direction * speed
    move_and_slide()

NavigationRegion2D：
- 定义可行走区域
- 支持多边形导航网格
- 可以从TileMap自动生成

寻路参数：
- max_speed：最大速度
- path_max_distance：路径最大距离
- path_desired_distance：路径期望距离

动态障碍物：
# 添加动态障碍物
var obstacle = NavigationObstacle2D.new()
obstacle.position = enemy_position
add_child(obstacle)

多智能体避碰：
- 使用RVO（Reciprocal Velocity Obstacles）
- 避免智能体互相碰撞
- 设置agent_priority决定优先级

3D寻路：
# NavigationAgent3D基本用法
var agent = NavigationAgent3D.new()
agent.target_position = Vector3(10, 0, 10)
if not agent.is_navigation_finished():
    var next_pos = agent.get_next_path_position()
    var direction = global_position.direction_to(next_pos)
    velocity = direction * speed""",
        "keywords": ["寻路", "导航", "Navigation", "AI", "路径", "A*", "agent", "障碍物"]
    },
    {
        "id": "lighting_shadows",
        "category": "光照和阴影",
        "title": "2D/3D光照和阴影系统",
        "content": """Godot的光照系统支持2D和3D场景。

2D光照：
- PointLight2D：点光源
- DirectionalLight2D：平行光（通常用于全局光照）
- LightOccluder2D：遮挡物，产生阴影
- Light2D：基础光照节点

PointLight2D属性：
- color：光源颜色
- energy：光照强度
- range：光照范围
- shadow_enabled：启用阴影
- shadow_filter：阴影过滤
- mode：混合模式（混合/添加/替换）

阴影设置：
# 启用节点阴影
light.shadow_enabled = true
light.shadow_filter = Light2D.SHADOW_FILTER_PCF7
light.shadow_color = Color(0, 0, 0, 0.5)

# 设置遮挡物
var occluder = LightOccluder2D.new()
occluder.occluder = occluder_polygon

3D光照：
- DirectionalLight3D：太阳/平行光
- OmniLight3D：点光源
- SpotLight3D：聚光灯
- LightmapGI：全局光照（烘焙）

环境光：
# 设置世界环境
var env = WorldEnvironment.new()
var environment = Environment.new()
environment.background_mode = Environment.BG_CLEAR_COLOR
environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
world_env.environment = environment""",
        "keywords": ["光照", "Light", "阴影", "Shadow", "PointLight", "DirectionalLight", "渲染", "环境"]
    },
    {
        "id": "particle_system",
        "category": "粒子系统",
        "title": "粒子系统和视觉效果",
        "content": """Godot的粒子系统用于创建各种视觉效果。

GPUParticles2D：
- 高性能GPU粒子
- 支持2D场景
- 使用粒子材质控制外观

粒子材质（ParticleProcessMaterial）：
- direction：粒子发射方向
- spread：扩散角度
- initial_velocity：初始速度
- gravity：重力
- scale：粒子大小
- color：粒子颜色
- lifetime：粒子生命周期

发射器形状：
- Point：点发射
- Box：矩形发射
- Circle：圆形发射
- Ring：环形发射
- Sphere：球形发射（3D）

粒子参数：
- amount：最大粒子数量
- lifetime：粒子存活时间
- one_shot：一次性发射
- emitting：是否正在发射

代码控制：
# 播放粒子效果
particles.emitting = true

# 一次性爆发
particles.one_shot = true
particles.emitting = true

# 修改粒子颜色
var material = particles.process_material as ParticleProcessMaterial
material.color = Color.RED

# 停止粒子
particles.emitting = false

常见效果：
- 爆炸：高初始速度+快速缩小
- 烟雾：缓慢上升+淡出
- 火焰：向上运动+颜色渐变
- 雨雪：重力下落+碰撞
- 魔法效果：旋转+发光

3D粒子（GPUParticles3D）：
- 类似2D但支持3D空间
- 可以使用3D网格作为粒子形状""",
        "keywords": ["粒子", "Particle", "GPU", "特效", "视觉", "爆炸", "烟雾", "火焰"]
    },
    {
        "id": "game_architecture",
        "category": "游戏架构",
        "title": "游戏架构模式和最佳实践",
        "content": """Godot游戏的推荐架构模式。

场景组合模式：
- 每个游戏对象一个场景
- 使用组合而非继承构建复杂对象
- 示例：玩家场景包含精灵、碰撞体、动画播放器

组件模式：
# 健康组件
class_name HealthComponent extends Node
signal health_changed(new_health, max_health)
signal died

@export var max_health: int = 100
var current_health: int = max_health

func take_damage(amount):
    current_health = max(0, current_health - amount)
    health_changed.emit(current_health, max_health)
    if current_health <= 0:
        died.emit()

func heal(amount):
    current_health = min(max_health, current_health + amount)
    health_changed.emit(current_health, max_health)

游戏循环模式：
extends Node

var game_state = "menu"
var score = 0

func _ready():
    EventBus.game_state_changed.connect(_on_state_changed)

func _on_state_changed(new_state):
    game_state = new_state
    match game_state:
        "menu": _setup_menu()
        "playing": _start_game()
        "paused": _pause_game()
        "game_over": _end_game()

节点组织建议：
res://
├── scenes/
│   ├── player/
│   │   ├── player.tscn
│   │   └── player.gd
│   ├── enemies/
│   ├── ui/
│   └── levels/
── scripts/
│   ├── components/
│   ├── systems/
│   └── utils/
├── assets/
── data/

避免的反模式：
- 不要在_process中做复杂计算
- 不要过度使用全局变量
- 不要硬编码节点路径
- 不要忽略资源管理
- 不要在主线程做I/O操作""",
        "keywords": ["架构", "模式", "组件", "组织", "最佳实践", "设计", "结构", "模块化"]
    },
    {
        "id": "beginner_workflow",
        "category": "入门指南",
        "title": "Godot新手入门完整流程",
        "content": """从零开始创建Godot游戏的完整流程。

第1步：创建项目
1. 打开Godot编辑器
2. 点击"新建项目"
3. 选择项目路径和渲染器（推荐Forward+或Mobile）
4. 选择2D或3D模式

第2步：项目设置
1. 设置窗口大小（项目设置 > Display > Window）
2. 配置输入映射（项目设置 > Input Map）
3. 设置自动加载（项目设置 > Autoload）
4. 配置物理参数（项目设置 > Physics）

第3步：创建第一个场景
1. 创建根节点（Node2D或Node3D）
2. 添加必要子节点
3. 保存场景为main.tscn

第4步：编写第一个脚本
extends CharacterBody2D

@export var speed = 200

func _physics_process(delta):
    var direction = Input.get_axis("move_left", "move_right")
    velocity.x = direction * speed
    move_and_slide()

第5步：设置场景
1. 添加碰撞体
2. 配置碰撞层和掩码
3. 添加相机
4. 设置输入动作

第6步：测试和调试
1. 按F5运行游戏
2. 使用输出面板查看日志
3. 使用调试器设置断点
4. 检查远程场景树

第7步：迭代开发
1. 添加新功能
2. 创建新场景
3. 实现场景切换
4. 添加UI界面
5. 添加音效和音乐
6. 优化性能

新手常见错误：
1. 忘记启用碰撞体
2. 节点路径写错
3. 信号连接失败
4. 在_process中处理物理
5. 忘记调用move_and_slide()
6. 资源路径使用错误

学习建议：
- 从2D简单游戏开始
- 理解场景树结构
- 掌握信号系统
- 学习GDScript基础
- 阅读官方文档
- 跟着官方教程练习""",
        "keywords": ["入门", "新手", "教程", "流程", "创建", "学习", "Godot 4", "指南", "步骤"]
    },
    {
        "id": "advanced_state_machine",
        "category": "高级架构",
        "title": "高级状态机深度实现技术",
        "content": """Godot中状态机的深度实现技术和最佳实践。

高级状态机架构：
1. 分层状态机（Hierarchical State Machine）
   - 父状态包含子状态集合
   - 子状态可以独立转换
   - 父状态管理共享资源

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

2. 推送状态机（Pushdown State Machine）
   - 使用栈管理状态
   - 支持状态暂停和恢复
   - 适用于需要临时状态切换的场景

var state_stack: Array[String] = []

func push_state(state_name: String):
    if state_stack.size() > 0:
        _pause_state(state_stack.back())
    state_stack.push_back(state_name)
    _enter_state(state_name)

func pop_state():
    if state_stack.size() == 0:
        return
    var current = state_stack.pop_back()
    _exit_state(current)
    if state_stack.size() > 0:
        _resume_state(state_stack.back())

3. 状态转换条件系统
   - 使用条件表达式定义转换规则
   - 支持优先级排序
   - 自动评估转换条件

class_name StateTransitionCondition extends Resource

@export var condition_type: String = "expression"
@export var expression: String = ""
@export var priority: int = 0

func evaluate(context: Dictionary) -> bool:
    match condition_type:
        "expression":
            var expr = Expression.new()
            expr.parse(expression)
            return expr.execute([], context)
        "signal":
            return context.get("signal_triggered", false)
        "timer":
            var timer = context.get("timer", null)
            return timer and timer.time_left == 0
    return false

状态模式最佳实践：
1. 使用枚举定义状态常量
   enum CharacterState { IDLE, WALK, RUN, JUMP, FALL, ATTACK }

2. 状态基类设计
   class_name State extends Node
   signal state_entered
   signal state_exited
   signal state_updated(delta)
   
   func enter(): pass
   func exit(): pass
   func update(delta): pass
   func physics_update(delta): pass

3. 状态转换日志记录
   func _log_transition(from_state: String, to_state: String, reason: String):
       print("[状态机] %s -> %s (原因: %s)" % [from_state, to_state, reason])

4. 状态转换守卫
   - 防止无效转换
   - 检查前置条件
   - 处理并发转换请求

5. 状态数据持久化
   - 序列化当前状态
   - 保存状态变量
   - 支持状态恢复

常见问题和解决方案：
- 状态转换卡顿：使用异步转换，避免阻塞主循环
- 状态泄漏：确保每个enter()都有对应的exit()
- 条件竞争：使用状态转换锁
- 内存泄漏：及时清理不再使用的状态实例""",
        "keywords": ["状态机", "State Machine", "分层", "推送", "转换条件", "架构", "高级模式", "Hierarchical"]
    },
    {
        "id": "multiplayer_sync_optimization",
        "category": "网络优化",
        "title": "多人游戏同步优化策略",
        "content": """Godot多人游戏中网络同步的优化技术和策略。

同步频率优化：
1. 动态同步频率调整
   var base_sync_rate: float = 10.0  # 基础同步频率(Hz)
   var current_sync_rate: float = base_sync_rate
   
   func _update_sync_rate():
       var player_count = get_tree().get_network_peer_count()
       # 根据玩家数量动态调整同步频率
       if player_count > 10:
           current_sync_rate = 5.0
       elif player_count > 5:
           current_sync_rate = 7.0
       else:
           current_sync_rate = base_sync_rate

2. 兴趣管理（Interest Management）
   - 只同步玩家附近实体的状态
   - 使用空间分区算法
   - 根据距离调整同步精度

class_name InterestManager extends Node

var sync_radius: float = 50.0
var spatial_grid: Dictionary = {}

func get_relevant_entities_for_player(player_id: int, player_pos: Vector2) -> Array:
    var relevant: Array = []
    var grid_size = sync_radius
    
    # 获取玩家所在网格及相邻网格
    var grid_x = int(player_pos.x / grid_size)
    var grid_y = int(player_pos.y / grid_size)
    
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            var key = "%d_%d" % [grid_x + dx, grid_y + dy]
            if spatial_grid.has(key):
                relevant.append_array(spatial_grid[key])
    
    return relevant

3. 状态压缩技术
   - 使用位字段压缩布尔状态
   - 量化浮点数值减少带宽
   - 增量更新只传输变化数据

# 位置量化示例
func quantize_position(pos: Vector3, precision: int = 100) -> Vector3i:
    return Vector3i(
        int(pos.x * precision),
        int(pos.y * precision),
        int(pos.z * precision)
    )

func dequantize_position(quantized: Vector3i, precision: int = 100) -> Vector3:
    return Vector3(
        float(quantized.x) / precision,
        float(quantized.y) / precision,
        float(quantized.z) / precision
    )

4. 预测和插值
   - 客户端预测减少感知延迟
   - 服务器端协调防止作弊
   - 插值平滑状态转换

# 客户端预测
class_name ClientPredictor extends Node

var predicted_positions: Array[Vector2] = []
var server_positions: Array[Vector2] = []

func apply_input(input_data: Dictionary):
    # 本地预测
    predicted_positions.push_back(predict_position(input_data))
    # 立即显示预测结果
    update_visual_position(predicted_positions.back())

func reconcile_with_server(server_pos: Vector2):
    server_positions.push_back(server_pos)
    # 如果预测偏差过大，进行校正
    var last_predicted = predicted_positions.back()
    var error = last_predicted.distance_to(server_pos)
    if error > 0.5:
        # 渐进式校正，避免跳跃
        smooth_correct_to(server_pos)

5. 快照同步系统
   - 定期发送完整状态快照
   - 客户端使用快照进行插值
   - 处理乱序和丢失的快照

@rpc("any_peer", "unreliable")
func send_state_snapshot(snapshot_id: int, timestamp: float, data: PackedByteArray):
    if snapshot_id <= last_processed_snapshot:
        return  # 丢弃过期快照
    
    last_processed_snapshot = snapshot_id
    var decoded = decode_snapshot(data)
    apply_smooth_interpolation(decoded)

# 快照插值
var previous_state: Dictionary = {}
var current_state: Dictionary = {}
var interpolation_factor: float = 0.0

func _process(delta):
    interpolation_factor += delta * interpolation_speed
    if interpolation_factor > 1.0:
        interpolation_factor = 1.0
    
    # 插值计算
    position = previous_state.position.lerp(
        current_state.position, 
        interpolation_factor
    )

性能监控指标：
- 同步延迟：< 50ms（优秀）, 50-100ms（良好）, > 100ms（需要优化）
- 丢包率：< 1%（优秀）, 1-5%（良好）, > 5%（需要优化）
- 带宽使用：< 50KB/s/玩家（优秀）, 50-150KB/s（良好）
- 预测准确率：> 95%（优秀）, 90-95%（良好）""",
        "keywords": ["多人", "同步", "优化", "预测", "插值", "兴趣管理", "压缩", "快照", "延迟"]
    },
    {
        "id": "network_latency_reduction",
        "category": "网络优化",
        "title": "网络延迟优化和减少技术",
        "content": """Godot多人游戏中减少网络延迟的技术和策略。

1. 连接优化
   # 使用ENet而非WebSocket以获得更低延迟
   var peer = ENetMultiplayerPeer.new()
   var host = peer.create_server(PORT, MAX_PLAYERS)
   
   # 配置ENet参数
   peer.get_host().compress(ENetConnection.COMPRESS_RANGE_CODER)
   peer.get_host().timeout(3000, 500, 3000)
   
   # 设置频道优先级
   # 频道0：可靠有序（关键数据）
   # 频道1：可靠无序（状态更新）
   # 频道2：不可靠（位置同步）

2. 消息优先级系统
   enum MessagePriority {
       CRITICAL = 0,   # 立即发送，可靠通道
       HIGH = 1,       # 高优先级，可靠通道
       NORMAL = 2,     # 普通优先级，可靠通道
       LOW = 3,        # 低优先级，不可靠通道
   }
   
   var message_queues: Dictionary = {
       MessagePriority.CRITICAL: [],
       MessagePriority.HIGH: [],
       MessagePriority.NORMAL: [],
       MessagePriority.LOW: [],
   }
   
   func process_message_queues(delta):
       # 每帧处理不同数量的消息
       var budget = int(delta * 1000)  # 毫秒预算
       var processed = 0
       
       # 优先处理高优先级消息
       for priority in [MessagePriority.CRITICAL, MessagePriority.HIGH]:
           var queue = message_queues[priority]
           while queue.size() > 0 and processed < budget:
               var msg = queue.pop_front()
               send_message(msg)
               processed += msg.size()

3. 数据序列化优化
   # 使用自定义二进制格式而非JSON
   class_name BinarySerializer extends RefCounted
   
   static func serialize_vector2(vec: Vector2) -> PackedByteArray:
       var bytes = PackedByteArray()
       bytes.resize(8)
       bytes.encode_float(0, vec.x)
       bytes.encode_float(4, vec.y)
       return bytes
   
   static func deserialize_vector2(bytes: PackedByteArray) -> Vector2:
       return Vector2(
           bytes.decode_float(0),
           bytes.decode_float(4)
       )
   
   # 使用变长编码减少数据大小
   static func encode_varint(value: int) -> PackedByteArray:
       var bytes = PackedByteArray()
       while value > 127:
           bytes.append((value & 0x7F) | 0x80)
           value = value >> 7
       bytes.append(value & 0x7F)
       return bytes

4. 客户端预测和服务器协调
   # 输入缓冲系统
   var input_buffer: Array[Dictionary] = []
   var confirmed_input_id: int = 0
   
   func process_local_input(input_data: Dictionary):
       input_data.id = get_next_input_id()
       input_data.timestamp = Time.get_ticks_msec()
       input_buffer.push_back(input_data)
       
       # 立即应用本地输入
       apply_input(input_data)
       
       # 发送输入到服务器
       send_input_to_server(input_data)
   
   func handle_server_confirmation(confirmed_id: int):
       # 移除已确认的输入
       while input_buffer.size() > 0 and input_buffer[0].id <= confirmed_id:
           input_buffer.pop_front()
       
       # 重新应用未确认的输入
       replay_unconfirmed_inputs()

5. 延迟补偿技术
   # 延迟补偿射击判定
   func check_hit_with_delay_compensation(
       shooter_id: int, 
       target_id: int,
       shot_position: Vector3,
       shot_timestamp: int
   ) -> bool:
       var delay = Time.get_ticks_msec() - shot_timestamp
       var target_history = get_target_position_history(target_id)
       
       # 回滚到射击时的目标位置
       var historical_position = interpolate_position_history(
           target_history, 
           shot_timestamp
       )
       
       # 使用历史位置进行碰撞检测
       return check_collision(shot_position, historical_position)

6. 网络拓扑优化
   - 使用P2P架构减少中转延迟
   - 实现NAT穿透（STUN/TURN）
   - 区域服务器选择

7. 带宽优化
   # 增量状态更新
   var last_sent_state: Dictionary = {}
   
   func send_incremental_update(current_state: Dictionary):
       var delta_state: Dictionary = {}
       
       for key in current_state:
           if not last_sent_state.has(key) or \
              current_state[key] != last_sent_state[key]:
               delta_state[key] = current_state[key]
       
       if delta_state.size() > 0:
           send_delta_update(delta_state)
           last_sent_state = current_state.duplicate()
       
   # 死区过滤
   var position_deadzone: float = 0.01
   var rotation_deadzone: float = 0.1
   
   func should_send_update(old_pos: Vector3, new_pos: Vector3) -> bool:
       return old_pos.distance_to(new_pos) > position_deadzone

延迟测量工具：
# RTT测量
var rtt_samples: Array[float] = []
var current_rtt: float = 0.0

func measure_rtt():
    var send_time = Time.get_ticks_msec()
    send_ping_request(send_time)

func handle_ping_response(send_time: int):
    var rtt = float(Time.get_ticks_msec() - send_time)
    rtt_samples.push_back(rtt)
    
    # 保持最近10个样本
    if rtt_samples.size() > 10:
        rtt_samples.pop_front()
    
    # 计算平均RTT
    current_rtt = rtt_samples.reduce(func(a, b): return a + b) / rtt_samples.size()

优化检查清单：
- [ ] 使用ENet而非WebSocket
- [ ] 实现消息优先级系统
- [ ] 使用二进制序列化
- [ ] 实现客户端预测
- [ ] 添加延迟补偿
- [ ] 优化带宽使用
- [ ] 监控RTT和丢包率
- [ ] 使用兴趣管理""",
        "keywords": ["延迟", "优化", "网络", "RTT", "带宽", "序列化", "预测", "补偿", "ENet"]
    },
    {
        "id": "advanced_physics",
        "category": "高级物理",
        "title": "高级物理引擎应用技术",
        "content": """Godot物理引擎的高级应用和优化技术。

1. 自定义物理材质
   # 创建动态物理材质
   var physics_material = PhysicsMaterial.new()
   physics_material.friction = 0.8
   physics_material.bounce = 0.3
   
   # 根据表面类型动态调整
   func get_surface_material(surface_type: String) -> PhysicsMaterial:
       match surface_type:
           "ice":
               return create_material(0.05, 0.1)
           "sand":
               return create_material(0.9, 0.0)
           "rubber":
               return create_material(0.6, 0.8)
       return create_material(0.5, 0.2)

2. 物理查询优化
   # 使用物理空间查询
   var space_state = get_world_2d().direct_space_state
   
   # 射线查询
   var query = PhysicsRayQueryParameters2D.create(
       start_pos, 
       end_pos, 
       collision_mask
   )
   var result = space_state.intersect_ray(query)
   
   # 形状查询
   var shape_query = PhysicsShapeQueryParameters2D.new()
   shape_query.shape = circle_shape
   shape_query.transform = Transform2D(0, position)
   shape_query.collision_mask = collision_mask
   var results = space_state.intersect_shape(shape_query)

3. 物理步进控制
   # 自定义物理步进
   func _physics_process(delta):
       # 在物理步进前处理
       pre_physics_update()
       
       # 执行自定义物理逻辑
       apply_custom_forces()
       
       # move_and_slide会在内部处理物理
       move_and_slide()
       
       # 在物理步进后处理
       post_physics_update()

4. 碰撞形状优化
   - 使用简单形状（Circle, Rectangle）而非复杂多边形
   - 合并相邻的碰撞形状
   - 使用CollisionPolygon2D的凸包模式
   - 为复杂对象使用多个简单碰撞体

5. 刚体控制技巧
   # 施加力的方式
   func apply_controlled_force(body: RigidBody2D, direction: Vector2, magnitude: float):
       var force = direction * magnitude
       body.apply_central_force(force)
   
   # 脉冲力用于瞬间效果
   func apply_impulse(body: RigidBody2D, direction: Vector2, magnitude: float):
       body.apply_central_impulse(direction * magnitude)
   
   # 扭矩控制旋转
   func apply_torque(body: RigidBody2D, torque_value: float):
       body.apply_torque(torque_value)

6. 物理调试可视化
   # 在编辑器中显示碰撞形状
   # 项目设置 > 调试 > 可见碰撞形状 > 显示
   
   # 运行时调试
   func draw_collision_debug():
       for child in get_children():
           if child is CollisionShape2D:
               var shape = child.shape
               if shape is CircleShape2D:
                   draw_circle(
                       child.position, 
                       shape.radius, 
                       Color(1, 0, 0, 0.3)
                   )

7. 物理性能优化
   - 使用StaticBody2D代替不移动的RigidBody2D
   - 合理设置物理层避免不必要的碰撞检测
   - 使用monitoring和monitorable属性控制检测
   - 限制活动刚体数量
   - 使用contact_monitor减少碰撞计算

8. 高级碰撞检测
   # 自定义碰撞回调
   func _integrate_forces(state: PhysicsDirectBodyState2D):
       for i in range(state.get_contact_count()):
           var collider = state.get_contact_collider_object(i)
           var position = state.get_contact_collider_position(i)
           var normal = state.get_contact_local_normal(i)
           
           # 处理碰撞逻辑
           handle_custom_collision(collider, position, normal)""",
        "keywords": ["物理", "碰撞", "RigidBody", "优化", "自定义", "查询", "材质", "调试"]
    },
    {
        "id": "advanced_ai_behavior",
        "category": "AI系统",
        "title": "高级AI行为和决策系统",
        "content": """Godot中AI行为和决策系统的高级实现。

1. 行为树（Behavior Tree）
   class_name BehaviorTree extends Node
   
   var root: BehaviorNode
   var blackboard: Dictionary = {}
   
   func _process(delta):
       root.tick(self, blackboard)

   # 行为节点基类
   class_name BehaviorNode extends Node
   
   enum State { SUCCESS, FAILURE, RUNNING }
   
   func tick(tree: BehaviorTree, blackboard: Dictionary) -> State:
       return State.SUCCESS

   # 选择节点
   class_name SelectorNode extends BehaviorNode
   
   var children: Array[BehaviorNode] = []
   
   func tick(tree: BehaviorTree, blackboard: Dictionary) -> State:
       for child in children:
           var result = child.tick(tree, blackboard)
           if result != State.FAILURE:
               return result
       return State.FAILURE

   # 序列节点
   class_name SequenceNode extends BehaviorNode
   
   var children: Array[BehaviorNode] = []
   var current_child: int = 0
   
   func tick(tree: BehaviorTree, blackboard: Dictionary) -> State:
       while current_child < children.size():
           var result = children[current_child].tick(tree, blackboard)
           if result == State.RUNNING:
               return State.RUNNING
           elif result == State.FAILURE:
               current_child = 0
               return State.FAILURE
           current_child += 1
       current_child = 0
       return State.SUCCESS

   # 条件节点
   class_name ConditionNode extends BehaviorNode
   
   var condition: String = ""
   
   func tick(tree: BehaviorTree, blackboard: Dictionary) -> State:
       return State.SUCCESS if blackboard.get(condition, false) else State.FAILURE

   # 行为节点
   class_name ActionNode extends BehaviorNode
   
   var action: String = ""
   
   func tick(tree: BehaviorTree, blackboard: Dictionary) -> State:
       # 执行动作逻辑
       return State.SUCCESS

2. 效用AI（Utility AI）
   class_name UtilityAI extends Node
   
   var actions: Array[UtilityAction] = []
   
   func select_best_action(context: Dictionary) -> UtilityAction:
       var best_score: float = -1.0
       var best_action: UtilityAction = null
       
       for action in actions:
           var score = action.calculate_score(context)
           if score > best_score:
               best_score = score
               best_action = action
       
       return best_action

   class_name UtilityAction extends Resource
   
   @export var name: String = ""
   @export var scorers: Array[UtilityScorer] = []
   
   func calculate_score(context: Dictionary) -> float:
       var total_score: float = 0.0
       var total_weight: float = 0.0
       
       for scorer in scorers:
           var weight = scorer.weight
           var score = scorer.evaluate(context)
           total_score += score * weight
           total_weight += weight
       
       return total_score / total_weight if total_weight > 0 else 0.0

3. 目标导向AI
   class_name GoalOrientedAI extends Node
   
   var current_goal: Goal = null
   var action_plan: Array[Action] = []
   
   func update_goal(new_goal: Goal):
       current_goal = new_goal
       action_plan = plan_actions_for_goal(new_goal)
   
   func plan_actions_for_goal(goal: Goal) -> Array[Action]:
       var plan: Array[Action] = []
       # 使用A*或其他规划算法
       # 返回达到目标所需的动作序列
       return plan

4. 群体AI行为
   # 群体移动
   class_name FlockingAI extends Node
   
   var agents: Array[Node2D] = []
   
   func update_flocking(delta):
       for agent in agents:
           var separation = calculate_separation(agent)
           var alignment = calculate_alignment(agent)
           var cohesion = calculate_cohesion(agent)
           
           var steering = separation + alignment + cohesion
           apply_steering(agent, steering)
   
   func calculate_separation(agent: Node2D) -> Vector2:
       var separation = Vector2.ZERO
       var count = 0
       
       for other in agents:
           if other == agent:
               continue
           var distance = agent.global_position.distance_to(other.global_position)
           if distance < 50.0:
               separation += agent.global_position - other.global_position
               count += 1
       
       if count > 0:
           separation /= count
           separation = separation.normalized()
       
       return separation

5. AI感知系统
   class_name AISensor extends Node
   
   @export var vision_range: float = 200.0
   @export var vision_angle: float = PI / 3.0
   @export var hearing_range: float = 150.0
   
   var detected_entities: Array[Dictionary] = []
   
   func update_sensors():
       detected_entities.clear()
       var space_state = get_world_2d().direct_space_state
       
       # 视觉检测
       for entity in get_entities_in_range(vision_range):
           if can_see_entity(entity, space_state):
               detected_entities.push_back({
                   "entity": entity,
                   "type": "visual",
                   "confidence": calculate_visual_confidence(entity)
               })
       
       # 听觉检测
       for sound in get_recent_sounds():
           if sound.distance < hearing_range:
               detected_entities.push_back({
                   "entity": sound.source,
                   "type": "audio",
                   "confidence": calculate_audio_confidence(sound)
               })""",
        "keywords": ["AI", "行为树", "效用AI", "群体", "感知", "决策", "目标导向", "Flocking"]
    },
    {
        "id": "advanced_rendering",
        "category": "渲染优化",
        "title": "高级渲染和视觉效果技术",
        "content": """Godot中高级渲染和视觉效果优化技术。

1. 后处理效果
   # 使用WorldEnvironment添加后处理
   var env = WorldEnvironment.new()
   var environment = Environment.new()
   
   # 泛光效果
   environment.glow_enabled = true
   environment.glow_intensity = 0.8
   environment.glow_bloom = 0.5
   environment.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
   
   # 色调映射
   environment.tonemap_mode = Environment.TONE_MAPPER_ACES
   environment.tonemap_exposure = 1.0
   
   # 屏幕空间反射
   environment.ssr_enabled = true
   environment.ssr_fade_in = 0.1
   environment.ssr_fade_out = 10.0
   environment.ssr_depth_tolerance = 0.1

2. 自定义着色器优化
   # 使用hint注解优化UI
   shader_type canvas_item;
   
   uniform vec4 color1 : source_color;
   uniform vec4 color2 : source_color;
   uniform float blend_factor : hint_range(0.0, 1.0);
   uniform sampler2D noise_texture;
   
   void fragment() {
       vec4 noise = texture(noise_texture, UV);
       COLOR = mix(color1, color2, blend_factor + noise.r * 0.1);
   }

3. 实例化渲染
   # 使用MultiMeshInstance3D优化大量相同对象
   var multi_mesh = MultiMesh.new()
   multi_mesh.mesh = sphere_mesh
   multi_mesh.transform_format = MultiMesh.TRANSFORM_3D
   multi_mesh.instance_count = 1000
   
   # 设置每个实例的变换
   for i in range(1000):
       var transform = Transform3D(Basis(), Vector3(randf() * 100, 0, randf() * 100))
       multi_mesh.set_instance_transform(i, transform)
   
   var instance = MultiMeshInstance3D.new()
   instance.multimesh = multi_mesh
   add_child(instance)

4. 可见性检测优化
   # 使用VisibilityNotifier3D
   var notifier = VisibilityNotifier3D.new()
   notifier.rect = BoxShape3D.new()
   notifier.screen_entered.connect(_on_screen_entered)
   notifier.screen_exited.connect(_on_screen_exited)
   
   func _on_screen_entered():
       # 开始更新逻辑
       set_process(true)
       set_physics_process(true)
   
   func _on_screen_exited():
       # 停止更新逻辑
       set_process(false)
       set_physics_process(false)

5. LOD系统实现
   class_name LODManager extends Node
   
   @export var lod_distances: Array[float] = [10.0, 30.0, 60.0]
   var lod_meshes: Array[Mesh] = []
   var current_lod: int = 0
   
   func _process(delta):
       var camera = get_viewport().get_camera_3d()
       if not camera:
           return
       
       var distance = camera.global_position.distance_to(global_position)
       
       # 确定LOD级别
       var new_lod = 0
       for i in range(lod_distances.size()):
           if distance > lod_distances[i]:
               new_lod = i + 1
       
       # 切换LOD
       if new_lod != current_lod:
           switch_lod(new_lod)

6. 批处理优化
   - 合并静态网格
   - 使用相同的材质和纹理
   - 减少绘制调用
   - 使用CanvasItemMaterial的混合模式

7. 光照烘焙
   # 烘焙光照贴图
   var lightmap = LightmapGI.new()
   lightmap.light_data = preload("res://lightmaps/scene1.lmbake")
   lightmap.bake_mode = LightmapGI.BAKE_STATIC
   add_child(lightmap)

8. 性能监控
   # 使用Performance类监控
   func get_performance_metrics() -> Dictionary:
       return {
           "fps": Performance.get_monitor(Performance.TIME_FPS),
           "frame_time": Performance.get_monitor(Performance.TIME_PROCESS),
           "draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
           "triangle_count": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
           "memory": Performance.get_monitor(Performance.MEMORY_STATIC),
       }""",
        "keywords": ["渲染", "后处理", "着色器", "实例化", "LOD", "批处理", "光照烘焙", "性能"]
    },
    {
        "id": "advanced_save_system",
        "category": "数据管理",
        "title": "高级存档和数据管理系统",
        "content": """Godot中高级存档和数据管理系统设计。

1. 增量存档系统
   class_name IncrementalSaveSystem extends Node
   
   const SAVE_DIR = "user://saves/"
   const AUTO_SAVE_INTERVAL = 30.0  # 秒
   
   var auto_save_timer: float = 0.0
   var current_save_slot: String = ""
   var save_version: int = 0
   
   func _process(delta):
       auto_save_timer += delta
       if auto_save_timer >= AUTO_SAVE_INTERVAL:
           auto_save_timer = 0.0
           auto_save()
   
   func auto_save():
       if current_save_slot.is_empty():
           return
       
       var save_data = collect_save_data()
       save_data.version = save_version + 1
       save_data.timestamp = Time.get_datetime_dict_from_system()
       
       # 保存增量数据
       save_incremental_data(save_data)
       save_version += 1
   
   func collect_save_data() -> Dictionary:
       var data: Dictionary = {
           "version": save_version,
           "player": collect_player_data(),
           "world": collect_world_data(),
           "inventory": collect_inventory_data(),
           "settings": collect_settings_data(),
       }
       return data
   
   func save_incremental_data(data: Dictionary):
       var file_path = SAVE_DIR + current_save_slot + "_v" + str(save_version) + ".save"
       var file = FileAccess.open(file_path, FileAccess.WRITE)
       if file:
           var json_string = JSON.stringify(data)
           file.store_string(json_string)
           file.close()

2. 存档压缩和优化
   # 使用自定义二进制格式存档
   class_name BinarySaveSystem extends Node
   
   func save_game_binary(data: Dictionary, path: String):
       var file = FileAccess.open(path, FileAccess.WRITE)
       if file:
           # 写入魔数
           file.store_32(0x474F5341)  # "GOSA" = Godot Save
           file.store_16(1)  # 版本号
           
           # 写入数据大小
           var json_string = JSON.stringify(data)
           file.store_32(json_string.length())
           
           # 写入压缩数据
           var compressed = json_string.to_utf8_buffer().compress()
           file.store_buffer(compressed)
           
           # 写入校验和
           var checksum = calculate_checksum(compressed)
           file.store_32(checksum)
           
           file.close()
   
   func load_game_binary(path: String) -> Dictionary:
       if not FileAccess.file_exists(path):
           return {}
       
       var file = FileAccess.open(path, FileAccess.READ)
       if not file:
           return {}
       
       # 验证魔数
       var magic = file.get_32()
       if magic != 0x474F5341:
           push_error("无效的存档文件")
           return {}
       
       # 读取版本
       var version = file.get_16()
       
       # 读取数据大小
       var data_size = file.get_32()
       
       # 读取并解压数据
       var compressed = file.get_buffer(file.get_length() - file.get_position() - 4)
       var decompressed = compressed.decompress(data_size)
       
       # 验证校验和
       var stored_checksum = file.get_32()
       var calculated_checksum = calculate_checksum(compressed)
       if stored_checksum != calculated_checksum:
           push_error("存档文件损坏")
           return {}
       
       # 解析JSON
       var json = JSON.new()
       json.parse(decompressed.get_string_from_utf8())
       return json.data if json.data is Dictionary else {}

3. 存档版本迁移
   class_name SaveMigrationSystem extends RefCounted
   
   static func migrate_save_data(data: Dictionary, from_version: int, to_version: int) -> Dictionary:
       var current_data = data.duplicate(true)
       current_data.version = from_version
       
       for v in range(from_version, to_version):
           match v:
               0:
                   current_data = migrate_v0_to_v1(current_data)
               1:
                   current_data = migrate_v1_to_v2(current_data)
               2:
                   current_data = migrate_v2_to_v3(current_data)
       
       current_data.version = to_version
       return current_data
   
   static func migrate_v0_to_v1(data: Dictionary) -> Dictionary:
       # 从v0迁移到v1：添加新的玩家属性
       if not data.has("player"):
           data.player = {}
       data.player.health = data.player.get("health", 100)
       data.player.max_health = data.player.get("max_health", 100)
       return data
   
   static func migrate_v1_to_v2(data: Dictionary) -> Dictionary:
       # 从v1迁移到v2：重构库存系统
       if data.has("inventory"):
           var old_inventory = data.inventory
           data.inventory = {
               "items": old_inventory.get("items", []),
               "capacity": old_inventory.get("capacity", 20),
               "currency": old_inventory.get("gold", 0)
           }
       return data
   
   static func migrate_v2_to_v3(data: Dictionary) -> Dictionary:
       # 从v2迁移到v3：添加世界状态
       data.world_state = {
           "completed_quests": [],
           "unlocked_areas": ["starting_area"],
           "boss_defeated": []
       }
       return data

4. 云存档同步
   class_name CloudSaveSync extends Node
   
   signal sync_started
   signal sync_completed
   signal sync_failed(error: String)
   
   var local_save_version: int = 0
   var cloud_save_version: int = 0
   
   func sync_with_cloud():
       sync_started.emit()
       
       # 获取云端存档版本
       var cloud_version = await fetch_cloud_version()
       
       if cloud_version > local_save_version:
           # 从云端下载
           var cloud_data = await fetch_cloud_save()
           if cloud_data:
               apply_cloud_save(cloud_data)
               local_save_version = cloud_version
               sync_completed.emit()
           else:
               sync_failed.emit("云端存档获取失败")
       elif local_save_version > cloud_version:
           # 上传到云端
           var local_data = collect_local_save()
           if await upload_cloud_save(local_data):
               cloud_save_version = local_save_version
               sync_completed.emit()
           else:
               sync_failed.emit("存档上传失败")
       else:
           # 版本相同，无需同步
           sync_completed.emit()

5. 存档加密
   # 简单XOR加密存档
   const SAVE_ENCRYPTION_KEY = "my_secret_key_12345"
   
   func encrypt_save_data(data: String) -> PackedByteArray:
       var bytes = data.to_utf8_buffer()
       var encrypted = PackedByteArray()
       encrypted.resize(bytes.size())
       
       for i in range(bytes.size()):
           var key_char = SAVE_ENCRYPTION_KEY[i % SAVE_ENCRYPTION_KEY.length()]
           encrypted[i] = bytes[i] ^ key_char.unicode_at(0)
       
       return encrypted
   
   func decrypt_save_data(encrypted: PackedByteArray) -> String:
       var decrypted = PackedByteArray()
       decrypted.resize(encrypted.size())
       
       for i in range(encrypted.size()):
           var key_char = SAVE_ENCRYPTION_KEY[i % SAVE_ENCRYPTION_KEY.length()]
           decrypted[i] = encrypted[i] ^ key_char.unicode_at(0)
       
       return decrypted.get_string_from_utf8()""",
        "keywords": ["存档", "保存", "加载", "压缩", "加密", "版本迁移", "云存档", "增量"]
    }
]
