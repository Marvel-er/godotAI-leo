"""
Godot项目服务
处理项目上传、解析、存储和查询
"""
import os
import zipfile
import shutil
import uuid
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import asyncio
import logging

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.database import GodotProject, GodotScene, GodotScript
from app.services.tscn_parser import tscn_parser, ParsedScene
from app.services.gd_parser import gd_parser, ParsedScript
from app.core.errors import AppException, ErrorCode

logger = logging.getLogger(__name__)

UPLOAD_DIR = Path("./data/uploads")
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB
ALLOWED_EXTENSIONS = {'.zip'}
GODOT_EXTENSIONS = {'.tscn', '.tres', '.gd', '.cfg', '.import', '.gdshader', '.res'}


class ProjectService:
    """Godot项目服务"""
    
    def __init__(self):
        self.upload_dir = UPLOAD_DIR
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self._project_cache: Dict[str, Dict[str, Any]] = {}
    
    async def upload_project(
        self,
        db: AsyncSession,
        file_content: bytes,
        filename: str,
        project_name: Optional[str] = None,
        description: Optional[str] = None,
        owner_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """上传并解析Godot项目"""
        if not filename.endswith('.zip'):
            raise AppException(
                ErrorCode.VALIDATION_ERROR,
                detail="只支持.zip格式的项目文件"
            )
        
        if len(file_content) > MAX_FILE_SIZE:
            raise AppException(
                ErrorCode.VALIDATION_ERROR,
                detail=f"文件大小超过限制（最大{MAX_FILE_SIZE // 1024 // 1024}MB）"
            )
        
        project_id = str(uuid.uuid4())
        project_dir = self.upload_dir / project_id
        project_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            zip_path = project_dir / filename
            with open(zip_path, 'wb') as f:
                f.write(file_content)
            
            extract_dir = project_dir / "project"
            extract_dir.mkdir(exist_ok=True)
            
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                # Zip Slip protection: validate all extraction paths
                for member in zip_ref.namelist():
                    member_path = os.path.realpath(os.path.join(extract_dir, member))
                    if not member_path.startswith(os.path.realpath(str(extract_dir))):
                        raise AppException(
                            ErrorCode.VALIDATION_ERROR,
                            detail=f"ZIP文件包含非法路径: {member}"
                        )
                # Limit total extracted file count
                total_files = sum(1 for info in zip_ref.infolist() if not info.is_dir())
                if total_files > 1000:
                    raise AppException(
                        ErrorCode.VALIDATION_ERROR,
                        detail="ZIP文件包含过多文件（最大1000个）"
                    )
                # Limit total extracted size (zip bomb protection)
                total_size = sum(info.file_size for info in zip_ref.infolist())
                if total_size > 2 * 1024 * 1024 * 1024:  # 2GB
                    raise AppException(
                        ErrorCode.VALIDATION_ERROR,
                        detail="ZIP文件解压后大小超过限制（最大2GB）"
                    )
                zip_ref.extractall(extract_dir)
            
            root_dir = self._find_godot_root(extract_dir)
            
            if not root_dir:
                raise AppException(
                    ErrorCode.VALIDATION_ERROR,
                    detail="未找到有效的Godot项目结构（缺少project.godot文件）"
                )
            
            project_data = await self._parse_project(root_dir)
            
            if not project_name:
                project_name = self._extract_project_name(root_dir)
            
            db_project = GodotProject(
                id=project_id,
                name=project_name,
                description=description,
                engine_version=project_data.get('engine_version'),
                project_path=str(root_dir),
                file_count=project_data['file_count'],
                scene_count=len(project_data['scenes']),
                script_count=len(project_data['scripts']),
                resource_count=len(project_data['resources']),
                project_data=project_data,
                owner_id=owner_id
            )
            db.add(db_project)
            
            for scene_data in project_data['scenes']:
                db_scene = GodotScene(
                    id=str(uuid.uuid4()),
                    project_id=project_id,
                    file_path=scene_data['file_path'],
                    scene_name=scene_data['scene_name'],
                    root_node_type=scene_data.get('root_node_type'),
                    node_count=scene_data.get('node_count', 0),
                    scene_data=scene_data
                )
                db.add(db_scene)
            
            for script_data in project_data['scripts']:
                db_script = GodotScript(
                    id=str(uuid.uuid4()),
                    project_id=project_id,
                    file_path=script_data['file_path'],
                    script_name=script_data['script_name'],
                    class_name=script_data.get('class_name'),
                    extends=script_data.get('extends'),
                    function_count=script_data.get('function_count', 0),
                    variable_count=script_data.get('variable_count', 0),
                    signal_count=script_data.get('signal_count', 0),
                    script_data=script_data
                )
                db.add(db_script)
            
            await db.commit()
            
            self._project_cache[project_id] = project_data
            
            return {
                'project_id': project_id,
                'name': project_name,
                'engine_version': project_data.get('engine_version'),
                'file_count': project_data['file_count'],
                'scene_count': len(project_data['scenes']),
                'script_count': len(project_data['scripts']),
                'resource_count': len(project_data['resources']),
                'structure': project_data.get('structure', {})
            }
            
        except zipfile.BadZipFile:
            raise AppException(
                ErrorCode.VALIDATION_ERROR,
                detail="无效的ZIP文件"
            )
        except AppException:
            raise
        except Exception as e:
            logger.error(f"项目上传失败: {e}", exc_info=True)
            raise AppException(
                ErrorCode.INTERNAL_ERROR,
                detail=f"项目上传失败: {str(e)}"
            )
    
    def _find_godot_root(self, search_dir: Path) -> Optional[Path]:
        """查找Godot项目根目录"""
        for root, dirs, files in os.walk(search_dir):
            if 'project.godot' in files:
                return Path(root)
        
        for root, dirs, files in os.walk(search_dir):
            for file in files:
                if file.endswith('.tscn') or file.endswith('.gd'):
                    return Path(root)
        
        return None
    
    def _extract_project_name(self, root_dir: Path) -> str:
        """从project.godot提取项目名称"""
        config_path = root_dir / "project.godot"
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip().startswith('config/name='):
                            name = line.split('=', 1)[1].strip()
                            return name.strip('"')
            except Exception:
                pass
        
        return root_dir.name
    
    async def _parse_project(self, root_dir: Path) -> Dict[str, Any]:
        """解析Godot项目"""
        project_data = {
            'root_dir': str(root_dir),
            'engine_version': None,
            'file_count': 0,
            'scenes': [],
            'scripts': [],
            'resources': [],
            'structure': {},
            'config': {}
        }
        
        config_path = root_dir / "project.godot"
        if config_path.exists():
            project_data['config'] = self._parse_project_config(config_path)
            project_data['engine_version'] = project_data['config'].get('version', '4.x')
        
        for root, dirs, files in os.walk(root_dir):
            for file in files:
                file_path = Path(root) / file
                rel_path = file_path.relative_to(root_dir)
                ext = file_path.suffix.lower()
                
                project_data['file_count'] += 1
                
                if ext == '.tscn':
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                        scene = tscn_parser.parse(str(rel_path), content)
                        scene_tree = tscn_parser.extract_scene_tree(scene)
                        project_data['scenes'].append({
                            'file_path': str(rel_path),
                            'scene_name': scene.scene_name,
                            'root_node_type': scene.root_node.type if scene.root_node else None,
                            'node_count': scene.node_count,
                            'tree': scene_tree,
                            'scripts': scene.script_references,
                            'resources': scene.resources
                        })
                    except Exception as e:
                        logger.warning(f"解析场景文件失败 {file_path}: {e}")
                
                elif ext == '.gd':
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                        script = gd_parser.parse(str(rel_path), content)
                        summary = gd_parser.extract_class_summary(script)
                        project_data['scripts'].append({
                            'file_path': str(rel_path),
                            'script_name': script.script_name,
                            'class_name': script.class_info.class_name,
                            'extends': script.class_info.extends,
                            'function_count': len(script.class_info.functions),
                            'variable_count': len(script.class_info.variables),
                            'signal_count': len(script.class_info.signals),
                            'summary': summary,
                            'functions': [
                                {
                                    'name': f.name,
                                    'parameters': f.parameters,
                                    'return_type': f.return_type,
                                    'is_virtual': f.is_virtual
                                }
                                for f in script.class_info.functions
                            ],
                            'signals': [s.name for s in script.class_info.signals],
                            'node_references': gd_parser.get_node_references(script)
                        })
                    except Exception as e:
                        logger.warning(f"解析脚本文件失败 {file_path}: {e}")
                
                elif ext in {'.tres', '.res', '.import', '.gdshader'}:
                    project_data['resources'].append({
                        'file_path': str(rel_path),
                        'type': ext[1:],
                        'size': file_path.stat().st_size
                    })
        
        project_data['structure'] = self._build_file_tree(root_dir)
        
        return project_data
    
    def _parse_project_config(self, config_path: Path) -> Dict[str, Any]:
        """解析project.godot配置"""
        config = {}
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                current_section = None
                for line in f:
                    line = line.strip()
                    if line.startswith('[') and line.endswith(']'):
                        current_section = line[1:-1]
                        config[current_section] = {}
                    elif '=' in line and current_section:
                        key, value = line.split('=', 1)
                        config[current_section][key.strip()] = value.strip().strip('"')
                    elif line.startswith('config/version='):
                        config['version'] = line.split('=', 1)[1].strip().strip('"')
        except Exception as e:
            logger.warning(f"解析project.godot失败: {e}")
        
        return config
    
    def _build_file_tree(self, root_dir: Path) -> Dict[str, Any]:
        """构建文件树结构"""
        def build_node(path: Path, depth: int = 0) -> Dict[str, Any]:
            if depth > 10:
                return {}
            
            node = {
                'name': path.name,
                'type': 'directory' if path.is_dir() else 'file',
                'path': str(path.relative_to(root_dir))
            }
            
            if path.is_dir():
                children = []
                try:
                    for child in sorted(path.iterdir()):
                        if child.name.startswith('.'):
                            continue
                        child_node = build_node(child, depth + 1)
                        if child_node:
                            children.append(child_node)
                except PermissionError:
                    pass
                node['children'] = children
            else:
                node['size'] = path.stat().st_size
                node['extension'] = path.suffix.lower()
            
            return node
        
        return build_node(root_dir)
    
    async def get_project(self, db: AsyncSession, project_id: str) -> Dict[str, Any]:
        """获取项目信息"""
        result = await db.execute(
            select(GodotProject).where(GodotProject.id == project_id)
        )
        project = result.scalar_one_or_none()
        
        if not project:
            raise AppException(
                ErrorCode.NOT_FOUND,
                detail=f"项目 {project_id} 不存在"
            )
        
        return {
            'project_id': project.id,
            'name': project.name,
            'description': project.description,
            'engine_version': project.engine_version,
            'file_count': project.file_count,
            'scene_count': project.scene_count,
            'script_count': project.script_count,
            'resource_count': project.resource_count,
            'owner_id': project.owner_id,
            'created_at': project.created_at.isoformat(),
            'updated_at': project.updated_at.isoformat()
        }
    
    async def list_projects(self, db: AsyncSession, owner_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """列出项目（可按 owner_id 过滤）"""
        query = select(GodotProject)
        if owner_id:
            query = query.where(GodotProject.owner_id == owner_id)
        result = await db.execute(query)
        projects = result.scalars().all()
        
        return [
            {
                'project_id': p.id,
                'name': p.name,
                'engine_version': p.engine_version,
                'file_count': p.file_count,
                'scene_count': p.scene_count,
                'script_count': p.script_count,
                'created_at': p.created_at.isoformat()
            }
            for p in projects
        ]
    
    async def delete_project(self, db: AsyncSession, project_id: str) -> None:
        """删除项目"""
        result = await db.execute(
            select(GodotProject).where(GodotProject.id == project_id)
        )
        project = result.scalar_one_or_none()
        
        if not project:
            raise AppException(
                ErrorCode.NOT_FOUND,
                detail=f"项目 {project_id} 不存在"
            )
        
        project_dir = self.upload_dir / project_id
        if project_dir.exists():
            shutil.rmtree(project_dir)
        
        await db.execute(
            select(GodotScene).where(GodotScene.project_id == project_id)
        )
        await db.execute(
            select(GodotScript).where(GodotScript.project_id == project_id)
        )
        
        await db.delete(project)
        await db.commit()
        
        self._project_cache.pop(project_id, None)
    
    async def get_project_scenes(self, db: AsyncSession, project_id: str) -> List[Dict[str, Any]]:
        """获取项目场景列表"""
        result = await db.execute(
            select(GodotScene).where(GodotScene.project_id == project_id)
        )
        scenes = result.scalars().all()
        
        return [
            {
                'id': s.id,
                'file_path': s.file_path,
                'scene_name': s.scene_name,
                'root_node_type': s.root_node_type,
                'node_count': s.node_count
            }
            for s in scenes
        ]
    
    async def get_project_scripts(self, db: AsyncSession, project_id: str) -> List[Dict[str, Any]]:
        """获取项目脚本列表"""
        result = await db.execute(
            select(GodotScript).where(GodotScript.project_id == project_id)
        )
        scripts = result.scalars().all()
        
        return [
            {
                'id': s.id,
                'file_path': s.file_path,
                'script_name': s.script_name,
                'class_name': s.class_name,
                'extends': s.extends,
                'function_count': s.function_count,
                'variable_count': s.variable_count,
                'signal_count': s.signal_count
            }
            for s in scripts
        ]
    
    async def search_in_project(
        self,
        db: AsyncSession,
        project_id: str,
        query: str,
        search_type: str = 'all'
    ) -> Dict[str, Any]:
        """在项目中搜索"""
        results = {
            'scenes': [],
            'scripts': [],
            'files': []
        }
        
        if search_type in ['all', 'scenes']:
            scene_result = await db.execute(
                select(GodotScene).where(
                    GodotScene.project_id == project_id,
                    GodotScene.scene_name.ilike(f'%{query}%')
                )
            )
            scenes = scene_result.scalars().all()
            results['scenes'] = [
                {'id': s.id, 'file_path': s.file_path, 'scene_name': s.scene_name}
                for s in scenes
            ]
        
        if search_type in ['all', 'scripts']:
            script_result = await db.execute(
                select(GodotScript).where(
                    GodotScript.project_id == project_id,
                    GodotScript.script_name.ilike(f'%{query}%')
                )
            )
            scripts = script_result.scalars().all()
            results['scripts'] = [
                {'id': s.id, 'file_path': s.file_path, 'script_name': s.script_name}
                for s in scripts
            ]
        
        return results
    
    async def get_project_context_for_question(
        self,
        db: AsyncSession,
        project_id: str,
        question: str
    ) -> str:
        """获取项目上下文用于问答"""
        project_info = await self.get_project(db, project_id)
        
        scenes = await self.get_project_scenes(db, project_id)
        scripts = await self.get_project_scripts(db, project_id)
        
        # 获取完整脚本数据（含代码摘要）
        script_result = await db.execute(
            select(GodotScript).where(GodotScript.project_id == project_id)
        )
        full_scripts = script_result.scalars().all()
        
        context_parts = [
            f"## 项目概况",
            f"- 项目名称: {project_info['name']}",
            f"- 引擎版本: {project_info.get('engine_version', '未知')}",
            f"- 文件总数: {project_info['file_count']}",
            f"- 场景数量: {project_info['scene_count']}",
            f"- 脚本数量: {project_info['script_count']}",
            f"- 资源数量: {project_info['resource_count']}"
        ]
        
        if scenes:
            context_parts.append(f"\n## 场景列表 ({len(scenes)}个):")
            for scene in scenes[:20]:
                context_parts.append(f"- {scene['scene_name']} ({scene['file_path']}): {scene['node_count']}个节点, 根节点: {scene.get('root_node_type', '未知')}")
        
        if full_scripts:
            context_parts.append(f"\n## 脚本列表 ({len(full_scripts)}个):")
            for script in full_scripts:
                info = f"- {script.script_name} ({script.file_path}): "
                info += f"继承 {script.extends or 'Node'}, "
                info += f"{script.function_count}个函数, "
                info += f"{script.variable_count}个变量, "
                info += f"{script.signal_count}个信号"
                # 附加脚本摘要数据
                if script.script_data:
                    sd = script.script_data
                    if sd.get('functions'):
                        func_names = [f['name'] for f in sd['functions'][:10]]
                        info += f"\n  函数: {', '.join(func_names)}"
                    if sd.get('signals'):
                        info += f"\n  信号: {', '.join(sd['signals'][:5])}"
                    if sd.get('node_references'):
                        info += f"\n  节点引用: {', '.join(sd['node_references'][:8])}"
                context_parts.append(info)
        
        # 根据问题关键词匹配相关场景/脚本内容
        question_lower = question.lower()
        relevant_scripts = []
        for script in full_scripts:
            if script.script_data and script.script_data.get('summary'):
                name_lower = script.script_name.lower()
                summary = script.script_data.get('summary', '')
                # 确保 summary 是字符串类型
                if not isinstance(summary, str):
                    summary = str(summary)
                # 检查脚本名或摘要是否与问题相关
                if any(kw in name_lower or kw in summary.lower() for kw in question_lower.split()):
                    relevant_scripts.append(script)
        
        if relevant_scripts:
            context_parts.append(f"\n## 与问题相关的脚本详情:")
            for script in relevant_scripts[:5]:
                sd = script.script_data or {}
                context_parts.append(f"\n### {script.script_name} ({script.file_path})")
                if sd.get('summary'):
                    context_parts.append(f"摘要: {sd['summary']}")
                if sd.get('functions'):
                    for func in sd['functions']:
                        params = func.get('parameters', '')
                        ret = func.get('return_type', '')
                        context_parts.append(f"- func {func['name']}({params}) -> {ret}")
                if sd.get('node_references'):
                    context_parts.append(f"节点引用: {', '.join(sd['node_references'][:10])}")

        # 补充其他脚本的摘要信息
        other_scripts = [s for s in full_scripts if s.id not in [x.id for x in relevant_scripts]]
        if other_scripts:
            context_parts.append(f"\n## 其他脚本概览:")
            for script in other_scripts[:10]:
                sd = script.script_data or {}
                summary = sd.get('summary', '')
                if summary and isinstance(summary, str):
                    context_parts.append(f"- {script.script_name}: {summary[:200]}")
        
        return '\n'.join(context_parts)


project_service = ProjectService()
