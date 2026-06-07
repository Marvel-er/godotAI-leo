"""
.tscn场景文件解析器
解析Godot场景文件，提取节点结构、属性和关系
"""
import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


@dataclass
class GodotNode:
    """Godot节点数据"""
    name: str
    type: str
    parent: Optional[str] = None
    properties: Dict[str, Any] = field(default_factory=dict)
    children: List[str] = field(default_factory=list)
    script: Optional[str] = None
    groups: List[str] = field(default_factory=list)


@dataclass
class ParsedScene:
    """解析后的场景数据"""
    file_path: str
    scene_name: str
    root_node: Optional[GodotNode] = None
    nodes: Dict[str, GodotNode] = field(default_factory=dict)
    resources: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    node_count: int = 0
    script_references: List[str] = field(default_factory=list)


class TSCNParser:
    """Godot .tscn文件解析器"""
    
    def __init__(self):
        self._node_pattern = re.compile(r'\[node\s+name="([^"]+)"\s*(?:type="([^"]*)")?\s*(?:parent="([^"]*)")?\s*(?:instance=ExtResource\(\s*"?(\d+)"?\s*\))?\s*\]')
        self._resource_pattern = re.compile(r'\[ext_resource\s+type="([^"]+)"\s+path="([^"]+)"\s+id="(\d+)"\s*\]')
        self._sub_resource_pattern = re.compile(r'\[sub_resource\s+type="([^"]+)"\s+id="(\d+)"\s*\]')
        self._property_pattern = re.compile(r'^(\w[\w/]*)\s*=\s*(.+)$')
        self._connection_pattern = re.compile(r'\[connection\s+signal="([^"]+)"\s+from="([^"]+)"\s+to="([^"]+)"\s+method="([^"]+)"\s*\]')
    
    def parse(self, file_path: str, content: str) -> ParsedScene:
        """解析.tscn文件内容"""
        scene = ParsedScene(
            file_path=file_path,
            scene_name=file_path.split('/')[-1].replace('.tscn', '')
        )
        
        current_node = None
        resources = {}
        
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            
            if not line or line.startswith(';'):
                continue
            
            if line.startswith('[gd_scene'):
                scene.metadata['format'] = line
                continue
            
            if line.startswith('[ext_resource'):
                match = self._resource_pattern.match(line)
                if match:
                    res_type, res_path, res_id = match.groups()
                    resources[res_id] = {
                        'type': res_type,
                        'path': res_path
                    }
                    scene.resources.append({
                        'id': res_id,
                        'type': res_type,
                        'path': res_path
                    })
                    if res_path.endswith('.gd'):
                        scene.script_references.append(res_path)
                continue
            
            if line.startswith('[sub_resource'):
                match = self._sub_resource_pattern.match(line)
                if match:
                    res_type, res_id = match.groups()
                    resources[res_id] = {
                        'type': res_type,
                        'id': res_id
                    }
                continue
            
            if line.startswith('[node'):
                match = self._node_pattern.match(line)
                if match:
                    name, node_type, parent, instance = match.groups()
                    
                    node = GodotNode(
                        name=name,
                        type=node_type or "Node",
                        parent=parent
                    )
                    
                    if instance and instance in resources:
                        node.properties['instance'] = resources[instance]
                    
                    scene.nodes[name] = node
                    
                    if parent is None:
                        scene.root_node = node
                    elif parent == ".":
                        if scene.root_node:
                            scene.root_node.children.append(name)
                    else:
                        if parent in scene.nodes:
                            scene.nodes[parent].children.append(name)
                    
                    current_node = node
                    scene.node_count += 1
                continue
            
            if line.startswith('[connection'):
                match = self._connection_pattern.match(line)
                if match:
                    signal, from_node, to_node, method = match.groups()
                    if 'connections' not in scene.metadata:
                        scene.metadata['connections'] = []
                    scene.metadata['connections'].append({
                        'signal': signal,
                        'from': from_node,
                        'to': to_node,
                        'method': method
                    })
                continue
            
            if current_node:
                prop_match = self._property_pattern.match(line)
                if prop_match:
                    key, value = prop_match.groups()
                    current_node.properties[key] = self._parse_value(value)
                    
                    if key == 'script' and 'ExtResource' in str(value):
                        script_id = re.search(r'ExtResource\(\s*"?(\d+)"?\s*\)', str(value))
                        if script_id and script_id.group(1) in resources:
                            current_node.script = resources[script_id.group(1)]['path']
        
        return scene
    
    def _parse_value(self, value: str) -> Any:
        """解析属性值"""
        value = value.strip()
        
        if value == 'true':
            return True
        if value == 'false':
            return False
        if value == 'null':
            return None
        
        try:
            if '.' in value:
                return float(value)
            return int(value)
        except ValueError:
            pass
        
        if value.startswith('"') and value.endswith('"'):
            return value[1:-1]
        
        if value.startswith('(') and value.endswith(')'):
            inner = value[1:-1]
            parts = [v.strip() for v in inner.split(',')]
            try:
                return tuple(float(v) for v in parts)
            except ValueError:
                return inner
        
        if value.startswith('Vector2('):
            inner = value[len('Vector2('):-1]
            parts = [v.strip() for v in inner.split(',')]
            try:
                return {'type': 'Vector2', 'x': float(parts[0]), 'y': float(parts[1])}
            except (ValueError, IndexError):
                return value
        
        if value.startswith('Vector3('):
            inner = value[len('Vector3('):-1]
            parts = [v.strip() for v in inner.split(',')]
            try:
                return {'type': 'Vector3', 'x': float(parts[0]), 'y': float(parts[1]), 'z': float(parts[2])}
            except (ValueError, IndexError):
                return value
        
        if value.startswith('Color('):
            inner = value[len('Color('):-1]
            parts = [v.strip() for v in inner.split(',')]
            try:
                return {'type': 'Color', 'r': float(parts[0]), 'g': float(parts[1]), 'b': float(parts[2]), 'a': float(parts[3])}
            except (ValueError, IndexError):
                return value
        
        if value.startswith('ExtResource('):
            return value
        
        if value.startswith('SubResource('):
            return value
        
        return value
    
    def extract_scene_tree(self, scene: ParsedScene) -> Dict[str, Any]:
        """提取场景树结构"""
        if not scene.root_node:
            return {}
        
        def build_tree(node_name: str) -> Dict[str, Any]:
            node = scene.nodes.get(node_name)
            if not node:
                return {}
            
            tree = {
                'name': node.name,
                'type': node.type,
                'script': node.script,
                'properties': {k: v for k, v in node.properties.items() if k not in ['script', 'instance']},
                'children': []
            }
            
            for child_name in node.children:
                child_tree = build_tree(child_name)
                if child_tree:
                    tree['children'].append(child_tree)
            
            return tree
        
        return build_tree(scene.root_node.name)
    
    def get_node_dependencies(self, scene: ParsedScene) -> Dict[str, List[str]]:
        """获取节点依赖关系"""
        dependencies = {}
        
        for node_name, node in scene.nodes.items():
            deps = []
            
            if node.script:
                deps.append(f"script:{node.script}")
            
            for prop_key, prop_value in node.properties.items():
                if isinstance(prop_value, str):
                    if 'ExtResource' in prop_value:
                        resource_match = re.search(r'ExtResource\(\s*"?(\d+)"?\s*\)', prop_value)
                        if resource_match:
                            deps.append(f"resource:{resource_match.group(1)}")
            
            if node_name in scene.metadata.get('connections', []):
                deps.append("signal:connected")
            
            dependencies[node_name] = deps
        
        return dependencies


tscn_parser = TSCNParser()
