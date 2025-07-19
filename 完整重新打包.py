# -*- coding: utf-8 -*-
"""
Mimi定制版 - 完整重新打包脚本
包含清理和打包功能
"""

import os
import sys
import subprocess
import shutil
import time
from pathlib import Path

def kill_processes():
    """终止相关进程"""
    print("🔍 终止相关进程...")
    processes = ['python.exe', 'pyinstaller.exe']
    for proc in processes:
        try:
            subprocess.run(['taskkill', '/f', '/im', proc], 
                         capture_output=True, check=False)
            print(f"✅ 已终止 {proc}")
        except:
            pass

def clean_build_files():
    """清理打包文件"""
    print("🧹 清理打包文件...")
    
    # 删除目录
    for item in ['dist', 'build']:
        if Path(item).exists():
            try:
                shutil.rmtree(item)
                print(f"✅ 已删除 {item}")
            except Exception as e:
                print(f"⚠️ 删除 {item} 失败: {e}")
    
    # 删除spec文件
    for spec_file in Path('.').glob('*.spec'):
        try:
            spec_file.unlink()
            print(f"✅ 已删除 {spec_file}")
        except Exception as e:
            print(f"⚠️ 删除 {spec_file} 失败: {e}")

def check_environment():
    """检查环境"""
    print("🔍 检查Python环境...")
    try:
        result = subprocess.run([sys.executable, '--version'], 
                              capture_output=True, text=True, check=True)
        print(f"✅ Python版本: {result.stdout.strip()}")
    except Exception as e:
        print(f"❌ Python检查失败: {e}")
        return False
    
    print("📦 检查PyInstaller...")
    try:
        result = subprocess.run([sys.executable, '-m', 'PyInstaller', '--version'], 
                              capture_output=True, text=True, check=True)
        print(f"✅ PyInstaller版本: {result.stdout.strip()}")
    except Exception as e:
        print(f"❌ PyInstaller检查失败: {e}")
        print("正在安装PyInstaller...")
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller'], 
                          check=True)
            print("✅ PyInstaller安装成功")
        except Exception as e:
            print(f"❌ PyInstaller安装失败: {e}")
            return False
    
    return True

def build_exe():
    """构建exe文件"""
    print("🚀 开始打包程序...")
    print("这可能需要几分钟时间，请耐心等待...")
    
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--onefile',
        '--console',
        '--name', 'Mimi定制版',
        '--add-data', 'videotrans;videotrans',
        '--add-data', 'models;models',
        '--add-data', 'ffmpeg;ffmpeg',
        '--hidden-import', 'PySide6.QtCore',
        '--hidden-import', 'PySide6.QtWidgets',
        '--hidden-import', 'PySide6.QtGui',
        '--hidden-import', 'numpy',
        '--hidden-import', 'cv2',
        '--hidden-import', 'requests',
        '--hidden-import', 'pydub',
        '--hidden-import', 'soundfile',
        '--hidden-import', 'torch',
        '--hidden-import', 'torchaudio',
        '--hidden-import', 'transformers',
        '--hidden-import', 'whisper',
        '--hidden-import', 'faster_whisper',
        '--hidden-import', 'edge_tts',
        '--hidden-import', 'openai',
        '--hidden-import', 'pandas',
        '--hidden-import', 'matplotlib',
        '--hidden-import', 'scipy',
        '--hidden-import', 'librosa',
        '--hidden-import', 'moviepy',
        '--hidden-import', 'aiohttp',
        '--hidden-import', 'asyncio',
        '--hidden-import', 'concurrent.futures',
        '--hidden-import', 'threading',
        '--hidden-import', 'multiprocessing',
        '--hidden-import', 'queue',
        '--hidden-import', 'json',
        '--hidden-import', 'xml',
        '--hidden-import', 'csv',
        '--hidden-import', 'sqlite3',
        '--hidden-import', 'hashlib',
        '--hidden-import', 'base64',
        '--hidden-import', 'urllib',
        '--hidden-import', 'urllib3',
        '--hidden-import', 'ssl',
        '--hidden-import', 'certifi',
        '--hidden-import', 'charset_normalizer',
        '--hidden-import', 'idna',
        'sp.py'
    ]
    
    try:
        print("执行打包命令...")
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ 打包成功！")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 打包失败: {e}")
        print(f"错误输出: {e.stderr}")
        return False

def create_launcher_files():
    """创建启动文件"""
    print("📋 创建启动文件...")
    
    # 创建启动批处理文件
    bat_content = '''@echo off
chcp 65001 > nul
title Mimi定制版视频翻译程序
echo 正在启动Mimi定制版...
echo.

REM 设置环境变量
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1

REM 启动程序
"Mimi定制版.exe"

REM 如果程序异常退出，暂停以便查看错误信息
if errorlevel 1 (
    echo.
    echo 程序异常退出，错误代码: %errorlevel%
    pause
)
'''
    
    with open('dist/启动Mimi定制版.bat', 'w', encoding='utf-8') as f:
        f.write(bat_content)
    
    # 创建使用说明
    readme_content = '''# Mimi定制版视频翻译程序

## 使用说明

### 启动方式
1. **推荐方式**: 双击 `启动Mimi定制版.bat` 文件
2. **直接启动**: 双击 `Mimi定制版.exe` 文件

### 注意事项
- 程序需要联网下载模型文件
- 首次运行可能需要较长时间
- 如遇到编码问题，请使用批处理文件启动

### 系统要求
- Windows 10/11 (64位)
- 至少4GB内存
- 支持CUDA的显卡（可选，用于加速）

### 故障排除
1. **编码错误**: 使用批处理文件启动
2. **缺少依赖**: 确保所有文件都在同一目录
3. **模型下载失败**: 检查网络连接

### 技术支持
如有问题，请查看程序日志文件或联系技术支持。
'''
    
    with open('dist/使用说明.txt', 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print("✅ 启动文件创建完成")

def verify_build():
    """验证打包结果"""
    print("🔍 验证打包结果...")
    
    exe_path = Path('dist/Mimi定制版.exe')
    if exe_path.exists():
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print(f"✅ 打包成功！生成文件: {exe_path}")
        print(f"📊 文件大小: {size_mb:.1f} MB")
        
        if size_mb > 100:  # 文件应该大于100MB
            print("✅ 文件大小正常")
            return True
        else:
            print("⚠️ 文件大小异常，可能打包不完整")
            return False
    else:
        print("❌ 未找到目标文件")
        return False

def main():
    print("🚀 Mimi定制版 - 完整重新打包工具")
    print("=" * 50)
    
    # 终止进程
    kill_processes()
    time.sleep(2)
    
    # 清理文件
    clean_build_files()
    
    # 检查环境
    if not check_environment():
        return False
    
    # 构建exe
    if not build_exe():
        return False
    
    # 验证结果
    if not verify_build():
        return False
    
    # 创建启动文件
    create_launcher_files()
    
    print("\n🎉 打包完成！")
    print("📁 输出文件位置: dist/")
    print("📋 包含文件:")
    print("   - Mimi定制版.exe (主程序)")
    print("   - 启动Mimi定制版.bat (推荐启动方式)")
    print("   - 使用说明.txt (使用说明)")
    print("\n💡 建议使用批处理文件启动以避免编码问题")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if not success:
            print("\n❌ 打包过程中出现错误")
        input("按回车键退出...")
    except Exception as e:
        print(f"\n❌ 发生未预期的错误: {e}")
        input("按回车键退出...") 