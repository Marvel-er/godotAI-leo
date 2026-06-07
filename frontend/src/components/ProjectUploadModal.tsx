'use client';

import React, { useState, useRef, useCallback, useEffect } from 'react';
import JSZip from 'jszip';
import { FolderIcon, UploadIcon, CloseIcon, LoadingIcon, FileIcon, CodeIcon, CubeIcon, DatabaseIcon, TrashIcon, EyeIcon, ChatIcon } from './Icons';
import { uploadProject, listProjects, deleteProject, getProjectScenes, getProjectScripts, GodotProject, ProjectScene, ProjectScript } from '@/lib/projects';

interface ProjectUploadModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSelectProject?: (project: GodotProject) => void;
}

const MAX_FILE_SIZE = 500 * 1024 * 1024; // 500MB

export default function ProjectUploadModal({ isOpen, onClose, onSelectProject }: ProjectUploadModalProps) {
  const [projects, setProjects] = useState<GodotProject[]>([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [scanPhase, setScanPhase] = useState<string>('');
  const [dragOver, setDragOver] = useState(false);
  const [selectedProject, setSelectedProject] = useState<string | null>(null);
  const [projectDetails, setProjectDetails] = useState<any>(null);
  const [showDetails, setShowDetails] = useState(false);
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null);
  const [importMode, setImportMode] = useState<'zip' | 'folder'>('zip');
  const fileInputRef = useRef<HTMLInputElement>(null);
  const folderInputRef = useRef<HTMLInputElement>(null);

  const loadProjects = useCallback(async () => {
    try {
      setLoading(true);
      const data = await listProjects();
      setProjects(data);
    } catch (error) {
      console.error('加载项目列表失败:', error);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (isOpen) {
      loadProjects();
      setSelectedProject(null);
      setProjectDetails(null);
      setShowDetails(false);
    }
  }, [isOpen, loadProjects]);

  useEffect(() => {
    if (toast) {
      const timer = setTimeout(() => setToast(null), 3000);
      return () => clearTimeout(timer);
    }
  }, [toast]);

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragOver(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragOver(false);
  };

  const handleDrop = async (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragOver(false);

    const items = e.dataTransfer.items;
    const files = e.dataTransfer.files;

    // 检查是否拖入了文件夹（webkitGetAsEntry API）
    if (items && items.length > 0) {
      const hasDirectory = Array.from(items).some(item => {
        const entry = item.webkitGetAsEntry?.();
        return entry?.isDirectory;
      });

      if (hasDirectory) {
        await handleFolderDrop(items);
        return;
      }
    }

    // 普通文件处理
    if (files && files.length > 0) {
      const firstFile = files[0];
      if (firstFile.name.endsWith('.zip')) {
        await handleFileUpload(firstFile);
      } else {
        // 可能是文件夹拖入（某些浏览器不支持 webkitGetAsEntry）
        setToast({ message: '请拖拽 .zip 文件或项目文件夹', type: 'error' });
      }
    }
  };

  const handleFolderDrop = async (items: DataTransferItemList) => {
    setUploading(true);
    setUploadProgress(0);
    setScanPhase('正在读取文件夹...');

    try {
      const zip = new JSZip();
      let fileCount = 0;
      let projectName = 'Godot项目';
      let hasGodotProject = false;

      // 递归遍历文件夹
      const processEntry = async (entry: FileSystemEntry, path: string) => {
        if (entry.isFile) {
          const fileEntry = entry as FileSystemFileEntry;
          const file = await new Promise<File>((resolve, reject) => fileEntry.file(resolve, reject));
          const relativePath = path ? `${path}/${file.name}` : file.name;

          // 检查是否是 project.godot
          if (file.name === 'project.godot') {
            hasGodotProject = true;
            // 从路径提取项目名
            const pathParts = path.split('/').filter(Boolean);
            if (pathParts.length > 0) {
              projectName = pathParts[pathParts.length - 1];
            } else {
              projectName = file.name.replace('.godot', '');
            }
          }

          // 排除 .godot 导入缓存目录和 .import 文件
          if (relativePath.startsWith('.godot/') || relativePath.endsWith('.import')) {
            return;
          }

          zip.file(relativePath, file);
          fileCount++;
          setScanPhase(`正在添加文件... (${fileCount}个文件)`);
        } else if (entry.isDirectory) {
          const dirEntry = entry as FileSystemDirectoryEntry;
          const reader = dirEntry.createReader();
          const entries = await new Promise<FileSystemEntry[]>((resolve) => {
            const allEntries: FileSystemEntry[] = [];
            const readBatch = () => {
              reader.readEntries((batch) => {
                if (batch.length === 0) {
                  resolve(allEntries);
                } else {
                  allEntries.push(...batch);
                  readBatch();
                }
              });
            };
            readBatch();
          });

          for (const childEntry of entries) {
            const childPath = path ? `${path}/${entry.name}` : entry.name;
            await processEntry(childEntry, childPath);
          }
        }
      };

      // 处理所有拖入的顶层项
      for (let i = 0; i < items.length; i++) {
        const item = items[i];
        const entry = item.webkitGetAsEntry?.();
        if (entry) {
          await processEntry(entry, '');
        }
      }

      if (fileCount === 0) {
        setToast({ message: '文件夹为空，未找到任何文件', type: 'error' });
        setUploading(false);
        return;
      }

      if (!hasGodotProject) {
        setToast({ message: '未找到 project.godot 文件，请确认这是有效的Godot项目文件夹', type: 'error' });
        setUploading(false);
        return;
      }

      setScanPhase('正在压缩文件夹...');
      setUploadProgress(50);

      // 生成ZIP
      const zipBlob = await zip.generateAsync({
        type: 'blob',
        compression: 'DEFLATE',
        compressionOptions: { level: 6 }
      }, (metadata) => {
        setUploadProgress(50 + metadata.percent * 0.3);
      });

      if (zipBlob.size > MAX_FILE_SIZE) {
        setToast({ message: `压缩后文件大小超过限制（${(zipBlob.size / 1024 / 1024).toFixed(1)}MB > 500MB）`, type: 'error' });
        setUploading(false);
        return;
      }

      // 创建 File 对象并上传
      const zipFile = new File([zipBlob], `${projectName}.zip`, { type: 'application/zip' });
      setScanPhase('正在上传压缩文件...');
      setUploadProgress(85);

      await uploadProject(zipFile, projectName);
      setUploadProgress(100);
      setScanPhase('扫描完成');
      setToast({ message: `项目 "${projectName}" 导入成功（${fileCount}个文件）`, type: 'success' });
      await loadProjects();
    } catch (error) {
      const message = error instanceof Error ? error.message : '文件夹导入失败';
      setToast({ message, type: 'error' });
    } finally {
      setUploading(false);
      setUploadProgress(0);
      setScanPhase('');
    }
  };

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      if (importMode === 'folder') {
        await handleFolderSelect(files);
      } else {
        await handleFileUpload(files[0]);
      }
    }
    // 重置 input 值以支持重复选择同一文件/文件夹
    e.target.value = '';
  };

  const handleFolderSelect = async (files: FileList) => {
    setUploading(true);
    setUploadProgress(0);
    setScanPhase('正在读取文件夹...');

    try {
      const zip = new JSZip();
      let fileCount = 0;
      let projectName = 'Godot项目';
      let hasGodotProject = false;

      // 检测项目根目录名
      const firstFile = files[0];
      if (firstFile.webkitRelativePath) {
        const pathParts = firstFile.webkitRelativePath.split('/');
        if (pathParts.length > 0) {
          projectName = pathParts[0];
        }
      }

      for (let i = 0; i < files.length; i++) {
        const file = files[i];
        // 从 webkitRelativePath 中提取相对路径
        const relativePath = file.webkitRelativePath || file.name;
        const pathParts = relativePath.split('/');
        // 去掉第一级（文件夹名本身），取剩余部分
        const relativeToProject = pathParts.slice(1).join('/');

        if (!relativeToProject) continue;

        // 检查是否是 project.godot
        if (file.name === 'project.godot') {
          hasGodotProject = true;
        }

        // 排除 .godot 导入缓存目录和 .import 文件
        if (relativeToProject.startsWith('.godot/') || relativeToProject.endsWith('.import')) {
          continue;
        }

        zip.file(relativeToProject, file);
        fileCount++;

        if (fileCount % 50 === 0) {
          setScanPhase(`正在添加文件... (${fileCount}个文件)`);
        }
      }

      if (fileCount === 0) {
        setToast({ message: '文件夹为空，未找到任何文件', type: 'error' });
        setUploading(false);
        return;
      }

      if (!hasGodotProject) {
        setToast({ message: '未找到 project.godot 文件，请确认这是有效的Godot项目文件夹', type: 'error' });
        setUploading(false);
        return;
      }

      setScanPhase('正在压缩文件夹...');
      setUploadProgress(50);

      const zipBlob = await zip.generateAsync({
        type: 'blob',
        compression: 'DEFLATE',
        compressionOptions: { level: 6 }
      }, (metadata) => {
        setUploadProgress(50 + metadata.percent * 0.3);
      });

      if (zipBlob.size > MAX_FILE_SIZE) {
        setToast({ message: `压缩后文件大小超过限制（${(zipBlob.size / 1024 / 1024).toFixed(1)}MB > 500MB）`, type: 'error' });
        setUploading(false);
        return;
      }

      const zipFile = new File([zipBlob], `${projectName}.zip`, { type: 'application/zip' });
      setScanPhase('正在上传压缩文件...');
      setUploadProgress(85);

      await uploadProject(zipFile, projectName);
      setUploadProgress(100);
      setScanPhase('扫描完成');
      setToast({ message: `项目 "${projectName}" 导入成功（${fileCount}个文件）`, type: 'success' });
      await loadProjects();
    } catch (error) {
      const message = error instanceof Error ? error.message : '文件夹导入失败';
      setToast({ message, type: 'error' });
    } finally {
      setUploading(false);
      setUploadProgress(0);
      setScanPhase('');
    }
  };

  const handleFileUpload = async (file: File) => {
    if (!file.name.endsWith('.zip')) {
      setToast({ message: '请上传 .zip 格式的Godot项目文件，或使用"选择文件夹"导入', type: 'error' });
      return;
    }

    if (file.size > MAX_FILE_SIZE) {
      setToast({ message: `文件大小超过限制（最大${MAX_FILE_SIZE / 1024 / 1024}MB）`, type: 'error' });
      return;
    }

    setUploading(true);
    setUploadProgress(0);
    setScanPhase('正在上传文件...');

    const progressInterval = setInterval(() => {
      setUploadProgress(prev => {
        if (prev >= 85) return prev;
        return prev + Math.random() * 8;
      });
    }, 300);

    try {
      const projectName = file.name.replace('.zip', '');

      // 模拟阶段显示
      setTimeout(() => setScanPhase('正在解压项目文件...'), 1000);
      setTimeout(() => setScanPhase('正在扫描场景文件...'), 3000);
      setTimeout(() => setScanPhase('正在分析脚本代码...'), 5000);
      setTimeout(() => setScanPhase('正在生成项目摘要...'), 7000);

      const result = await uploadProject(file, projectName);
      setUploadProgress(100);
      setScanPhase('扫描完成');
      setToast({ message: `项目 "${result.project.name}" 上传并扫描成功`, type: 'success' });
      await loadProjects();
    } catch (error) {
      const message = error instanceof Error ? error.message : '上传失败';
      setToast({ message, type: 'error' });
    } finally {
      clearInterval(progressInterval);
      setUploading(false);
      setUploadProgress(0);
      setScanPhase('');
      if (fileInputRef.current) fileInputRef.current.value = '';
      if (folderInputRef.current) folderInputRef.current.value = '';
    }
  };

  const handleDeleteProject = async (projectId: string, projectName: string) => {
    if (!confirm(`确定要删除项目 "${projectName}" 吗？此操作不可撤销。`)) return;
    try {
      await deleteProject(projectId);
      setToast({ message: '项目已删除', type: 'success' });
      if (selectedProject === projectId) {
        setSelectedProject(null);
        setProjectDetails(null);
        setShowDetails(false);
      }
      await loadProjects();
    } catch (error) {
      const message = error instanceof Error ? error.message : '删除失败';
      setToast({ message, type: 'error' });
    }
  };

  const handleViewProject = async (projectId: string) => {
    if (selectedProject === projectId) {
      setSelectedProject(null);
      setShowDetails(false);
      setProjectDetails(null);
      return;
    }
    setSelectedProject(projectId);
    setShowDetails(true);
    try {
      const scenes = await getProjectScenes(projectId);
      const scripts = await getProjectScripts(projectId);
      setProjectDetails({ scenes, scripts });
    } catch (error) {
      setToast({ message: '加载项目详情失败', type: 'error' });
    }
  };

  const handleStartQA = (project: GodotProject) => {
    if (onSelectProject) {
      onSelectProject(project);
    }
    onClose();
  };

  const triggerFileInput = () => {
    if (uploading) return;
    setImportMode('zip');
    fileInputRef.current?.click();
  };

  const triggerFolderInput = () => {
    if (uploading) return;
    setImportMode('folder');
    folderInputRef.current?.click();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50" onClick={onClose}>
      <div className="bg-godot-dark rounded-xl w-full max-w-4xl mx-4 max-h-[85vh] overflow-hidden flex flex-col shadow-2xl" onClick={e => e.stopPropagation()}>
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-700 flex-shrink-0">
          <div className="flex items-center gap-3">
            <FolderIcon className="w-6 h-6 text-godot-blue" />
            <h2 className="text-lg font-semibold text-white">Godot项目管理</h2>
          </div>
          <button onClick={onClose} className="p-1.5 hover:bg-godot-gray rounded-lg transition-colors">
            <CloseIcon className="w-5 h-5 text-gray-400" />
          </button>
        </div>

        <div className="flex-1 min-h-0 flex overflow-hidden">
          <div className={`flex flex-col transition-all duration-300 ${showDetails ? 'w-2/5' : 'w-full'}`}>
            {/* 上传区域 */}
            <div
              className={`m-4 p-8 border-2 border-dashed rounded-xl text-center transition-colors ${
                dragOver ? 'border-godot-blue bg-godot-blue/10' : 'border-gray-600 hover:border-gray-500'
              } ${uploading ? 'pointer-events-none opacity-80' : ''}`}
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
            >
              {/* 隐藏的文件输入：ZIP文件 */}
              <input
                ref={fileInputRef}
                type="file"
                accept=".zip"
                onChange={handleFileSelect}
                className="hidden"
              />
              {/* 隐藏的文件输入：文件夹 */}
              <input
                ref={folderInputRef}
                type="file"
                // @ts-ignore - webkitdirectory 是非标准属性
                webkitdirectory=""
                // @ts-ignore
                directory=""
                multiple
                onChange={handleFileSelect}
                className="hidden"
              />

              <UploadIcon className="w-12 h-12 text-gray-500 mx-auto mb-3" />
              {uploading ? (
                <div>
                  <LoadingIcon className="w-6 h-6 text-godot-blue mx-auto mb-2 animate-spin" />
                  <p className="text-gray-300 mb-1">{scanPhase || '正在上传...'}</p>
                  <div className="w-64 h-2 bg-godot-darker rounded-full mx-auto overflow-hidden mt-3">
                    <div
                      className="h-full bg-gradient-to-r from-godot-blue to-blue-400 rounded-full transition-all duration-500"
                      style={{ width: `${uploadProgress}%` }}
                    />
                  </div>
                  <p className="text-xs text-gray-500 mt-2">{Math.round(uploadProgress)}%</p>
                </div>
              ) : (
                <div>
                  <p className="text-gray-300 mb-1">拖拽Godot项目ZIP文件或文件夹到此处</p>
                  <p className="text-sm text-gray-500 mb-4">或使用下方按钮选择导入方式（最大500MB）</p>
                  <div className="flex items-center justify-center gap-3">
                    <button
                      onClick={(e) => { e.stopPropagation(); triggerFileInput(); }}
                      className="flex items-center gap-2 px-4 py-2 bg-godot-blue hover:bg-blue-600 text-white text-sm rounded-lg transition-colors"
                    >
                      <FileIcon className="w-4 h-4" />
                      选择ZIP文件
                    </button>
                    <button
                      onClick={(e) => { e.stopPropagation(); triggerFolderInput(); }}
                      className="flex items-center gap-2 px-4 py-2 bg-godot-gray hover:bg-godot-light border border-gray-600 text-white text-sm rounded-lg transition-colors"
                    >
                      <FolderIcon className="w-4 h-4" />
                      选择文件夹
                    </button>
                  </div>
                </div>
              )}
            </div>

            {/* 项目列表 */}
            <div className="flex-1 min-h-0 overflow-y-auto px-4 pb-4">
              <div className="text-xs text-gray-500 font-medium mb-2">已上传的项目</div>
              {loading ? (
                <div className="flex items-center justify-center py-8">
                  <LoadingIcon className="w-5 h-5 text-godot-blue animate-spin" />
                </div>
              ) : projects.length === 0 ? (
                <div className="text-center py-8">
                  <p className="text-sm text-gray-500">暂无项目</p>
                  <p className="text-xs text-gray-600 mt-1">上传第一个Godot项目开始体验</p>
                </div>
              ) : (
                <div className="space-y-2">
                  {projects.map(project => (
                    <div
                      key={project.project_id}
                      className={`group flex items-center gap-3 px-3 py-2.5 rounded-lg border transition-colors ${
                        selectedProject === project.project_id
                          ? 'border-godot-blue bg-godot-blue/10'
                          : 'border-gray-700/50 hover:border-gray-600 bg-godot-darker'
                      }`}
                    >
                      <FolderIcon className="w-5 h-5 text-godot-blue flex-shrink-0" />
                      <div className="flex-1 min-w-0 cursor-pointer" onClick={() => handleViewProject(project.project_id)}>
                        <div className="flex items-center gap-2">
                          <span className="text-sm font-medium text-white truncate">{project.name}</span>
                          {project.engine_version && (
                            <span className="px-1.5 py-0.5 text-xs rounded bg-godot-blue/20 text-godot-blue flex-shrink-0">{project.engine_version}</span>
                          )}
                        </div>
                        <div className="flex items-center gap-3 text-xs text-gray-500 mt-0.5">
                          <span>{project.file_count} 文件</span>
                          <span>{project.scene_count} 场景</span>
                          <span>{project.script_count} 脚本</span>
                          <span>{project.resource_count} 资源</span>
                        </div>
                      </div>
                      <div className="flex items-center gap-1 flex-shrink-0">
                        <button
                          onClick={(e) => { e.stopPropagation(); handleStartQA(project); }}
                          className="p-1.5 hover:bg-godot-blue/20 rounded-lg transition-colors"
                          title="开始提问"
                        >
                          <ChatIcon className="w-3.5 h-3.5 text-gray-400 hover:text-godot-blue" />
                        </button>
                        <button
                          onClick={(e) => { e.stopPropagation(); handleDeleteProject(project.project_id, project.name); }}
                          className="p-1.5 hover:bg-red-500/20 rounded-lg transition-colors opacity-0 group-hover:opacity-100"
                          title="删除"
                        >
                          <TrashIcon className="w-3.5 h-3.5 text-gray-400 hover:text-red-400" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* 详情面板 */}
          {showDetails && projectDetails && (
            <div className="w-3/5 border-l border-gray-700 flex flex-col overflow-hidden">
              <div className="px-4 py-3 border-b border-gray-700 flex-shrink-0 flex items-center justify-between">
                <h3 className="text-sm font-medium text-white">项目详情</h3>
                {selectedProject && (
                  <button
                    onClick={() => {
                      const proj = projects.find(p => p.project_id === selectedProject);
                      if (proj) handleStartQA(proj);
                    }}
                    className="flex items-center gap-1.5 px-3 py-1.5 bg-godot-blue hover:bg-blue-600 text-white text-xs rounded-lg transition-colors"
                  >
                    <ChatIcon className="w-3.5 h-3.5" />
                    开始提问
                  </button>
                )}
              </div>
              <div className="flex-1 min-h-0 overflow-y-auto px-4 py-3">
                {projectDetails.scenes && projectDetails.scenes.length > 0 && (
                  <div className="mb-4">
                    <div className="flex items-center gap-2 mb-2">
                      <CubeIcon className="w-4 h-4 text-godot-blue" />
                      <span className="text-xs text-gray-400 font-medium">场景列表 ({projectDetails.scenes.length})</span>
                    </div>
                    <div className="space-y-1">
                      {projectDetails.scenes.map((scene: ProjectScene) => (
                        <div key={scene.id} className="flex items-center gap-2 px-2 py-1.5 bg-godot-darker rounded text-xs">
                          <CubeIcon className="w-3.5 h-3.5 text-blue-400 flex-shrink-0" />
                          <span className="text-gray-300 truncate flex-1" title={scene.file_path}>{scene.scene_name}</span>
                          <span className="text-gray-500 flex-shrink-0">{scene.node_count} 节点</span>
                          <span className="text-gray-600 flex-shrink-0">{scene.root_node_type}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
                {projectDetails.scripts && projectDetails.scripts.length > 0 && (
                  <div>
                    <div className="flex items-center gap-2 mb-2">
                      <CodeIcon className="w-4 h-4 text-godot-blue" />
                      <span className="text-xs text-gray-400 font-medium">脚本列表 ({projectDetails.scripts.length})</span>
                    </div>
                    <div className="space-y-1">
                      {projectDetails.scripts.map((script: ProjectScript) => (
                        <div key={script.id} className="flex items-center gap-2 px-2 py-1.5 bg-godot-darker rounded text-xs">
                          <CodeIcon className="w-3.5 h-3.5 text-green-400 flex-shrink-0" />
                          <span className="text-gray-300 truncate flex-1" title={script.file_path}>{script.script_name}</span>
                          <span className="text-gray-600 flex-shrink-0">{script.function_count} 函数</span>
                          <span className="text-gray-500 flex-shrink-0">{script.extends || 'N/A'}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </div>

      {toast && (
        <div className={`fixed bottom-6 left-1/2 -translate-x-1/2 px-4 py-2.5 rounded-lg text-sm font-medium shadow-lg z-[70] transition-all ${
          toast.type === 'success' ? 'bg-green-600 text-white' : 'bg-red-600 text-white'
        }`}>
          {toast.message}
        </div>
      )}
    </div>
  );
}
