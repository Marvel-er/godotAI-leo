"""
项目图谱生成 API
聚合 Godot 项目数据为图结构，用于前端 Cytoscape.js 可视化
"""
import json
import logging
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.database import get_db, GodotProject, GodotScene, GodotScript
from app.services.auth_service import get_current_user, User

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/projects", tags=["project-graph"])


def _make_node(id: str, label: str, node_type: str, **extra) -> Dict[str, Any]:
    """创建 Cytoscape 节点"""
    data = {"id": id, "label": label, "nodeType": node_type}
    data.update(extra)
    return {"data": data}


def _make_edge(source: str, target: str, edge_type: str, **extra) -> Dict[str, Any]:
    """创建 Cytoscape 边"""
    data = {"id": f"{source}->{target}:{edge_type}", "source": source, "target": target, "edgeType": edge_type}
    data.update(extra)
    return {"data": data}


def _build_overview_graph(project: GodotProject, scenes: List[GodotScene], scripts: List[GodotScript]) -> Dict[str, Any]:
    """构建项目概览图谱：文件结构 + 场景/脚本关系"""
    nodes = []
    edges = []
    
    # 根节点
    nodes.append(_make_node(f"project:{project.id}", project.name, "project",
                           icon="project", stats=f"{len(scenes)} 场景 / {len(scripts)} 脚本"))
    
    # 场景节点
    for scene in scenes:
        scene_id = f"scene:{scene.id}"
        nodes.append(_make_node(scene_id, scene.scene_name, "scene",
                               icon="scene", path=scene.file_path,
                               nodeCount=scene.node_count, rootType=scene.root_node_type or ""))
        edges.append(_make_edge(f"project:{project.id}", scene_id, "contains"))
        
        # 场景内的脚本引用
        scene_data = scene.scene_data or {}
        script_refs = scene_data.get("scripts", [])
        if isinstance(script_refs, dict):
            script_refs = list(script_refs.values())
        for ref in script_refs:
            if isinstance(ref, dict) and ref.get("script"):
                # 查找对应的脚本
                for s in scripts:
                    if s.file_path == ref["script"] or ref["script"].endswith(s.script_name):
                        edges.append(_make_edge(scene_id, f"script:{s.id}", "uses_script"))
                        break
    
    # 脚本节点
    for script in scripts:
        script_id = f"script:{script.id}"
        extends = script.extends or ""
        nodes.append(_make_node(script_id, script.script_name or script.class_name or "Script", "script",
                               icon="script", path=script.file_path, extends=extends,
                               className=script.class_name or "",
                               funcs=script.function_count, vars=script.variable_count, signals=script.signal_count))
        edges.append(_make_edge(f"project:{project.id}", script_id, "contains"))
        
        # 类继承关系
        if extends and extends not in ("Node", "Object", "RefCounted", "Resource"):
            # 查找内部继承
            for other in scripts:
                other_name = other.class_name or other.script_name.replace(".gd", "")
                if other_name == extends:
                    edges.append(_make_edge(script_id, f"script:{other.id}", "extends"))
                    break
    
    # 构建 summary 数据
    file_types = {"scenes": len(scenes), "scripts": len(scripts), "resources": project.resource_count or 0}
    
    complexities = []
    for s in scripts:
        sd = s.script_data or {}
        c = sd.get("complexity_score", 0)
        if c:
            complexities.append(c)
    avg_complexity = sum(complexities) / len(complexities) if complexities else 0
    
    top_scripts = sorted(scripts, key=lambda s: (s.script_data or {}).get("complexity_score", 0), reverse=True)[:5]
    
    summary = {
        "fileTypes": file_types,
        "avgComplexity": round(avg_complexity, 1),
        "totalNodes": sum(s.node_count or 0 for s in scenes),
        "totalFunctions": sum(s.function_count or 0 for s in scripts),
        "totalVariables": sum(s.variable_count or 0 for s in scripts),
        "totalSignals": sum(s.signal_count or 0 for s in scripts),
        "topScripts": [
            {"name": s.script_name or s.class_name, "complexity": (s.script_data or {}).get("complexity_score", 0), "functions": s.function_count or 0}
            for s in top_scripts
        ],
        "engineVersion": project.engine_version or "Unknown",
    }
    
    return {"nodes": nodes, "edges": edges, "summary": summary}


def _build_scene_tree_graph(scenes: List[GodotScene]) -> Dict[str, Any]:
    """构建场景节点树图谱：展示每个场景的节点树结构（层次化 children 格式）"""
    tree_items = []  # 层次化格式，用于前端树形视图
    nodes = []       # 保留扁平格式以兼容
    edges = []
    
    for scene in scenes:
        scene_data = scene.scene_data or {}
        tree = scene_data.get("tree", {})
        
        def build_tree(node_dict, parent_path=""):
            children = []
            if not isinstance(node_dict, dict):
                return children
            for name, content in node_dict.items():
                if not isinstance(content, dict):
                    continue
                node_type = content.get("type", "Node")
                has_script = bool(content.get("script"))
                node_children = build_tree(content.get("children", {}), f"{parent_path}/{name}")
                children.append({
                    "id": f"node:{scene.id}:{name}",
                    "name": name,
                    "type": node_type,
                    "hasScript": has_script,
                    "children": node_children,
                    "childCount": len(node_children),
                })
            return children
        
        root_nodes = build_tree(tree) if isinstance(tree, dict) else []
        tree_items.append({
            "sceneId": f"scene:{scene.id}",
            "sceneName": scene.scene_name,
            "filePath": scene.file_path,
            "rootType": scene.root_node_type or "",
            "nodeCount": scene.node_count or 0,
            "children": root_nodes,
        })
    
    return {"nodes": nodes, "edges": edges, "tree": tree_items}


def _build_dependency_graph(project: GodotProject, scenes: List[GodotScene], scripts: List[GodotScript]) -> Dict[str, Any]:
    """构建依赖关系图谱：展示文件间的引用和依赖关系"""
    nodes = []
    edges = []
    
    # 脚本节点
    for script in scripts:
        script_id = f"script:{script.id}"
        nodes.append(_make_node(script_id, script.script_name or script.class_name or "Script", "script",
                               icon="script", path=script.file_path,
                               extends=script.extends or "",
                               funcs=script.function_count))
        
        # 类继承
        extends = script.extends or ""
        if extends and extends not in ("Node", "Object", "RefCounted", "Resource",
                                        "Control", "Node2D", "Node3D", "Sprite2D",
                                        "CharacterBody2D", "CharacterBody3D",
                                        "Area2D", "Area3D", "RigidBody2D", "RigidBody3D",
                                        "KinematicBody2D", "KinematicBody3D",
                                        "Button", "Label", "LineEdit", "TextEdit",
                                        "Panel", "Container", "VBoxContainer", "HBoxContainer",
                                        "MarginContainer", "GridContainer",
                                        "Camera2D", "Camera3D", "Light2D", "Light3D",
                                        "AnimationPlayer", "AnimationTree",
                                        "AudioStreamPlayer", "AudioStreamPlayer2D", "AudioStreamPlayer3D",
                                        "Timer", "Tween", "HTTPRequest",
                                        "CanvasLayer", "Viewport", "SubViewport",
                                        "NavigationAgent2D", "NavigationAgent3D"):
            for other in scripts:
                other_name = other.class_name or other.script_name.replace(".gd", "")
                if other_name == extends:
                    edges.append(_make_edge(script_id, f"script:{other.id}", "extends"))
                    break
        
        # 节点引用依赖
        script_data = script.script_data or {}
        node_refs = script_data.get("node_references", [])
        if isinstance(node_refs, list):
            for ref in node_refs[:20]:  # 限制引用数量
                if isinstance(ref, str) and ref.startswith("res://"):
                    # 查找引用的脚本或场景
                    for other in scripts:
                        if ref in other.file_path:
                            edges.append(_make_edge(script_id, f"script:{other.id}", "references"))
                            break
    
    # 场景节点及脚本引用
    for scene in scenes:
        scene_id = f"scene:{scene.id}"
        nodes.append(_make_node(scene_id, scene.scene_name, "scene",
                               icon="scene", path=scene.file_path))
        
        scene_data = scene.scene_data or {}
        
        # 场景引用的脚本
        script_refs = scene_data.get("scripts", {})
        if isinstance(script_refs, dict):
            for node_name, script_path in script_refs.items():
                if isinstance(script_path, str):
                    for s in scripts:
                        if s.file_path == script_path or script_path.endswith(s.script_name):
                            edges.append(_make_edge(scene_id, f"script:{s.id}", "binds_script"))
                            break
        
        # 场景间的实例化引用
        resources = scene_data.get("resources", [])
        if isinstance(resources, list):
            for res in resources:
                if isinstance(res, dict) and res.get("type") == "PackedScene":
                    res_path = res.get("path", "")
                    for other_scene in scenes:
                        if res_path in other_scene.file_path:
                            edges.append(_make_edge(scene_id, f"scene:{other_scene.id}", "instances"))
                            break
    
    return {"nodes": nodes, "edges": edges}


def _build_signal_graph(scenes: List[GodotScene], scripts: List[GodotScript]) -> Dict[str, Any]:
    """构建信号流图谱：展示信号连接和通信关系"""
    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []
    seen_node_ids: set = set()
    
    def add_node(id: str, label: str, node_type: str, **extra):
        if id not in seen_node_ids:
            seen_node_ids.add(id)
            nodes.append(_make_node(id, label, node_type, **extra))
    
    def add_edge(source: str, target: str, edge_type: str, **extra):
        edge_id = f"{source}->{target}:{edge_type}"
        if edge_id not in seen_node_ids:
            seen_node_ids.add(edge_id)
            edges.append(_make_edge(source, target, edge_type, **extra))
    
    # 先收集脚本中的信号定义（避免在场景循环内重复创建）
    script_signal_map: Dict[str, List[str]] = {}  # script_id -> [signal_names]
    for script in scripts:
        script_data = script.script_data or {}
        script_signals = script_data.get("signals", [])
        if isinstance(script_signals, list) and script_signals:
            script_id = f"script:{script.id}"
            add_node(script_id, script.script_name or "Script", "script",
                    icon="script", path=script.file_path)
            sig_names = []
            for sig in script_signals:
                if isinstance(sig, dict):
                    sig_name = sig.get("name", "unknown")
                    sig_id = f"signal:{script.id}:{sig_name}"
                    add_node(sig_id, sig_name, "signal_def", icon="signal")
                    add_edge(script_id, sig_id, "defines_signal")
                    sig_names.append(sig_name)
            script_signal_map[script.id] = sig_names
    
    for scene in scenes:
        scene_id = f"scene:{scene.id}"
        scene_data = scene.scene_data or {}
        connections = scene_data.get("connections", [])
        
        if not connections:
            continue
        
        add_node(scene_id, scene.scene_name, "scene",
                icon="scene", path=scene.file_path)
        
        # 收集涉及的节点
        involved_nodes = set()
        for conn in connections:
            if isinstance(conn, dict):
                involved_nodes.add(conn.get("from", ""))
                involved_nodes.add(conn.get("to", ""))
        
        for node_name in involved_nodes:
            if not node_name:
                continue
            node_id = f"snode:{scene.id}:{node_name}"
            add_node(node_id, node_name, "node", icon="node")
            add_edge(scene_id, node_id, "contains_node")
        
        for conn in connections:
            if not isinstance(conn, dict):
                continue
            signal = conn.get("signal", "unknown")
            from_node = conn.get("from", "")
            to_node = conn.get("to", "")
            method = conn.get("method", "")
            
            if from_node and to_node:
                add_edge(f"snode:{scene.id}:{from_node}", f"snode:{scene.id}:{to_node}", "signal",
                        signal=signal, method=method, label=f".{signal} -> {method}()")
    
    return {"nodes": nodes, "edges": edges}


@router.get("/{project_id}/graph")
async def get_project_graph(
    project_id: str,
    graph_type: str = "overview",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取项目图谱数据"""
    # 查询项目
    result = await db.execute(
        select(GodotProject).where(
            GodotProject.id == project_id
        )
    )
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    # 查询场景
    scenes_result = await db.execute(
        select(GodotScene).where(GodotScene.project_id == project_id)
    )
    scenes = list(scenes_result.scalars().all())
    
    # 查询脚本
    scripts_result = await db.execute(
        select(GodotScript).where(GodotScript.project_id == project_id)
    )
    scripts = list(scripts_result.scalars().all())
    
    # 根据图谱类型构建数据
    valid_types = {"overview", "scene_tree", "dependencies", "signals"}
    if graph_type not in valid_types:
        raise HTTPException(status_code=400, detail=f"无效的图谱类型: {graph_type}，支持: {', '.join(sorted(valid_types))}")
    if graph_type == "scene_tree":
        graph_data = _build_scene_tree_graph(scenes)
    elif graph_type == "dependencies":
        graph_data = _build_dependency_graph(project, scenes, scripts)
    elif graph_type == "signals":
        graph_data = _build_signal_graph(scenes, scripts)
    else:  # overview
        graph_data = _build_overview_graph(project, scenes, scripts)
    
    response = {
        "project_id": project_id,
        "project_name": project.name,
        "graph_type": graph_type,
        "stats": {
            "scenes": len(scenes),
            "scripts": len(scripts),
            "nodes": len(graph_data["nodes"]),
            "edges": len(graph_data["edges"])
        },
        "elements": graph_data
    }
    
    # 添加 summary 数据（概览图谱）
    if "summary" in graph_data:
        response["summary"] = graph_data["summary"]
    
    # 添加 tree 数据（场景树图谱）
    if "tree" in graph_data:
        response["tree"] = graph_data["tree"]
    
    return response
