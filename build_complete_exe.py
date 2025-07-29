#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 完整构建脚本
构建主程序和GUI管理工具的EXE文件
包含所有依赖、资源和图标
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import json

class VideoTransBuilder:
    def __init__(self):
        self.project_root = Path.cwd()
        self.build_dir = self.project_root / "build_output"
        self.dist_dir = self.project_root / "dist"
        
    def clean_build_dirs(self):
        """清理构建目录"""
        print("🧹 清理构建目录...")
        for dir_path in [self.build_dir, self.dist_dir, "build", "__pycache__"]:
            if Path(dir_path).exists():
                shutil.rmtree(dir_path, ignore_errors=True)
                print(f"   [OK] 已清理: {dir_path}")
        
        # 清理spec文件
        for spec_file in self.project_root.glob("*.spec"):
            spec_file.unlink()
            print(f"   [OK] 已清理: {spec_file}")
    
    def install_dependencies(self):
        """安装构建依赖"""
        print("[PACKAGE] 安装构建依赖...")
        dependencies = [
            "PyInstaller>=5.0",
            "pyinstaller-hooks-contrib",
            "pefile",
            "pywin32-ctypes"
        ]
        
        for dep in dependencies:
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", dep], 
                             check=True, capture_output=True)
                print(f"   [OK] 已安装: {dep}")
            except subprocess.CalledProcessError as e:
                print(f"   [WARN] 安装失败: {dep} - {e}")
    
    def create_main_spec(self):
        """创建主程序的spec文件"""
        print("[NOTE] 创建主程序spec文件...")
        
        spec_content = '''# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
import os

block_cipher = None

# 数据文件配置
datas = [
    # 核心配置
    ('mimi_custom', 'mimi_custom'),
    ('videotrans', 'videotrans'),
    
    # 授权系统
    ('deployment', 'deployment'),
    
    # FFmpeg
    ('ffmpeg', 'ffmpeg'),
    
    # 图标和资源
    ('videotrans_icon.ico', '.'),
    ('videotrans_icon.png', '.'),
    ('icon.ico', '.'),
    ('logo_*.png', '.'),
    ('splash_screen.png', '.'),
    
    # 配置文件
    ('*.json', '.'),
    ('*.txt', '.'),
    ('*.md', '.'),
    ('LICENSE', '.'),
]

# 隐藏导入
hiddenimports = [
    # PyQt5/PySide6
    'PySide6', 'PySide6.QtCore', 'PySide6.QtGui', 'PySide6.QtWidgets',
    'PySide6.QtMultimedia', 'PySide6.QtNetwork', 'PySide6.QtOpenGL',
    'PyQt5', 'PyQt5.QtCore', 'PyQt5.QtGui', 'PyQt5.QtWidgets',
    
    # 媒体处理
    'pydub', 'soundfile', 'librosa', 'cv2', 'PIL', 'numpy',
    'moviepy', 'imageio', 'ffmpeg',
    
    # AI和语音
    'torch', 'whisper', 'faster_whisper', 'edge_tts', 'gtts',
    'openai', 'anthropic', 'azure.cognitiveservices.speech',
    
    # 网络和加密
    'requests', 'urllib3', 'aiohttp', 'certifi', 'charset_normalizer',
    'cryptography', 'cryptography.fernet',
    
    # 数据库
    'sqlite3', 'sqlalchemy', 'flask', 'flask_sqlalchemy',
    
    # 系统工具
    'psutil', 'tqdm', 'srt', 'zhconv', 'pkg_resources', 'setuptools',
    'packaging', 'importlib', 'importlib.metadata',
    
    # Windows相关
    'win32api', 'win32con', 'win32file', 'win32process', 'pywintypes',
    'msvcrt', 'winsound',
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
    excludes=['matplotlib', 'tkinter', 'jupyter', 'IPython'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='VideoTrans',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='videotrans_icon.ico',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='VideoTrans',
)
'''
        
        with open("videotrans_main.spec", "w", encoding="utf-8") as f:
            f.write(spec_content)
        print("   [OK] 主程序spec文件创建完成")
    
    def create_admin_spec(self):
        """创建管理工具的spec文件"""
        print("[NOTE] 创建管理工具spec文件...")
        
        spec_content = '''# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
import os

block_cipher = None

# 数据文件配置
datas = [
    # 核心配置
    ('mimi_custom', 'mimi_custom'),
    ('videotrans/license', 'videotrans/license'),
    ('deployment', 'deployment'),
    
    # 图标和资源
    ('admin_tools_icon.ico', '.'),
    ('admin_tools_icon.png', '.'),
    ('icon.ico', '.'),
    
    # 配置文件
    ('*.json', '.'),
    ('*.txt', '.'),
    ('LICENSE', '.'),
]

# 隐藏导入
hiddenimports = [
    # PyQt5/PySide6
    'PySide6', 'PySide6.QtCore', 'PySide6.QtGui', 'PySide6.QtWidgets',
    'PySide6.QtNetwork', 'PyQt5', 'PyQt5.QtCore', 'PyQt5.QtGui', 'PyQt5.QtWidgets',
    
    # 网络和加密
    'requests', 'urllib3', 'certifi', 'charset_normalizer',
    'cryptography', 'cryptography.fernet',
    
    # 数据库和服务器
    'sqlite3', 'sqlalchemy', 'flask', 'flask_sqlalchemy', 'pymysql',
    
    # 系统工具
    'psutil', 'pkg_resources', 'setuptools', 'packaging',
    'importlib', 'importlib.metadata', 'getpass',
    
    # Windows相关
    'win32api', 'win32con', 'pywintypes', 'msvcrt',
]

# 二进制文件
binaries = []

a = Analysis(
    ['admin_tools_gui.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'tkinter', 'jupyter', 'IPython', 'torch', 'whisper'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='VideoTrans_AdminTool',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='admin_tools_icon.ico',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='VideoTrans_AdminTool',
)
'''
        
        with open("admin_tools.spec", "w", encoding="utf-8") as f:
            f.write(spec_content)
        print("   [OK] 管理工具spec文件创建完成")
    
    def build_executable(self, spec_file, name):
        """构建可执行文件"""
        print(f"🔨 构建{name}...")
        print("   ⏳ 这可能需要几分钟时间，请耐心等待...")
        
        try:
            cmd = [sys.executable, '-m', 'PyInstaller', '--clean', '--noconfirm', spec_file]
            result = subprocess.run(cmd, check=True, capture_output=True, text=True, encoding='utf-8')
            print(f"   [OK] {name}构建成功!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"   [ERROR] {name}构建失败: {e}")
            if e.stderr:
                print(f"   错误详情: {e.stderr}")
            return False
    
    def organize_output(self):
        """整理输出文件"""
        print("📁 整理输出文件...")
        
        # 创建最终输出目录
        final_output = self.project_root / "build_output"
        final_output.mkdir(exist_ok=True)
        
        # 移动构建结果
        dist_dir = self.project_root / "dist"
        if dist_dir.exists():
            for item in dist_dir.iterdir():
                if item.is_dir():
                    target = final_output / item.name
                    if target.exists():
                        shutil.rmtree(target)
                    shutil.move(str(item), str(target))
                    print(f"   [OK] 已移动: {item.name} -> build_output/{item.name}")
        
        # 清理临时文件
        for temp_dir in ["build", "dist"]:
            if Path(temp_dir).exists():
                shutil.rmtree(temp_dir, ignore_errors=True)
        
        print("   [OK] 输出文件整理完成")
    
    def create_usage_guide(self):
        """创建使用说明文档"""
        print("📖 创建使用说明文档...")
        
        guide_content = '''# VideoTrans 程序使用说明

## 📁 程序结构

### 主程序 - VideoTrans
- **文件位置**: `build_output/VideoTrans/VideoTrans.exe`
- **功能**: 视频翻译和处理的主要程序
- **使用方法**: 双击运行，进入主界面进行视频处理

### 管理工具 - VideoTrans_AdminTool
- **文件位置**: `build_output/VideoTrans_AdminTool/VideoTrans_AdminTool.exe`
- **功能**: 系统管理、授权管理、卡密管理等
- **登录密码**: `42068654891`
- **使用方法**: 双击运行，输入管理员密码后进入管理界面

## [START] 快速开始

### 1. 运行主程序
1. 进入 `build_output/VideoTrans/` 目录
2. 双击 `VideoTrans.exe` 启动主程序
3. 按照界面提示进行视频处理操作

### 2. 运行管理工具
1. 进入 `build_output/VideoTrans_AdminTool/` 目录
2. 双击 `VideoTrans_AdminTool.exe` 启动管理工具
3. 在登录对话框中输入管理员密码: `42068654891`
4. 登录成功后可进行系统管理操作

## [CONFIG] 管理工具功能

### 系统统计
- 查看系统运行状态
- 监控资源使用情况
- 查看用户活动统计

### 卡密管理
- 查看所有卡密信息
- 管理卡密状态（激活/禁用）
- 查看卡密使用记录

### 卡密生成
- 批量生成新卡密
- 设置卡密有效期
- 配置卡密权限

### 用户管理
- 查看注册用户列表
- 管理用户权限
- 查看用户使用记录

### 系统设置
- 配置系统参数
- 管理授权服务器
- 设置安全策略

## 📋 系统要求

### 最低配置
- **操作系统**: Windows 10/11 (64位)
- **内存**: 4GB RAM
- **存储空间**: 2GB 可用空间
- **网络**: 互联网连接（用于授权验证）

### 推荐配置
- **操作系统**: Windows 11 (64位)
- **内存**: 8GB RAM 或更多
- **存储空间**: 5GB 可用空间
- **显卡**: 支持CUDA的NVIDIA显卡（可选，用于AI加速）

## [TOOLS] 故障排除

### 程序无法启动
1. **检查系统兼容性**: 确保运行在Windows 10/11 64位系统上
2. **管理员权限**: 尝试以管理员身份运行程序
3. **防火墙设置**: 确保防火墙允许程序访问网络
4. **杀毒软件**: 将程序目录添加到杀毒软件白名单

### 管理工具登录失败
1. **密码确认**: 确保输入的密码是 `42068654891`
2. **大小写敏感**: 密码区分大小写，请准确输入
3. **尝试次数**: 连续3次输入错误后程序会退出，请重新启动

### 授权验证失败
1. **网络连接**: 确保设备已连接到互联网
2. **服务器状态**: 检查授权服务器是否正常运行
3. **卡密有效性**: 确认使用的卡密未过期且未被禁用

## 📞 技术支持

如遇到其他问题，请：
1. 查看程序运行日志（logs目录下的文件）
2. 记录错误信息和操作步骤
3. 联系技术支持团队

## [NOTE] 更新说明

程序会自动检查更新，如有新版本会提示用户下载。
建议定期更新以获得最新功能和安全修复。

---

**注意**: 请妥善保管管理员密码，不要泄露给未授权人员。
'''
        
        guide_path = self.project_root / "build_output" / "程序使用说明.md"
        with open(guide_path, "w", encoding="utf-8") as f:
            f.write(guide_content)
        
        print("   [OK] 使用说明文档创建完成")
    
    def run_build(self):
        """执行完整构建流程"""
        print("[START] 开始VideoTrans完整构建流程")
        print("=" * 50)
        
        # 步骤1: 清理构建目录
        self.clean_build_dirs()
        
        # 步骤2: 安装依赖
        self.install_dependencies()
        
        # 步骤3: 创建spec文件
        self.create_main_spec()
        self.create_admin_spec()
        
        # 步骤4: 构建主程序
        if not self.build_executable("videotrans_main.spec", "主程序"):
            print("[ERROR] 主程序构建失败，停止构建")
            return False
        
        # 步骤5: 构建管理工具
        if not self.build_executable("admin_tools.spec", "管理工具"):
            print("[ERROR] 管理工具构建失败，但主程序已完成")
        
        # 步骤6: 整理输出
        self.organize_output()
        
        # 步骤7: 创建使用说明
        self.create_usage_guide()
        
        print("\n" + "=" * 50)
        print("[SUCCESS] VideoTrans构建完成!")
        print("\n📁 构建结果:")
        print("   • 主程序: build_output/VideoTrans/VideoTrans.exe")
        print("   • 管理工具: build_output/VideoTrans_AdminTool/VideoTrans_AdminTool.exe")
        print("   • 使用说明: build_output/程序使用说明.md")
        print("\n🔑 管理员密码: 42068654891")
        print("\n[OK] 所有文件已准备就绪，可以直接使用!")
        
        return True

if __name__ == "__main__":
    builder = VideoTransBuilder()
    builder.run_build()