"""
.gd脚本文件解析器
解析GDScript脚本文件，提取类定义、函数、变量、信号等
"""
import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


@dataclass
class GDFunction:
    """GDScript函数"""
    name: str
    parameters: List[Dict[str, str]] = field(default_factory=list)
    return_type: Optional[str] = None
    is_static: bool = False
    is_virtual: bool = False
    start_line: int = 0
    end_line: int = 0
    body: str = ""
    docstring: Optional[str] = None


@dataclass
class GDVariable:
    """GDScript变量"""
    name: str
    type: Optional[str] = None
    default_value: Optional[str] = None
    is_export: bool = False
    export_type: Optional[str] = None
    is_onready: bool = False
    is_static: bool = False
    line_number: int = 0


@dataclass
class GDSignal:
    """GDScript信号"""
    name: str
    parameters: List[Dict[str, str]] = field(default_factory=list)
    line_number: int = 0


@dataclass
class GDClass:
    """GDScript类信息"""
    name: Optional[str] = None
    extends: Optional[str] = None
    class_name: Optional[str] = None
    is_tool: bool = False
    functions: List[GDFunction] = field(default_factory=list)
    variables: List[GDVariable] = field(default_factory=list)
    signals: List[GDSignal] = field(default_factory=list)
    enums: List[Dict[str, Any]] = field(default_factory=list)
    constants: List[Dict[str, Any]] = field(default_factory=list)
    inner_classes: List[str] = field(default_factory=list)


@dataclass
class ParsedScript:
    """解析后的脚本数据"""
    file_path: str
    script_name: str
    class_info: GDClass = field(default_factory=GDClass)
    dependencies: List[str] = field(default_factory=list)
    line_count: int = 0
    complexity_score: float = 0.0


class GDParser:
    """GDScript解析器"""
    
    def __init__(self):
        self._class_pattern = re.compile(r'^class_name\s+(\w+)')
        self._extends_pattern = re.compile(r'^extends\s+(\w+)')
        self._tool_pattern = re.compile(r'^@tool\s*$')
        self._func_pattern = re.compile(r'^(?:static\s+)?func\s+(\w+)\s*\((.*?)\)\s*(?:->\s*(\w+))?\s*:')
        self._var_pattern = re.compile(r'^(?:@\w+\s+)*var\s+(\w+)\s*(?::\s*(\w+))?\s*(?:(?::=)|(?:=))\s*(.+?)$')
        self._signal_pattern = re.compile(r'^signal\s+(\w+)\s*(?:\((.*?)\))?\s*$')
        self._enum_pattern = re.compile(r'^enum\s+(\w+)\s*\{')
        self._const_pattern = re.compile(r'^const\s+(\w+)\s*(?::\s*(\w+))?\s*=\s*(.+)$')
        self._class_var_pattern = re.compile(r'^(?:@\w+\s+)*var\s+(\w+)\s*(?::\s*(\w+))?\s*(?:(?::=)|(?:=))\s*(.+?)$')
    
    def parse(self, file_path: str, content: str) -> ParsedScript:
        """解析.gd文件内容"""
        script = ParsedScript(
            file_path=file_path,
            script_name=file_path.split('/')[-1].replace('.gd', '')
        )
        
        lines = content.split('\n')
        script.line_count = len(lines)
        
        current_func = None
        func_indent = 0
        docstring_buffer = []
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            
            if not stripped or stripped.startswith('#'):
                if stripped.startswith('##'):
                    docstring_buffer.append(stripped[2:].strip())
                continue
            
            if not current_func:
                tool_match = self._tool_pattern.match(stripped)
                if tool_match:
                    script.class_info.is_tool = True
                    continue
                
                class_match = self._class_pattern.match(stripped)
                if class_match:
                    script.class_info.class_name = class_match.group(1)
                    script.class_info.name = class_match.group(1)
                    continue
                
                extends_match = self._extends_pattern.match(stripped)
                if extends_match:
                    script.class_info.extends = extends_match.group(1)
                    script.dependencies.append(extends_match.group(1))
                    continue
                
                signal_match = self._signal_pattern.match(stripped)
                if signal_match:
                    signal = GDSignal(
                        name=signal_match.group(1),
                        line_number=i + 1
                    )
                    if signal_match.group(2):
                        params = [p.strip() for p in signal_match.group(2).split(',')]
                        for p in params:
                            parts = p.split(':')
                            param_info = {'name': parts[0].strip()}
                            if len(parts) > 1:
                                param_info['type'] = parts[1].strip()
                            signal.parameters.append(param_info)
                    script.class_info.signals.append(signal)
                    docstring_buffer = []
                    continue
                
                enum_match = self._enum_pattern.match(stripped)
                if enum_match:
                    enum_name = enum_match.group(1)
                    enum_values = {}
                    for j in range(i + 1, len(lines)):
                        enum_line = lines[j].strip()
                        if enum_line == '}':
                            break
                        if enum_line and not enum_line.startswith('#'):
                            parts = enum_line.split('=')
                            key = parts[0].strip().rstrip(',')
                            value = parts[1].strip().rstrip(',') if len(parts) > 1 else None
                            enum_values[key] = value
                    script.class_info.enums.append({
                        'name': enum_name,
                        'values': enum_values
                    })
                    continue
                
                const_match = self._const_pattern.match(stripped)
                if const_match:
                    script.class_info.constants.append({
                        'name': const_match.group(1),
                        'type': const_match.group(2),
                        'value': const_match.group(3).strip()
                    })
                    continue
                
                var_match = self._class_var_pattern.match(stripped)
                if var_match:
                    var = GDVariable(
                        name=var_match.group(1),
                        type=var_match.group(2),
                        default_value=var_match.group(3),
                        is_export='@export' in stripped,
                        is_onready='@onready' in stripped,
                        line_number=i + 1
                    )
                    script.class_info.variables.append(var)
                    docstring_buffer = []
                    continue
            
            func_match = self._func_pattern.match(stripped)
            if func_match:
                if current_func:
                    current_func.end_line = i
                    current_func.body = '\n'.join(lines[current_func.start_line:i])
                    script.class_info.functions.append(current_func)
                
                func_name = func_match.group(1)
                params_str = func_match.group(2)
                return_type = func_match.group(3)
                
                parameters = []
                if params_str:
                    for p in params_str.split(','):
                        p = p.strip()
                        if p:
                            parts = p.split(':')
                            param_info = {'name': parts[0].strip()}
                            if len(parts) > 1:
                                param_info['type'] = parts[1].strip()
                            parameters.append(param_info)
                
                current_func = GDFunction(
                    name=func_name,
                    parameters=parameters,
                    return_type=return_type,
                    is_static='static' in stripped,
                    is_virtual=func_name.startswith('_') and func_name in [
                        '_ready', '_process', '_physics_process', '_input',
                        '_unhandled_input', '_enter_tree', '_exit_tree',
                        '_draw', '_notification', '_get_configuration_warnings'
                    ],
                    start_line=i,
                    docstring='\n'.join(docstring_buffer) if docstring_buffer else None
                )
                func_indent = len(line) - len(line.lstrip())
                docstring_buffer = []
                continue
            
            if current_func:
                current_indent = len(line) - len(line.lstrip())
                if current_indent <= func_indent and stripped and not stripped.startswith('#'):
                    current_func.end_line = i
                    current_func.body = '\n'.join(lines[current_func.start_line:i])
                    script.class_info.functions.append(current_func)
                    current_func = None
        
        if current_func:
            current_func.end_line = len(lines)
            current_func.body = '\n'.join(lines[current_func.start_line:])
            script.class_info.functions.append(current_func)
        
        script.complexity_score = self._calculate_complexity(script)
        
        return script
    
    def _calculate_complexity(self, script: ParsedScript) -> float:
        """计算脚本复杂度分数"""
        score = 0.0
        
        score += len(script.class_info.functions) * 2
        score += len(script.class_info.variables)
        score += len(script.class_info.signals) * 0.5
        
        for func in script.class_info.functions:
            body = func.body
            score += body.count('if ') * 1
            score += body.count('elif ') * 1
            score += body.count('else:') * 1
            score += body.count('for ') * 2
            score += body.count('while ') * 2
            score += body.count('match ') * 2
            score += body.count('try:') * 3
            score += body.count('yield') * 2
            score += body.count('await') * 2
        
        return min(score / 10.0, 10.0)
    
    def extract_class_summary(self, script: ParsedScript) -> Dict[str, Any]:
        """提取类摘要"""
        return {
            'name': script.class_info.name or script.script_name,
            'extends': script.class_info.extends,
            'is_tool': script.class_info.is_tool,
            'function_count': len(script.class_info.functions),
            'variable_count': len(script.class_info.variables),
            'signal_count': len(script.class_info.signals),
            'public_functions': [f.name for f in script.class_info.functions if not f.name.startswith('_')],
            'virtual_functions': [f.name for f in script.class_info.functions if f.is_virtual],
            'exported_variables': [v.name for v in script.class_info.variables if v.is_export],
            'signals': [s.name for s in script.class_info.signals],
            'dependencies': script.dependencies,
            'complexity': script.complexity_score,
            'line_count': script.line_count
        }
    
    def get_function_calls(self, script: ParsedScript) -> Dict[str, List[str]]:
        """获取函数调用关系"""
        calls = {}
        
        for func in script.class_info.functions:
            func_calls = []
            body = func.body
            
            self_calls = re.findall(r'self\.(\w+)\s*\(', body)
            func_calls.extend(self_calls)
            
            direct_calls = re.findall(r'(?<!\w)(\w+)\s*\(', body)
            builtins = {'print', 'printerr', 'printraw', 'prints', 'printt', 'push_error', 'push_warning',
                       'range', 'len', 'str', 'int', 'float', 'bool', 'type_exists', 'is_instance_valid',
                       'load', 'preload', 'yield', 'await'}
            for call in direct_calls:
                if call not in builtins and call != func.name:
                    func_calls.append(call)
            
            calls[func.name] = list(set(func_calls))
        
        return calls
    
    def get_node_references(self, script: ParsedScript) -> List[str]:
        """获取节点引用"""
        references = set()
        
        for var in script.class_info.variables:
            if var.default_value:
                dollar_refs = re.findall(r'\$([A-Za-z0-9_/]+)', var.default_value)
                references.update(dollar_refs)
        
        for func in script.class_info.functions:
            body = func.body
            
            get_node_refs = re.findall(r'get_node\(\s*"([^"]+)"\s*\)', body)
            references.update(get_node_refs)
            
            dollar_refs = re.findall(r'\$([A-Za-z0-9_/]+)', body)
            references.update(dollar_refs)
            
            path_refs = re.findall(r'(?:get_node|has_node)\(\s*["\']([^"\']+)["\']\s*\)', body)
            references.update(path_refs)
        
        return sorted(list(references))


gd_parser = GDParser()
