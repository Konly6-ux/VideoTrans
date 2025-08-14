#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
路径逻辑调试脚本
分析整个临时文件生成和合并时的路径逻辑，找出可能导致合并失败的问题
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from videotrans.task.trans_create import TransCreate
from videotrans.configure import config
import logging
from pathlib import Path
import json

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
config.logger = logging.getLogger(__name__)

class PathDebugger:
    """路径调试器，用于分析整个流程中的路径逻辑"""
    
    def __init__(self):
        self.debug_info = {}
        
    def analyze_path_logic(self, cfg):
        """分析配置中的路径逻辑"""
        print("\n🔍 开始分析路径逻辑...")
        
        # 分析关键路径配置
        key_paths = {
            'cache_folder': cfg.get('cache_folder'),
            'target_dir': cfg.get('target_dir'),
            'novoice_mp4': cfg.get('novoice_mp4'),
            'targetdir_mp4': cfg.get('targetdir_mp4'),
            'source_wav': cfg.get('source_wav'),
            'target_wav': cfg.get('target_wav'),
            'target_wav_output': cfg.get('target_wav_output'),
            'source_sub': cfg.get('source_sub'),
            'target_sub': cfg.get('target_sub'),
        }
        
        print("\n📁 关键路径配置:")
        for key, path in key_paths.items():
            if path:
                exists = Path(path).exists() if path else False
                size = Path(path).stat().st_size if exists else 0
                print(f"  {key}: {path}")
                print(f"    存在: {exists}, 大小: {size} 字节")
            else:
                print(f"  {key}: None/空")
        
        # 分析路径依赖关系
        self._analyze_path_dependencies(cfg)
        
        # 分析可能的路径冲突
        self._analyze_path_conflicts(cfg)
        
        # 分析路径生成逻辑
        self._analyze_path_generation_logic(cfg)
        
    def _analyze_path_dependencies(self, cfg):
        """分析路径依赖关系"""
        print("\n🔗 路径依赖关系分析:")
        
        # 检查cache_folder依赖
        if cfg.get('cache_folder'):
            cache_path = Path(cfg['cache_folder'])
            if cache_path.exists():
                print(f"  ✅ cache_folder存在: {cache_path}")
                # 检查cache中的关键文件
                cache_files = ['novoice.mp4', 'target.m4a', 'source.m4a']
                for file_name in cache_files:
                    file_path = cache_path / file_name
                    if file_path.exists():
                        size = file_path.stat().st_size
                        print(f"    📄 {file_name}: {size} 字节")
                    else:
                        print(f"    ❌ {file_name}: 不存在")
            else:
                print(f"  ❌ cache_folder不存在: {cache_path}")
        
        # 检查target_dir依赖
        if cfg.get('target_dir'):
            target_path = Path(cfg['target_dir'])
            if target_path.exists():
                print(f"  ✅ target_dir存在: {target_path}")
                # 检查target中的关键文件
                target_files = ['*.srt', '*.m4a', '*.mp4']
                for pattern in target_files:
                    files = list(target_path.glob(pattern))
                    if files:
                        print(f"    📄 {pattern}: 找到 {len(files)} 个文件")
                        for file in files[:3]:  # 只显示前3个
                            size = file.stat().st_size
                            print(f"      - {file.name}: {size} 字节")
                    else:
                        print(f"    ❌ {pattern}: 未找到文件")
            else:
                print(f"  ❌ target_dir不存在: {target_path}")
    
    def _analyze_path_conflicts(self, cfg):
        """分析可能的路径冲突"""
        print("\n⚠️ 路径冲突分析:")
        
        # 检查路径重叠
        paths_to_check = [
            cfg.get('cache_folder'),
            cfg.get('target_dir'),
            cfg.get('novoice_mp4'),
            cfg.get('targetdir_mp4')
        ]
        
        # 过滤掉None值
        paths_to_check = [p for p in paths_to_check if p]
        
        # 检查是否有路径包含关系
        for i, path1 in enumerate(paths_to_check):
            for j, path2 in enumerate(paths_to_check[i+1:], i+1):
                if path1 and path2:
                    path1_obj = Path(path1)
                    path2_obj = Path(path2)
                    
                    # 检查是否一个路径是另一个的子路径
                    try:
                        if path1_obj.resolve() in path2_obj.resolve().parents:
                            print(f"  ⚠️ 路径包含关系: {path1} 包含在 {path2} 中")
                        elif path2_obj.resolve() in path1_obj.resolve().parents:
                            print(f"  ⚠️ 路径包含关系: {path2} 包含在 {path1} 中")
                    except Exception as e:
                        print(f"  ❌ 路径解析错误: {e}")
        
        # 检查绝对路径vs相对路径
        print("\n  📍 路径类型分析:")
        for path in paths_to_check:
            if path:
                path_obj = Path(path)
                if path_obj.is_absolute():
                    print(f"    {path}: 绝对路径")
                else:
                    print(f"    {path}: 相对路径")
    
    def _analyze_path_generation_logic(self, cfg):
        """分析路径生成逻辑"""
        print("\n🔧 路径生成逻辑分析:")
        
        # 分析cache_folder生成逻辑
        if 'cache_folder' in cfg:
            cache_folder = cfg['cache_folder']
            if cache_folder and isinstance(cache_folder, str):
                if '{self.uuid}' in cache_folder:
                    print(f"  📝 cache_folder使用模板: {cache_folder}")
                    print(f"    实际值: {cache_folder}")
                elif cache_folder.startswith(config.TEMP_DIR):
                    print(f"  📝 cache_folder基于TEMP_DIR: {cache_folder}")
                    print(f"    TEMP_DIR: {config.TEMP_DIR}")
                else:
                    print(f"  📝 cache_folder直接设置: {cache_folder}")
        
        # 分析target_dir生成逻辑
        if 'target_dir' in cfg:
            target_dir = cfg['target_dir']
            if target_dir and isinstance(target_dir, str):
                if target_dir.startswith('output/'):
                    print(f"  📝 target_dir基于output目录: {target_dir}")
                else:
                    print(f"  📝 target_dir直接设置: {target_dir}")
        
        # 分析novoice_mp4生成逻辑
        if 'novoice_mp4' in cfg:
            novoice_mp4 = cfg['novoice_mp4']
            if novoice_mp4 and isinstance(novoice_mp4, str):
                if novoice_mp4.startswith(cfg.get('cache_folder', '')):
                    print(f"  📝 novoice_mp4基于cache_folder: {novoice_mp4}")
                else:
                    print(f"  📝 novoice_mp4独立设置: {novoice_mp4}")
        
        # 分析target_wav生成逻辑
        if 'target_wav' in cfg:
            target_wav = cfg['target_wav']
            if target_wav and isinstance(target_wav, str):
                if target_wav.startswith(cfg.get('cache_folder', '')):
                    print(f"  📝 target_wav基于cache_folder: {target_wav}")
                else:
                    print(f"  📝 target_wav独立设置: {target_wav}")

def create_mock_config():
    """创建模拟配置用于测试"""
    return {
        'name': 'test.mp4',
        'basename': 'test.mp4',
        'noextname': 'test',
        'ext': 'mp4',
        'dirname': r'C:\test',
        'target_dir': 'output/test',
        'cache_folder': 'cache/test',
        'novoice_mp4': 'cache/test/novoice.mp4',
        'source_wav': 'cache/test/source.wav',
        'target_wav': 'cache/test/target.m4a',
        'target_wav_output': 'output/test/target.m4a',
        'targetdir_mp4': 'output/test/test.mp4',
        'subtitle_type': 0,
        'voice_role': 'No',
        'app_mode': 'subtitle_based',
        'use_external_srt': True,
        'target_language_code': 'ja',
        'user_output_dir': r'C:\Users\Administrator\Desktop',
        'uuid': 'test_uuid_12345'
    }

def analyze_runtime_paths():
    """分析运行时实际路径状态"""
    print("\n🔍 分析运行时实际路径状态...")
    
    # 检查实际的缓存和输出目录
    actual_paths = [
        'cache',
        'output', 
        'temp_files',
        'temp_build',
        'temp_update'
    ]
    
    print("\n📁 实际目录状态:")
    for path_name in actual_paths:
        path_obj = Path(path_name)
        if path_obj.exists():
            print(f"  ✅ {path_name}: 存在")
            # 列出子目录
            subdirs = [d for d in path_obj.iterdir() if d.is_dir()]
            if subdirs:
                print(f"    子目录: {len(subdirs)} 个")
                for subdir in subdirs[:5]:  # 只显示前5个
                    print(f"      - {subdir.name}")
                if len(subdirs) > 5:
                    print(f"      ... 还有 {len(subdirs) - 5} 个")
        else:
            print(f"  ❌ {path_name}: 不存在")
    
    # 检查最新的任务目录
    print("\n🔍 检查最新任务目录:")
    for base_path in ['cache', 'output']:
        base_obj = Path(base_path)
        if base_obj.exists():
            # 查找最新的任务目录
            task_dirs = [d for d in base_obj.iterdir() if d.is_dir() and d.name.startswith('task_')]
            if task_dirs:
                # 按修改时间排序
                task_dirs.sort(key=lambda x: x.stat().st_mtime, reverse=True)
                latest_task = task_dirs[0]
                print(f"  📁 {base_path} 最新任务: {latest_task.name}")
                
                # 检查任务目录中的文件
                files = list(latest_task.iterdir())
                if files:
                    print(f"    文件数量: {len(files)}")
                    for file in files[:3]:  # 只显示前3个
                        if file.is_file():
                            size = file.stat().st_size
                            print(f"      📄 {file.name}: {size} 字节")
                        else:
                            print(f"      📁 {file.name}/")
                    if len(files) > 3:
                        print(f"      ... 还有 {len(files) - 3} 个文件")
            else:
                print(f"  ❌ {base_path} 中没有找到任务目录")

def analyze_path_consistency():
    """分析路径一致性"""
    print("\n🔍 分析路径一致性...")
    
    # 检查配置中的路径是否与实际文件系统一致
    print("\n📋 路径一致性检查:")
    
    # 模拟一个典型的任务配置
    typical_config = {
        'cache_folder': 'cache/task_1_test123',
        'target_dir': 'output/task_1_test123',
        'novoice_mp4': 'cache/task_1_test123/novoice.mp4',
        'target_wav': 'cache/task_1_test123/target.m4a',
        'target_wav_output': 'output/task_1_test123/target.m4a',
        'targetdir_mp4': 'output/task_1_test123/test.mp4'
    }
    
    for key, path in typical_config.items():
        path_obj = Path(path)
        exists = path_obj.exists()
        print(f"  {key}:")
        print(f"    路径: {path}")
        print(f"    存在: {exists}")
        
        if exists:
            if path_obj.is_file():
                size = path_obj.stat().st_size
                print(f"    类型: 文件, 大小: {size} 字节")
            else:
                print(f"    类型: 目录")
                # 列出目录内容
                contents = list(path_obj.iterdir())
                if contents:
                    print(f"    内容: {len(contents)} 个项目")
                    for item in contents[:3]:
                        if item.is_file():
                            size = item.stat().st_size
                            print(f"      📄 {item.name}: {size} 字节")
                        else:
                            print(f"      📁 {item.name}/")
                else:
                    print(f"    内容: 空目录")
        else:
            # 检查父目录是否存在
            parent = path_obj.parent
            if parent.exists():
                print(f"    父目录存在: {parent}")
            else:
                print(f"    父目录不存在: {parent}")

def main():
    """主函数"""
    print("🚀 开始路径逻辑调试...")
    
    # 创建路径调试器
    debugger = PathDebugger()
    
    # 创建模拟配置
    mock_cfg = create_mock_config()
    
    # 分析路径逻辑
    debugger.analyze_path_logic(mock_cfg)
    
    # 分析运行时路径状态
    analyze_runtime_paths()
    
    # 分析路径一致性
    analyze_path_consistency()
    
    print("\n✅ 路径逻辑调试完成")
    
    # 输出建议
    print("\n💡 路径问题诊断建议:")
    print("1. 检查cache和output目录是否存在")
    print("2. 确认任务目录命名规则是否正确")
    print("3. 验证音频文件是否在正确位置生成")
    print("4. 检查路径分隔符是否一致")
    print("5. 确认相对路径vs绝对路径的使用")

if __name__ == "__main__":
    main() 