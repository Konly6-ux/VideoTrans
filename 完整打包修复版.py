#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版 - 完整打包修复版
解决编码问题和结构错误
"""

import os
import sys
import subprocess
import shutil
import time
from pathlib import Path

def setup_encoding():
    """设置编码环境"""
    try:
        # 设置环境变量
        os.environ['PYTHONIOENCODING'] = 'utf-8'
        os.environ['PYTHONUTF8'] = '1'
        
        # 修复标准输出编码
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        if hasattr(sys.stderr, 'reconfigure'):
            sys.stderr.reconfigure(encoding='utf-8', errors='replace')
            
        print("✅ 编码环境已设置")
    except Exception as e:
        print(f"⚠️ 编码设置警告: {e}")

def kill_processes():
    """终止相关进程"""
    print("🔍 终止相关进程...")
    processes = ['python.exe', 'pyinstaller.exe', 'Mimi定制版.exe']
    for proc in processes:
        try:
            subprocess.run(['taskkill', '/f', '/im', proc], 
                         capture_output=True, text=True, encoding='utf-8')
            print(f"✅ 已终止 {proc}")
        except:
            pass

def clean_build_files():
    """清理打包文件"""
    print("🧹 清理打包文件...")
    files_to_remove = [
        'build', 'dist', 'Mimi定制版.spec', 'Mimi定制版.pkg',
        '__pycache__', '*.pyc', '*.pyo'
    ]
    
    for item in files_to_remove:
        try:
            if os.path.isfile(item):
                os.remove(item)
                print(f"✅ 已删除 {item}")
            elif os.path.isdir(item):
                shutil.rmtree(item)
                print(f"✅ 已删除 {item}")
        except Exception as e:
            print(f"⚠️ 清理 {item} 时出错: {e}")

def check_environment():
    """检查环境"""
    print("🔍 检查Python环境...")
    try:
        result = subprocess.run([sys.executable, '--version'], 
                              capture_output=True, text=True, encoding='utf-8')
        print(f"✅ {result.stdout.strip()}")
    except Exception as e:
        print(f"❌ Python环境检查失败: {e}")
        return False
    
    print("📦 检查PyInstaller...")
    try:
        result = subprocess.run([sys.executable, '-m', 'PyInstaller', '--version'], 
                              capture_output=True, text=True, encoding='utf-8')
        print(f"✅ PyInstaller版本: {result.stdout.strip()}")
    except Exception as e:
        print(f"❌ PyInstaller检查失败: {e}")
        return False
    
    return True

def create_spec_file():
    """创建优化的spec文件"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['sp.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('videotrans', 'videotrans'),
        ('models', 'models'),
        ('ffmpeg', 'ffmpeg'),
    ],
    hiddenimports=[
        'PySide6.QtCore',
        'PySide6.QtWidgets', 
        'PySide6.QtGui',
        'numpy',
        'cv2',
        'requests',
        'pydub',
        'soundfile',
        'torch',
        'torchaudio',
        'transformers',
        'whisper',
        'faster_whisper',
        'edge_tts',
        'openai',
        'pandas',
        'matplotlib',
        'scipy',
        'librosa',
        'moviepy',
        'aiohttp',
        'asyncio',
        'concurrent.futures',
        'threading',
        'multiprocessing',
        'queue',
        'json',
        'xml',
        'csv',
        'sqlite3',
        'hashlib',
        'base64',
        'urllib',
        'urllib3',
        'ssl',
        'certifi',
        'charset_normalizer',
        'idna',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
'''
    
    with open('Mimi定制版.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    print("✅ 已创建优化的spec文件")

def build_executable():
    """构建可执行文件"""
    print("🚀 开始构建可执行文件...")
    print("这可能需要几分钟时间，请耐心等待...")
    
    try:
        # 使用spec文件构建
        cmd = [sys.executable, '-m', 'PyInstaller', 'Mimi定制版.spec']
        
        # 设置环境变量
        env = os.environ.copy()
        env['PYTHONIOENCODING'] = 'utf-8'
        env['PYTHONUTF8'] = '1'
        
        # 执行构建
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding='utf-8',
            errors='replace',
            env=env,
            bufsize=1,
            universal_newlines=True
        )
        
        # 实时输出构建日志
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if output:
                print(output.strip())
        
        return_code = process.poll()
        
        if return_code == 0:
            print("✅ 构建成功!")
            return True
        else:
            print(f"❌ 构建失败，返回码: {return_code}")
            return False
            
    except Exception as e:
        print(f"❌ 构建过程中出现错误: {e}")
        return False

def verify_build():
    """验证构建结果"""
    print("🔍 验证构建结果...")
    
    exe_path = Path('dist/Mimi定制版.exe')
    if exe_path.exists():
        size = exe_path.stat().st_size
        print(f"✅ 可执行文件已生成: {exe_path}")
        print(f"📦 文件大小: {size / (1024*1024):.1f} MB")
        return True
    else:
        print("❌ 可执行文件未找到")
        return False

def create_launcher():
    """创建启动批处理文件"""
    launcher_content = '''@echo off
chcp 65001 >nul
title Mimi定制版视频翻译程序

echo ========================================
echo   Mimi定制版视频翻译程序
echo ========================================
echo.

REM 检查可执行文件是否存在
if not exist "Mimi定制版.exe" (
    echo ❌ 错误：找不到 Mimi定制版.exe
    echo 请确保程序文件完整
    pause
    exit /b 1
)

echo 🚀 正在启动程序...
echo.

REM 启动程序
"Mimi定制版.exe"

REM 如果程序异常退出，显示错误信息
if errorlevel 1 (
    echo.
    echo ❌ 程序运行出错，错误代码：%errorlevel%
    echo 请检查系统环境和依赖项
    pause
)

echo.
echo 程序已退出
pause
'''
    
    with open('dist/启动Mimi定制版.bat', 'w', encoding='utf-8') as f:
        f.write(launcher_content)
    print("✅ 已创建启动批处理文件")

def create_readme():
    """创建使用说明"""
    readme_content = '''# Mimi定制版视频翻译程序

## 使用说明

### 启动程序
1. 双击 `启动Mimi定制版.bat` 文件
2. 或者直接双击 `Mimi定制版.exe` 文件

### 系统要求
- Windows 10/11 (64位)
- 至少 4GB 内存
- 支持CUDA的显卡（可选，用于GPU加速）

### 功能特性
- 🎬 视频字幕提取和翻译
- 🎵 语音识别和合成
- 🌍 多语言支持
- 🎨 音色克隆功能
- ⚡ GPU加速处理

### 注意事项
- 首次运行可能需要下载模型文件
- 建议在稳定的网络环境下使用
- 如遇问题，请查看程序日志

### 技术支持
如有问题，请查看程序内置的帮助文档或联系技术支持。

---
Mimi定制版 v1.0
'''
    
    with open('dist/使用说明.txt', 'w', encoding='utf-8') as f:
        f.write(readme_content)
    print("✅ 已创建使用说明")

def main():
    """主函数"""
    print("=" * 50)
    print("   Mimi定制版视频翻译程序 - 完整打包修复版")
    print("=" * 50)
    print()
    
    # 设置编码
    setup_encoding()
    
    # 终止进程
    kill_processes()
    
    # 清理文件
    clean_build_files()
    
    # 检查环境
    if not check_environment():
        print("❌ 环境检查失败，请检查Python和PyInstaller安装")
        input("按回车键退出...")
        return
    
    # 创建spec文件
    create_spec_file()
    
    # 构建可执行文件
    if build_executable():
        # 验证构建结果
        if verify_build():
            # 创建启动文件
            create_launcher()
            create_readme()
            
            print()
            print("🎉 打包完成!")
            print("📁 输出目录: dist/")
            print("🚀 启动文件: dist/启动Mimi定制版.bat")
            print("📖 使用说明: dist/使用说明.txt")
            print()
            print("✅ 所有文件已准备就绪，可以开始使用了!")
        else:
            print("❌ 构建验证失败")
    else:
        print("❌ 构建失败")
    
    print()
    input("按回车键退出...")

if __name__ == "__main__":
    main() 