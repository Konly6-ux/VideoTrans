# -*- coding: utf-8 -*-
"""
Mimi定制版 - 编码兼容exe打包脚本
解决Windows GBK编码问题，保留所有表情符号
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_pyinstaller():
    """检查PyInstaller是否安装"""
    try:
        import PyInstaller
        print("✅ PyInstaller已安装")
        return True
    except ImportError:
        print("❌ PyInstaller未安装")
        return False

def install_pyinstaller():
    """安装PyInstaller"""
    print("📦 正在安装PyInstaller...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✅ PyInstaller安装成功")
        return True
    except subprocess.CalledProcessError:
        print("❌ PyInstaller安装失败")
        return False

def create_spec_file():
    """创建PyInstaller spec文件"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

# 编码兼容性设置
import sys
import os

# 强制设置UTF-8编码
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PYTHONUTF8'] = '1'

block_cipher = None

a = Analysis(
    ['sp_encoded.py'],  # 使用编码兼容的启动文件
    pathex=[],
    binaries=[],
    datas=[
        ('videotrans', 'videotrans'),  # 包含videotrans目录
        ('models', 'models'),  # 包含models目录
        ('ffmpeg', 'ffmpeg'),  # 包含ffmpeg目录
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
        'azure.cognitiveservices.speech',
        'openai',
        'google.cloud.speech',
        'google.cloud.translate',
        'google.cloud.texttospeech',
        'boto3',
        'pandas',
        'matplotlib',
        'seaborn',
        'scipy',
        'scikit-learn',
        'librosa',
        'moviepy',
        'ffmpeg-python',
        'youtube_dl',
        'yt_dlp',
        'websockets',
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
        'requests.adapters',
        'requests.auth',
        'requests.cookies',
        'requests.models',
        'requests.sessions',
        'requests.structures',
        'requests.utils',
        'requests.packages',
        'requests.packages.urllib3',
        'requests.packages.urllib3.util',
        'requests.packages.urllib3.util.retry',
        'requests.packages.urllib3.util.timeout',
        'requests.packages.urllib3.util.url',
        'requests.packages.urllib3.util.ssl_',
        'requests.packages.urllib3.util.connection',
        'requests.packages.urllib3.util.request',
        'requests.packages.urllib3.util.response',
        'requests.packages.urllib3.util.retry',
        'requests.packages.urllib3.util.timeout',
        'requests.packages.urllib3.util.url',
        'requests.packages.urllib3.util.ssl_',
        'requests.packages.urllib3.util.connection',
        'requests.packages.urllib3.util.request',
        'requests.packages.urllib3.util.response',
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
    console=True,  # 保留控制台以便查看错误信息
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='videotrans/styles/icon.ico',  # 设置图标
)
'''
    
    with open('mimi_encoded.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("✅ 已创建编码兼容的spec文件")

def build_exe():
    """构建exe文件"""
    print("🔨 开始构建exe文件...")
    
    # 检查PyInstaller
    if not check_pyinstaller():
        if not install_pyinstaller():
            return False
    
    # 创建spec文件
    create_spec_file()
    
    # 构建命令
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--clean',  # 清理临时文件
        '--noconfirm',  # 不询问确认
        'mimi_encoded.spec'
    ]
    
    try:
        print("🚀 执行构建命令...")
        result = subprocess.run(cmd, check=True, capture_output=True, text=True, encoding='utf-8')
        print("✅ exe构建成功！")
        print(f"📁 输出目录: dist/")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ exe构建失败: {e}")
        print(f"错误输出: {e.stderr}")
        return False

def create_launcher_bat():
    """创建启动批处理文件"""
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
    
    with open('启动Mimi定制版.bat', 'w', encoding='utf-8') as f:
        f.write(bat_content)
    
    print("✅ 已创建启动批处理文件")

def create_readme():
    """创建说明文件"""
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
    
    with open('使用说明.txt', 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print("✅ 已创建使用说明文件")

def main():
    """主函数"""
    print("🚀 Mimi定制版 - 编码兼容exe打包工具")
    print("=" * 50)
    
    # 检查当前目录
    current_dir = Path.cwd()
    print(f"📁 当前目录: {current_dir}")
    
    # 检查必要文件
    required_files = ['sp.py', 'videotrans']
    for file in required_files:
        if not Path(file).exists():
            print(f"❌ 缺少必要文件: {file}")
            return False
    
    print("✅ 所有必要文件检查通过")
    
    # 构建exe
    if build_exe():
        # 复制文件到dist目录
        dist_dir = Path('dist')
        if dist_dir.exists():
            # 创建启动文件
            create_launcher_bat()
            create_readme()
            
            # 复制启动文件到dist目录
            if Path('启动Mimi定制版.bat').exists():
                shutil.copy('启动Mimi定制版.bat', dist_dir)
            if Path('使用说明.txt').exists():
                shutil.copy('使用说明.txt', dist_dir)
            
            print("\n🎉 打包完成！")
            print("📁 输出文件位置: dist/")
            print("📋 包含文件:")
            print("   - Mimi定制版.exe (主程序)")
            print("   - 启动Mimi定制版.bat (推荐启动方式)")
            print("   - 使用说明.txt (使用说明)")
            print("\n💡 建议使用批处理文件启动以避免编码问题")
        else:
            print("❌ dist目录不存在")
            return False
    else:
        print("❌ 打包失败")
        return False
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if not success:
            print("\n❌ 打包过程中出现错误")
            input("按回车键退出...")
        else:
            print("\n✅ 打包成功完成！")
            input("按回车键退出...")
    except Exception as e:
        print(f"\n❌ 发生未预期的错误: {e}")
        input("按回车键退出...") 