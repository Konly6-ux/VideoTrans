#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单直接的构建脚本
使用现有环境直接构建，不处理复杂的依赖管理
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def clean_build_dirs():
    """清理构建目录"""
    print("清理构建目录...")
    for dir_name in ['dist', 'build']:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"已清理: {dir_name}")

def create_simple_spec():
    """创建简单的spec文件"""
    print("创建PyInstaller配置文件...")
    
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
import os

block_cipher = None

# 数据文件
datas = [
    ('videotrans', 'videotrans'),
    ('mimi_custom', 'mimi_custom'),
    ('models', 'models'),
    ('ffmpeg', 'ffmpeg'),
    ('*.ico', '.'),
    ('*.png', '.'),
    ('*.txt', '.'),
    ('LICENSE', '.'),
]

# 隐藏导入 - 基本必需的模块
hiddenimports = [
    'PySide6',
    'PySide6.QtCore',
    'PySide6.QtGui', 
    'PySide6.QtWidgets',
    'PySide6.QtMultimedia',
    'pydub',
    'soundfile',
    'librosa',
    'opencv-python',
    'cv2',
    'pillow',
    'PIL',
    'numpy',
    'torch',
    'whisper',
    'faster_whisper',
    'requests',
    'aiohttp',
    'edge_tts',
    'gtts',
    'openai',
    'anthropic',
    'azure.cognitiveservices.speech',
    'google.cloud',
    'psutil',
    'tqdm',
    'srt',
    'zhconv',
    'moviepy',
    'imageio',
    'pkg_resources',
    'setuptools',
    'certifi',
    'urllib3',
    'charset_normalizer',
    'idna',
]

# 二进制文件
binaries = []

a = Analysis(
    ['sp.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'tkinter', 'jupyter'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Mimi定制版',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico' if os.path.exists('icon.ico') else None,
)
'''
    
    with open('simple_build.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("PyInstaller配置文件已创建")

def run_build():
    """执行构建"""
    print("开始PyInstaller构建...")
    
    try:
        result = subprocess.run([
            sys.executable, '-m', 'PyInstaller',
            '--noconfirm',
            '--clean',
            'simple_build.spec'
        ], capture_output=True, text=True, encoding='utf-8')
        
        if result.returncode == 0:
            print("构建成功！")
            
            # 检查输出文件
            dist_dir = Path('dist')
            if dist_dir.exists():
                exe_files = list(dist_dir.glob('*.exe'))
                if exe_files:
                    exe_file = exe_files[0]
                    file_size = exe_file.stat().st_size / (1024 * 1024)
                    print(f"生成的可执行文件: {exe_file.name}")
                    print(f"文件大小: {file_size:.2f} MB")
                    return True
                else:
                    print("未找到可执行文件")
                    return False
        else:
            print("构建失败:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"构建出错: {e}")
        return False

def create_package():
    """创建安装包"""
    print("创建安装包...")
    
    package_dir = Path("Mimi定制版_安装包")
    if package_dir.exists():
        shutil.rmtree(package_dir)
    package_dir.mkdir()
    
    # 复制可执行文件
    exe_files = list(Path('dist').glob('*.exe'))
    if exe_files:
        exe_file = exe_files[0]
        shutil.copy2(exe_file, package_dir / "Mimi定制版.exe")
        print(f"复制可执行文件: {exe_file.name}")
    
    # 复制资源文件
    resource_items = [
        ("models", "models"),
        ("ffmpeg", "ffmpeg"),
        ("LICENSE", "LICENSE.txt"),
    ]
    
    for src, dst in resource_items:
        src_path = Path(src)
        if src_path.exists():
            dst_path = package_dir / dst
            if src_path.is_dir():
                shutil.copytree(src_path, dst_path)
            else:
                shutil.copy2(src_path, dst_path)
            print(f"复制资源: {src}")
    
    # 创建启动脚本
    launcher_script = '''@echo off
title Mimi定制版
echo 正在启动Mimi定制版...
cd /d "%~dp0"
"Mimi定制版.exe"
'''
    
    with open(package_dir / "启动Mimi定制版.bat", "w", encoding="gbk") as f:
        f.write(launcher_script)
    
    # 创建使用说明
    readme_content = '''Mimi定制版 - 使用说明

安装步骤：
1. 解压此文件夹到任意位置
2. 双击"启动Mimi定制版.bat"运行程序

系统要求：
- Windows 10/11 (64位)
- 至少4GB内存

注意事项：
- 首次运行可能需要管理员权限
- 请确保杀毒软件没有误报

技术支持：
- 如遇问题请查看logs目录中的日志文件
'''
    
    with open(package_dir / "使用说明.txt", "w", encoding="utf-8") as f:
        f.write(readme_content)
    
    print(f"安装包创建完成: {package_dir}")
    return True

def main():
    """主函数"""
    print("========================================")
    print("       Mimi定制版 - 简单构建工具")  
    print("========================================")
    
    # 检查主程序文件
    if not os.path.exists('sp.py'):
        print("错误: 未找到sp.py主程序文件")
        return False
    
    # 1. 清理构建目录
    clean_build_dirs()
    
    # 2. 创建spec文件
    create_simple_spec()
    
    # 3. 执行构建
    if run_build():
        # 4. 创建安装包
        if create_package():
            print("\n========================================")
            print("           构建完成！")
            print("========================================")
            print("安装包位置: Mimi定制版_安装包")
            print("请测试运行后再分发给用户")
            return True
        else:
            print("创建安装包失败")
            return False
    else:
        print("构建失败")
        return False

if __name__ == "__main__":
    main() 