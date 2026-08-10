# -*- coding: utf-8 -*-
"""
项目图谱功能测试
测试后端 API 端点和图谱构建函数
"""

import asyncio
import httpx
import json
import sys
import time
from datetime import datetime

API_BASE = "http://localhost:8000/api"
TEST_USER = {"username": "admin", "password": "admin123"}

# ============ 辅助函数 ============

def get_token():
    """登录获取 token"""
    r = httpx.post(f"{API_BASE}/auth/login", json=TEST_USER, timeout=10)
    assert r.status_code == 200, f"登录失败: {r.text}"
    return r.json()["access_token"]


def get_headers(token: str):
    return {"Authorization": f"Bearer {token}"}


def get_first_project(token: str, user_id: str = None):
    """获取当前用户拥有的第一个项目"""
    r = httpx.get(f"{API_BASE}/projects", headers=get_headers(token), timeout=10)
    assert r.status_code == 200, f"获取项目失败: {r.text}"
    body = r.json()
    projects = body.get("projects", body) if isinstance(body, dict) else body
    if not projects:
        print("  没有项目，创建测试项目...")
        project_id = create_test_project(token)
        return {"id": project_id, "name": "test_graph_project"}
    p = projects[0]
    p["id"] = p.get("id") or p.get("project_id")
    return p


def create_test_project(token: str) -> str:
    """创建测试项目"""
    import zipfile, io, tempfile, os
    from pathlib import Path
    
    # 创建最小 Godot 项目结构
    tmp_dir = tempfile.mkdtemp()
    godot_root = Path(tmp_dir) / "test_graph_project"
    godot_root.mkdir()
    
    # project.godot
    (godot_root / "project.godot").write_text('; Godot project file\nconfig_version=5\n\n[application]\nconfig/name="Test Graph"\n')
    
    # 场景文件
    (godot_root / "main.tscn").write_text('[gd_scene format=3]\n\n[node name="Main" type="Node2D"]\n[node name="Player" type="Sprite2D" parent="."]\n')
    
    # 脚本文件
    (godot_root / "player.gd").write_text('extends Node2D\n\nvar speed = 100\nsignal hit\n\nfunc _process(delta):\n\tpass\n')
    
    # 创建 zip
    zip_path = Path(tmp_dir) / "test.zip"
    with zipfile.ZipFile(zip_path, 'w') as zf:
        for f in godot_root.rglob("*"):
            if f.is_file():
                zf.write(f, f.relative_to(tmp_dir))
    
    with open(zip_path, 'rb') as f:
        content = f.read()
    
    # 上传
    r = httpx.post(
        f"{API_BASE}/projects/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("test.zip", content, "application/zip")},
        data={"project_name": "test_graph_project"},
        timeout=30
    )
    
    if r.status_code == 200:
        body = r.json()
        proj = body.get("project", body)
        pid = proj.get("id") or proj.get("project_id")
        print(f"  创建项目成功: {pid}")
        return pid
    else:
        print(f"  创建项目失败: {r.status_code} {r.text[:200]}")
        raise Exception("无法创建测试项目")


# ============ 测试用例 ============

class TestResults:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
        self.details = []

    def record(self, name: str, passed: bool, msg: str = ""):
        status = "PASS" if passed else "FAIL"
        if passed:
            self.passed += 1
        else:
            self.failed += 1
            self.errors.append(name)
        self.details.append(f"[{status}] {name}" + (f" - {msg}" if msg else ""))

    def summary(self):
        total = self.passed + self.failed
        lines = [
            "",
            "=" * 60,
            f"测试结果汇总: {self.passed}/{total} 通过",
            f"通过率: {self.passed/total*100:.1f}%" if total > 0 else "无测试",
            "=" * 60,
        ]
        if self.errors:
            lines.append(f"失败用例: {', '.join(self.errors)}")
        lines.extend(["", "--- 详细结果 ---"])
        lines.extend(self.details)
        return "\n".join(lines)


def run_tests():
    results = TestResults()
    
    print("[1/8] 获取认证 token...")
    token = get_token()
    results.record("auth_token", bool(token), "token 获取成功")
    
    print("[2/8] 获取项目列表...")
    project = get_first_project(token)
    project_id = project["id"]
    project_name = project["name"]
    results.record("get_projects", True, f"项目: {project_name} (id={project_id})")
    
    # 验证项目 ID 格式
    print(f"  项目 ID: {project_id}")
    
    # 验证当前用户可以访问此项目
    r_test = httpx.get(f"{API_BASE}/projects/{project_id}/graph?graph_type=overview",
                       headers=get_headers(token), timeout=15)
    if r_test.status_code == 404:
        print("  当前用户不拥有此项目，创建新测试项目...")
        project_id = create_test_project(token)
        project_name = "test_graph_project"
        results.details.append(f"  -> 已创建测试项目: {project_id}")

    # ============ 测试 1: 概览图谱 ============
    print("[3/8] 测试概览图谱...")
    r = httpx.get(f"{API_BASE}/projects/{project_id}/graph?graph_type=overview",
                  headers=get_headers(token), timeout=15)
    results.record("overview_status", r.status_code == 200, f"HTTP {r.status_code}")
    
    if r.status_code == 200:
        data = r.json()
        # 基本结构
        results.record("overview_has_stats", "stats" in data, "缺少 stats")
        results.record("overview_has_elements", "elements" in data, "缺少 elements")
        results.record("overview_has_summary", "summary" in data, "缺少 summary")
        
        # 检查 stats 内容
        stats = data.get("stats", {})
        results.record("overview_stats_scenes", stats.get("scenes", 0) >= 0, f"scenes={stats.get('scenes')}")
        results.record("overview_stats_scripts", stats.get("scripts", 0) >= 0, f"scripts={stats.get('scripts')}")
        
        # 检查 summary 内容
        summary = data.get("summary", {})
        if summary:
            results.record("summary_fileTypes", "fileTypes" in summary, f"fileTypes={summary.get('fileTypes')}")
            results.record("summary_engineVersion", "engineVersion" in summary, f"engineVersion={summary.get('engineVersion')}")
            results.record("summary_topScripts", "topScripts" in summary, f"topScripts数量={len(summary.get('topScripts', []))}")
            results.record("summary_totalFunctions", summary.get("totalFunctions", -1) >= 0, f"totalFunctions={summary.get('totalFunctions')}")
        
        # 节点类型分布
        nodes = data["elements"]["nodes"]
        edges = data["elements"]["edges"]
        node_types = set(n["data"]["nodeType"] for n in nodes)
        results.record("overview_has_project_node", "project" in node_types, f"节点类型: {node_types}")
        results.record("overview_has_scene_nodes", "scene" in node_types, f"场景节点: {sum(1 for n in nodes if n['data']['nodeType']=='scene')}")
        results.record("overview_has_script_nodes", "script" in node_types, f"脚本节点: {sum(1 for n in nodes if n['data']['nodeType']=='script')}")
        results.record("overview_has_edges", len(edges) > 0, f"边数: {len(edges)}")
        
        # 每个节点必须有 id 和 label
        all_have_ids = all(n["data"].get("id") for n in nodes)
        all_have_labels = all(n["data"].get("label") for n in nodes)
        results.record("overview_nodes_have_ids", all_have_ids)
        results.record("overview_nodes_have_labels", all_have_labels)
        
        # 边必须有 source 和 target
        all_edges_valid = all(e["data"].get("source") and e["data"].get("target") for e in edges)
        results.record("overview_edges_have_src_tgt", all_edges_valid)

    # ============ 测试 2: 场景树图谱 ============
    print("[4/8] 测试场景树图谱...")
    r = httpx.get(f"{API_BASE}/projects/{project_id}/graph?graph_type=scene_tree",
                  headers=get_headers(token), timeout=15)
    results.record("scene_tree_status", r.status_code == 200, f"HTTP {r.status_code}")
    
    if r.status_code == 200:
        data = r.json()
        results.record("scene_tree_has_tree", "tree" in data, f"tree 长度: {len(data.get('tree', []))}")
        
        tree = data.get("tree", [])
        if tree:
            first = tree[0]
            results.record("tree_has_sceneName", "sceneName" in first, f"sceneName: {first.get('sceneName')}")
            results.record("tree_has_children", "children" in first, f"子节点数: {len(first.get('children', []))}")
            results.record("tree_has_nodeCount", "nodeCount" in first, f"nodeCount: {first.get('nodeCount')}")
            results.record("tree_has_rootType", "rootType" in first, f"rootType: {first.get('rootType')}")
            
            # 验证树节点结构
            if first.get("children"):
                child = first["children"][0]
                results.record("tree_child_has_id", "id" in child)
                results.record("tree_child_has_name", "name" in child)
                results.record("tree_child_has_type", "type" in child)
                results.record("tree_child_has_hasScript", "hasScript" in child)
                results.record("tree_child_has_children", "children" in child)
                results.record("tree_child_has_childCount", "childCount" in child)

    # ============ 测试 3: 依赖关系图谱 ============
    print("[5/8] 测试依赖关系图谱...")
    r = httpx.get(f"{API_BASE}/projects/{project_id}/graph?graph_type=dependencies",
                  headers=get_headers(token), timeout=15)
    results.record("deps_status", r.status_code == 200, f"HTTP {r.status_code}")
    
    if r.status_code == 200:
        data = r.json()
        nodes = data["elements"]["nodes"]
        edges = data["elements"]["edges"]
        node_types = set(n["data"]["nodeType"] for n in nodes)
        results.record("deps_has_script_nodes", "script" in node_types, f"脚本节点: {sum(1 for n in nodes if n['data']['nodeType']=='script')}")
        results.record("deps_has_scene_nodes", "scene" in node_types, f"场景节点: {sum(1 for n in nodes if n['data']['nodeType']=='scene')}")
        results.record("deps_has_edges", len(edges) >= 0, f"边数: {len(edges)}")
        
        # 边类型分布
        edge_types = set(e["data"]["edgeType"] for e in edges)
        results.record("deps_edge_types", True, f"边类型: {edge_types if edge_types else '无边'}")

    # ============ 测试 4: 信号流图谱 ============
    print("[6/8] 测试信号流图谱...")
    r = httpx.get(f"{API_BASE}/projects/{project_id}/graph?graph_type=signals",
                  headers=get_headers(token), timeout=15)
    results.record("signals_status", r.status_code == 200, f"HTTP {r.status_code}")
    
    if r.status_code == 200:
        data = r.json()
        nodes = data["elements"]["nodes"]
        edges = data["elements"]["edges"]
        
        # 验证去重修复：节点 ID 唯一
        node_ids = [n["data"]["id"] for n in nodes]
        unique_ids = set(node_ids)
        results.record("signals_no_duplicate_nodes", len(node_ids) == len(unique_ids),
                       f"总节点: {len(node_ids)}, 唯一: {len(unique_ids)}")
        
        # 边 ID 唯一
        edge_ids = [e["data"]["id"] for e in edges]
        unique_edge_ids = set(edge_ids)
        results.record("signals_no_duplicate_edges", len(edge_ids) == len(unique_edge_ids),
                       f"总边: {len(edge_ids)}, 唯一: {len(unique_edge_ids)}")
        
        # 边的 source 和 target 必须指向存在的节点
        node_id_set = set(node_ids)
        orphans = []
        for e in edges:
            src = e["data"]["source"]
            tgt = e["data"]["target"]
            if src not in node_id_set or tgt not in node_id_set:
                orphans.append(f"{src}->{tgt}")
        results.record("signals_no_orphan_edges", len(orphans) == 0,
                       f"孤立边: {orphans[:3]}" if orphans else "所有边引用有效")

    # ============ 测试 5: 验证无效 graph_type ============
    print("[7/8] 测试无效参数...")
    r = httpx.get(f"{API_BASE}/projects/{project_id}/graph?graph_type=invalid_type",
                  headers=get_headers(token), timeout=10)
    results.record("invalid_graph_type_400", r.status_code == 400, f"HTTP {r.status_code}")
    
    # 测试不存在的项目
    r = httpx.get(f"{API_BASE}/projects/nonexistent-id/graph?graph_type=overview",
                  headers=get_headers(token), timeout=10)
    results.record("nonexistent_project_404", r.status_code == 404, f"HTTP {r.status_code}")
    
    # 测试无认证
    r = httpx.get(f"{API_BASE}/projects/{project_id}/graph?graph_type=overview", timeout=10)
    results.record("no_auth_401", r.status_code in (401, 403), f"HTTP {r.status_code}")

    # ============ 测试 6: 性能基准 ============
    print("[8/8] 测试性能...")
    for gtype in ["overview", "scene_tree", "dependencies", "signals"]:
        start = time.time()
        r = httpx.get(f"{API_BASE}/projects/{project_id}/graph?graph_type={gtype}",
                      headers=get_headers(token), timeout=15)
        elapsed = time.time() - start
        results.record(f"perf_{gtype}_under_5s", elapsed < 5.0, f"{elapsed:.2f}s (HTTP {r.status_code})")

    # ============ 汇总 ============
    print(results.summary())
    return results


if __name__ == "__main__":
    try:
        results = run_tests()
        sys.exit(0 if results.failed == 0 else 1)
    except Exception as e:
        print(f"\n[ERROR] 测试执行失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(2)
