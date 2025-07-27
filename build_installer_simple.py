#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 简化版安装包构建脚本
仅打包核心功能，减少依赖问题
"""

import os
import sys
import shutil
import subprocess
import json
from pathlib import Path

def create_simple_spec():
    """创建简化的PyInstaller配置文件"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['sp.py'],
    pathex=[],
    binaries=[],
    datas=[
        # 授权验证模块
        ('videotrans/license', 'videotrans/license'),
        # 语言文件
        ('videotrans/language', 'videotrans/language'),
        # 图标文件
        ('icon.ico', '.'),
        ('*.png', '.'),
        # 文档
        ('使用说明.md', '.'),
        ('LICENSE', '.'),
    ],
    hiddenimports=[
        'videotrans.license.license_manager',
        'videotrans.license.license_dialog',
        'requests',
        'cryptography',
        'cryptography.fernet',
        'sqlite3',
        'PySide6.QtCore',
        'PySide6.QtWidgets',
        'PySide6.QtGui',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'tkinter',
        'jupyter',
        'IPython',
        'torch',
        'whisper',
        'cv2',
        'PIL',
    ],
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
    name='VideoTrans',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico',
)
'''
    
    with open('VideoTrans_Simple.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("✅ 简化版PyInstaller配置文件已创建")

def build_simple_executable():
    """构建简化版可执行文件"""
    print("🔍 检查PyInstaller...")
    
    try:
        import PyInstaller
        print("✅ PyInstaller已安装")
    except ImportError:
        print("⚠️ 正在安装PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "PyInstaller"], check=True)
    
    print("🚀 开始构建简化版可执行文件...")
    
    # 清理旧的构建文件
    if os.path.exists('dist'):
        shutil.rmtree('dist')
    if os.path.exists('build'):
        shutil.rmtree('build')
    
    # 使用PyInstaller构建
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean",
        "--noconfirm", 
        "VideoTrans_Simple.spec"
    ]
    
    print(f"执行命令: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ 简化版可执行文件构建成功")
        
        # 检查文件大小
        exe_path = Path('dist/VideoTrans.exe')
        if exe_path.exists():
            size_mb = exe_path.stat().st_size / (1024 * 1024)
            print(f"📦 可执行文件大小: {size_mb:.1f} MB")
            print(f"📁 文件位置: {exe_path.absolute()}")
            return True
        else:
            print("❌ 可执行文件未找到")
            return False
    else:
        print("❌ 构建失败:")
        print("STDOUT:", result.stdout)
        print("STDERR:", result.stderr)
        return False

def create_portable_package():
    """创建便携版发布包"""
    print("📦 创建便携版发布包...")
    
    portable_dir = Path('VideoTrans_Portable')
    if portable_dir.exists():
        shutil.rmtree(portable_dir)
    portable_dir.mkdir()
    
    # 复制可执行文件
    if Path('dist/VideoTrans.exe').exists():
        shutil.copy2('dist/VideoTrans.exe', portable_dir / 'VideoTrans.exe')
    
    # 复制文档
    docs = ['使用说明.md', 'LICENSE', 'icon.ico']
    for doc in docs:
        if os.path.exists(doc):
            shutil.copy2(doc, portable_dir / doc)
    
    # 创建启动脚本
    batch_script = '''@echo off
chcp 65001 > nul
echo 正在启动 VideoTrans...
start "" "VideoTrans.exe"
'''
    
    with open(portable_dir / '启动VideoTrans.bat', 'w', encoding='utf-8') as f:
        f.write(batch_script)
    
    # 创建说明文件
    readme = '''# VideoTrans 便携版

## 使用说明
1. 双击 "VideoTrans.exe" 或 "启动VideoTrans.bat" 运行程序
2. 首次运行需要输入卡密激活
3. 激活后可以离线使用

## 注意事项
- 本版本为简化版，部分高级功能可能需要在线下载组件
- 如需完整功能，请使用完整安装版
- 技术支持：support@videotrans.com

## 版本信息
- 版本：1.0 便携版
- 构建日期：2025-07-28
'''
    
    with open(portable_dir / 'README.txt', 'w', encoding='utf-8') as f:
        f.write(readme)
    
    print(f"✅ 便携版发布包已创建: {portable_dir.absolute()}")
    return True

def main():
    """主构建流程"""
    print("🚀 VideoTrans 简化版构建器")
    print("=" * 50)
    
    # 检查必要文件
    if not os.path.exists('sp.py'):
        print("❌ 找不到主程序文件 sp.py")
        return False
    
    # 步骤1: 创建简化配置文件
    create_simple_spec()
    
    # 步骤2: 构建可执行文件  
    if not build_simple_executable():
        print("⚠️ 完整构建失败，尝试最小化构建...")
        # 可以在这里添加更简化的构建选项
        return False
    
    # 步骤3: 创建便携版包
    create_portable_package()
    
    print("\n🎉 简化版构建完成！")
    print("\n📋 生成的文件:")
    print("1. ✅ 可执行文件: dist/VideoTrans.exe")
    print("2. ✅ 便携版包: VideoTrans_Portable/")
    print("3. 💡 使用说明: VideoTrans_Portable/README.txt")
    
    print("\n🎯 接下来可以:")
    print("- 测试运行 dist/VideoTrans.exe")
    print("- 分发 VideoTrans_Portable 文件夹")
    print("- 压缩成 zip 文件分享给用户")
    
    return True

if __name__ == "__main__":
    main() 