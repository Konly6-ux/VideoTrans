#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Whisper路径修复脚本
解决PyInstaller打包后whisper库资源文件路径问题
"""

import os
import sys
import shutil
from pathlib import Path

def fix_whisper_paths():
    """
    修复whisper库的资源文件路径问题
    """
    try:
        # 获取当前脚本所在目录
        current_dir = Path(__file__).parent.absolute()
        
        # 检查是否是PyInstaller打包的环境
        if getattr(sys, 'frozen', False):
            # PyInstaller打包的环境
            base_path = Path(sys._MEIPASS)
            print(f"检测到PyInstaller环境，基础路径: {base_path}")
        else:
            # 普通Python环境
            base_path = current_dir
            print(f"检测到普通Python环境，基础路径: {base_path}")
        
        # 查找whisper库的位置
        whisper_paths = []
        
        # 1. 检查当前目录下的site-packages
        site_packages_path = base_path / "site-packages" / "whisper"
        if site_packages_path.exists():
            whisper_paths.append(site_packages_path)
            print(f"找到whisper库: {site_packages_path}")
        
        # 2. 检查当前目录下的whisper目录
        local_whisper_path = base_path / "whisper"
        if local_whisper_path.exists():
            whisper_paths.append(local_whisper_path)
            print(f"找到whisper库: {local_whisper_path}")
        
        # 3. 检查Python路径中的whisper
        for path in sys.path:
            path_obj = Path(path)
            if path_obj.exists():
                whisper_in_path = path_obj / "whisper"
                if whisper_in_path.exists():
                    whisper_paths.append(whisper_in_path)
                    print(f"找到whisper库: {whisper_in_path}")
        
        if not whisper_paths:
            print("[ERROR] 未找到whisper库")
            return False
        
        # 修复每个找到的whisper库
        for whisper_path in whisper_paths:
            print(f"\n[CONFIG] 修复whisper库: {whisper_path}")
            
            # 检查assets目录
            assets_path = whisper_path / "assets"
            if not assets_path.exists():
                print(f"  [ERROR] assets目录不存在: {assets_path}")
                continue
            
            # 检查关键文件
            required_files = ["mel_filters.npz", "multilingual.tiktoken", "gpt2.tiktoken"]
            missing_files = []
            
            for file_name in required_files:
                file_path = assets_path / file_name
                if not file_path.exists():
                    missing_files.append(file_name)
                    print(f"  [ERROR] 缺少文件: {file_name}")
                else:
                    print(f"  [OK] 文件存在: {file_name}")
            
            if missing_files:
                print(f"  [WARN] 缺少文件: {missing_files}")
                continue
            
            # 修改whisper库的__init__.py文件来修复路径问题
            init_file = whisper_path / "__init__.py"
            if init_file.exists():
                print(f"  [NOTE] 修复__init__.py文件")
                fix_whisper_init_file(init_file, assets_path)
            
            print(f"  [OK] whisper库修复完成")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 修复过程中出错: {e}")
        return False

def fix_whisper_init_file(init_file_path, assets_path):
    """
    修复whisper库的__init__.py文件，确保资源文件路径正确
    """
    try:
        # 读取原始文件
        with open(init_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否已经修复过
        if "WHISPER_ASSETS_PATH_FIX" in content:
            print("    [WARN] 文件已经修复过，跳过")
            return
        
        # 添加路径修复代码
        fix_code = f'''
# WHISPER_ASSETS_PATH_FIX - 自动修复资源文件路径
import os
import sys
from pathlib import Path

def _get_assets_path():
    """获取whisper资源文件路径"""
    # 如果是PyInstaller打包的环境
    if getattr(sys, 'frozen', False):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).parent.parent
    
    # 尝试多个可能的路径
    possible_paths = [
        base_path / "site-packages" / "whisper" / "assets",
        base_path / "whisper" / "assets",
        Path(__file__).parent / "assets"
    ]
    
    for path in possible_paths:
        if path.exists() and (path / "mel_filters.npz").exists():
            return str(path)
    
    # 如果都找不到，返回默认路径
    return str(Path(__file__).parent / "assets")

# 设置环境变量
os.environ["WHISPER_ASSETS_PATH"] = _get_assets_path()
'''
        
        # 在文件开头插入修复代码
        lines = content.split('\n')
        insert_index = 0
        
        # 找到第一个import语句的位置
        for i, line in enumerate(lines):
            if line.strip().startswith('import ') or line.strip().startswith('from '):
                insert_index = i
                break
        
        # 插入修复代码
        lines.insert(insert_index, fix_code)
        
        # 写回文件
        with open(init_file_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        print(f"    [OK] __init__.py文件修复完成")
        
    except Exception as e:
        print(f"    [ERROR] 修复__init__.py文件失败: {e}")

def create_whisper_patch():
    """
    创建whisper补丁文件
    """
    patch_code = '''
import os
import sys
from pathlib import Path

def patch_whisper_paths():
    """补丁函数：修复whisper库的资源文件路径"""
    try:
        # 获取基础路径
        if getattr(sys, 'frozen', False):
            base_path = Path(sys._MEIPASS)
        else:
            base_path = Path(__file__).parent
        
        # 查找whisper assets目录
        assets_paths = [
            base_path / "site-packages" / "whisper" / "assets",
            base_path / "whisper" / "assets",
            base_path / "dist" / "site-packages" / "whisper" / "assets",
            base_path / "dist" / "whisper" / "assets"
        ]
        
        for assets_path in assets_paths:
            if assets_path.exists() and (assets_path / "mel_filters.npz").exists():
                # 设置环境变量
                os.environ["WHISPER_ASSETS_PATH"] = str(assets_path)
                print(f"[OK] 设置whisper资源路径: {assets_path}")
                return True
        
        print("[ERROR] 未找到whisper资源文件")
        return False
        
    except Exception as e:
        print(f"[ERROR] 补丁函数执行失败: {e}")
        return False

# 自动执行补丁
if __name__ != "__main__":
    patch_whisper_paths()
'''
    
    # 写入补丁文件
    patch_file = Path(__file__).parent / "whisper_patch.py"
    with open(patch_file, 'w', encoding='utf-8') as f:
        f.write(patch_code)
    
    print(f"[OK] 创建whisper补丁文件: {patch_file}")

if __name__ == "__main__":
    print("[CONFIG] 开始修复whisper路径问题...")
    
    # 创建补丁文件
    create_whisper_patch()
    
    # 修复whisper库
    success = fix_whisper_paths()
    
    if success:
        print("\n[OK] whisper路径修复完成！")
    else:
        print("\n[ERROR] whisper路径修复失败！") 