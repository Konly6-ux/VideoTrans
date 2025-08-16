#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版 2.0 完整打包脚本
支持主程序和管理工具的双EXE打包
"""

import os
import sys
import shutil
import subprocess
import time
import json
import zipfile
from pathlib import Path
from datetime import datetime

class MimiPackager:
    """Mimi定制版打包器"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.absolute()
        self.build_dir = self.project_root / "build"
        self.dist_dir = self.project_root / "dist"
        self.temp_dir = self.project_root / "temp_build"
        
        # 程序配置
        self.programs = {
            "main": {
                "name": "Mimi定制版2.0",
                "script": "sp.py",
                "exe_name": "Mimi定制版2.0.exe",
                "icon": "videotrans/styles/icon.ico",
                "description": "Mimi定制版2.0 智能音色克隆系统"
            },
            "admin": {
                "name": "Mimi管理工具2.0",
                "script": "admin_tools_gui.py",
                "exe_name": "Mimi管理工具2.0.exe",
                "icon": "videotrans/styles/icon.ico",
                "description": "Mimi定制版2.0 管理工具"
            }
        }
        
        # 必需文件列表
        self.required_files = [
            "videotrans/",
            "deployment/",
            "models/",
            "ffmpeg/",
            "icon.ico",
            "logo_banner.png",
            "logo_icon.png",
            "logo_large.png",
            "logo_medium.png",
            "logo_small.png",
            "splash_screen.png",
            "version.json",
            "params.json.example",
            "requirements_deployment.txt",
            "LICENSE",
            "README.md"
        ]
        
        # 必需目录列表
        self.required_dirs = [
            "videotrans/styles/",
            "videotrans/language/",
            "videotrans/prompts/",
            "deployment/server/",
            "deployment/client/",
            "deployment/database/"
        ]
        
        self.log_messages = []
    
    def log(self, message: str, level: str = "INFO"):
        """记录日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        icons = {
            "INFO": "ℹ️",
            "SUCCESS": "✅",
            "WARNING": "⚠️",
            "ERROR": "❌",
            "PROGRESS": "🔄"
        }
        icon = icons.get(level, "ℹ️")
        formatted_message = f"[{timestamp}] {icon} {message}"
        print(formatted_message)
        self.log_messages.append(formatted_message)
    
    def check_environment(self):
        """检查打包环境"""
        self.log("检查打包环境...", "INFO")
        
        # 检查Python版本
        python_version = sys.version_info
        if python_version < (3, 8):
            self.log(f"Python版本过低: {python_version.major}.{python_version.minor}，需要3.8+", "ERROR")
            return False
        
        self.log(f"Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}", "SUCCESS")
        
        # 检查PyInstaller
        try:
            import PyInstaller
            self.log(f"PyInstaller版本: {PyInstaller.__version__}", "SUCCESS")
        except ImportError:
            self.log("PyInstaller未安装，正在安装...", "WARNING")
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
                self.log("PyInstaller安装成功", "SUCCESS")
            except subprocess.CalledProcessError:
                self.log("PyInstaller安装失败", "ERROR")
                return False
        
        # 检查必需文件
        missing_files = []
        for file_path in self.required_files:
            if not (self.project_root / file_path).exists():
                missing_files.append(file_path)
        
        if missing_files:
            self.log(f"缺少必需文件: {missing_files}", "WARNING")
        
        # 检查必需目录
        missing_dirs = []
        for dir_path in self.required_dirs:
            if not (self.project_root / dir_path).is_dir():
                missing_dirs.append(dir_path)
        
        if missing_dirs:
            self.log(f"缺少必需目录: {missing_dirs}", "WARNING")
        
        return True
    
    def create_build_directories(self):
        """创建构建目录"""
        self.log("创建构建目录...", "INFO")
        
        for directory in [self.build_dir, self.dist_dir, self.temp_dir]:
            if directory.exists():
                shutil.rmtree(directory)
            directory.mkdir(parents=True, exist_ok=True)
            self.log(f"创建目录: {directory}", "SUCCESS")
    
    def copy_required_files(self):
        """复制必需文件"""
        self.log("复制必需文件...", "INFO")
        
        # 复制主要文件
        for file_path in self.required_files:
            src = self.project_root / file_path
            dst = self.temp_dir / file_path
            
            if src.exists():
                if src.is_file():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)
                    self.log(f"复制文件: {file_path}", "SUCCESS")
                elif src.is_dir():
                    shutil.copytree(src, dst, dirs_exist_ok=True)
                    self.log(f"复制目录: {file_path}", "SUCCESS")
            else:
                self.log(f"文件不存在: {file_path}", "WARNING")
        
        # 复制必需目录
        for dir_path in self.required_dirs:
            src = self.project_root / dir_path
            dst = self.temp_dir / dir_path
            
            if src.exists():
                shutil.copytree(src, dst, dirs_exist_ok=True)
                self.log(f"复制目录: {dir_path}", "SUCCESS")
            else:
                self.log(f"目录不存在: {dir_path}", "WARNING")
        
        # 复制主程序文件
        main_script = self.project_root / "sp.py"
        admin_script = self.project_root / "admin_tools_gui.py"
        
        if main_script.exists():
            shutil.copy2(main_script, self.temp_dir / "sp.py")
            self.log("复制主程序: sp.py", "SUCCESS")
        else:
            self.log("主程序文件不存在: sp.py", "ERROR")
            return False
            
        if admin_script.exists():
            shutil.copy2(admin_script, self.temp_dir / "admin_tools_gui.py")
            self.log("复制管理工具: admin_tools_gui.py", "SUCCESS")
        else:
            self.log("管理工具文件不存在: admin_tools_gui.py", "ERROR")
            return False
        
        return True
    
    def create_spec_file(self, program_key: str):
        """创建PyInstaller spec文件"""
        program = self.programs[program_key]
        
        spec_content = f'''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['{program["script"]}'],
    pathex=[],
    binaries=[],
    datas=[
        ('videotrans/', 'videotrans/'),
        ('deployment/', 'deployment/'),
        ('models/', 'models/'),
        ('ffmpeg/', 'ffmpeg/'),
        ('icon.ico', '.'),
        ('logo_banner.png', '.'),
        ('logo_icon.png', '.'),
        ('logo_large.png', '.'),
        ('logo_medium.png', '.'),
        ('logo_small.png', '.'),
        ('splash_screen.png', '.'),
        ('version.json', '.'),
        ('params.json.example', '.'),
        ('requirements_deployment.txt', '.'),
        ('LICENSE', '.'),
        ('README.md', '.'),
    ],
    hiddenimports=[
        'PySide6',
        'PySide6.QtCore',
        'PySide6.QtGui',
        'PySide6.QtWidgets',
        'videotrans',
        'videotrans.configure',
        'videotrans.gui',
        'videotrans.task',
        'videotrans.tts',
        'videotrans.translator',
        'videotrans.recognition',
        'videotrans.separate',
        'videotrans.util',
        'videotrans.license',
        'videotrans.license.server_manager',
        'videotrans.license.license_manager',
        'videotrans.license.license_dialog',
        'sqlite3',
        'requests',
        'aiohttp',
        'edge_tts',
        'whisper',
        'faster_whisper',
        'numpy',
        'opencv-python',
        'soundfile',
        'pydub',
        'librosa',
        'scipy',
        'scikit-learn',
        'torch',
        'torchaudio',
        'transformers',
        'huggingface_hub',
        'flask',
        'flask_cors',
        'flask_sqlalchemy',
        'werkzeug',
        'jinja2',
        'markupsafe',
        'itsdangerous',
        'click',
        'blinker',
        'certifi',
        'charset_normalizer',
        'idna',
        'urllib3',
        'multiprocessing',
        'threading',
        'queue',
        'asyncio',
        'concurrent.futures',
        'pathlib',
        'typing',
        'dataclasses',
        'enum',
        'json',
        'time',
        'datetime',
        'logging',
        'traceback',
        'inspect',
        'functools',
        'itertools',
        'collections',
        'copy',
        'pickle',
        'base64',
        'hashlib',
        'hmac',
        'ssl',
        'socket',
        'http.client',
        'urllib.request',
        'urllib.parse',
        'urllib.error',
        'email',
        'mimetypes',
        'tempfile',
        'shutil',
        'glob',
        'fnmatch',
        'os',
        'sys',
        'platform',
        'subprocess',
        'signal',
        'atexit',
        'gc',
        'weakref',
        'abc',
        'contextlib',
        'contextvars',
        'asyncio',
        'concurrent.futures',
        'multiprocessing',
        'threading',
        'queue',
        'select',
        'selectors',
        'socket',
        'ssl',
        'http.client',
        'urllib.request',
        'urllib.parse',
        'urllib.error',
        'email',
        'mimetypes',
        'tempfile',
        'shutil',
        'glob',
        'fnmatch',
        'os',
        'sys',
        'platform',
        'subprocess',
        'signal',
        'atexit',
        'gc',
        'weakref',
        'abc',
        'contextlib',
        'contextvars',
    ],
    hookspath=[],
    hooksconfig={{}},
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
    name='{program["exe_name"]}',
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
    icon='{program["icon"]}',
)
'''
        
        spec_file = self.temp_dir / f"{program_key}.spec"
        with open(spec_file, 'w', encoding='utf-8') as f:
            f.write(spec_content)
        
        self.log(f"创建spec文件: {spec_file}", "SUCCESS")
        return spec_file
    
    def build_exe(self, program_key: str):
        """构建EXE文件"""
        program = self.programs[program_key]
        self.log(f"开始构建 {program['name']}...", "PROGRESS")
        
        # 创建spec文件
        spec_file = self.create_spec_file(program_key)
        
        # 切换到临时目录
        original_cwd = os.getcwd()
        os.chdir(self.temp_dir)
        
        try:
            # 运行PyInstaller
            cmd = [
                sys.executable, "-m", "PyInstaller",
                "--clean",
                "--noconfirm",
                str(spec_file)
            ]
            
            self.log(f"执行命令: {' '.join(cmd)}", "INFO")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding='utf-8'
            )
            
            if result.returncode == 0:
                self.log(f"{program['name']} 构建成功", "SUCCESS")
                
                # 移动EXE文件到dist目录
                exe_src = self.temp_dir / "dist" / program["exe_name"]
                exe_dst = self.dist_dir / program["exe_name"]
                
                if exe_src.exists():
                    shutil.move(str(exe_src), str(exe_dst))
                    self.log(f"EXE文件已移动到: {exe_dst}", "SUCCESS")
                    return True
                else:
                    self.log(f"EXE文件未找到: {exe_src}", "ERROR")
                    return False
            else:
                self.log(f"构建失败: {result.stderr}", "ERROR")
                return False
                
        except Exception as e:
            self.log(f"构建异常: {e}", "ERROR")
            return False
        finally:
            os.chdir(original_cwd)
    
    def create_version_file(self):
        """创建版本文件"""
        version_info = {
            "version": "2.0",
            "build_date": datetime.now().isoformat(),
            "build_type": "release",
            "features": [
                "智能批量处理优化",
                "模型下载逻辑修复",
                "Edge TTS稳定性优化",
                "调速功能统一",
                "管理工具优化",
                "完整打包支持"
            ]
        }
        
        version_file = self.dist_dir / "version.json"
        with open(version_file, 'w', encoding='utf-8') as f:
            json.dump(version_info, f, ensure_ascii=False, indent=2)
        
        self.log("创建版本文件", "SUCCESS")
    
    def create_readme(self):
        """创建使用说明"""
        readme_content = """# Mimi定制版 2.0 使用说明

## 🎉 版本信息
- **版本**: 2.0
- **构建日期**: {build_date}
- **类型**: 完整打包版本

## 📦 包含程序

### 1. Mimi定制版2.0.exe
主程序，提供完整的视频配音功能：
- 智能批量处理
- 多语言支持
- 智能调速
- 字幕文件处理

### 2. Mimi管理工具2.0.exe
管理工具，提供卡密管理功能：
- 卡密生成和管理
- 用户统计
- 系统监控
- 服务器管理

## 🚀 使用方法

### 主程序使用
1. 双击 `Mimi定制版2.0.exe` 启动主程序
2. 选择处理模式（视频/音频/字幕）
3. 配置参数并开始处理

### 管理工具使用
1. 双击 `Mimi管理工具2.0.exe` 启动管理工具
2. 输入管理员密码：42068654891
3. 使用图形界面管理卡密和系统

## ⚙️ 系统要求

### 最低配置
- **操作系统**: Windows 10/11
- **内存**: 4GB RAM
- **存储**: 2GB 可用空间
- **网络**: 互联网连接（首次使用）

### 推荐配置
- **操作系统**: Windows 10/11
- **内存**: 8GB+ RAM
- **存储**: 5GB+ 可用空间
- **显卡**: 支持CUDA的NVIDIA显卡
- **网络**: 稳定的互联网连接

## 🔧 注意事项

### 首次使用
1. 程序首次启动可能需要下载模型文件
2. 字幕文件处理模式不会下载语音识别模型
3. 建议在稳定的网络环境下使用

### 性能优化
1. 批量处理建议同时处理3-5个文件
2. 使用GPU加速可显著提升处理速度
3. 关闭其他占用内存的程序

### 故障排除
1. 如果程序无法启动，请检查系统兼容性
2. 如果模型下载失败，请检查网络连接
3. 如果处理失败，请查看日志文件

## 📞 技术支持

如有问题，请查看：
1. 程序内置的帮助文档
2. 日志文件中的错误信息
3. 系统兼容性检查

## 📄 许可证

本软件遵循相关开源许可证，详见LICENSE文件。

---

**Mimi定制版 2.0** - 更智能、更快速、更稳定！
""".format(build_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        readme_file = self.dist_dir / "使用说明.txt"
        with open(readme_file, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        self.log("创建使用说明", "SUCCESS")
    
    def create_installer(self):
        """创建安装包"""
        self.log("创建安装包...", "INFO")
        
        # 创建安装包目录
        installer_dir = self.dist_dir / "Mimi定制版2.0_安装包"
        installer_dir.mkdir(exist_ok=True)
        
        # 复制文件到安装包
        for item in self.dist_dir.iterdir():
            if item.is_file() and item.suffix == '.exe':
                shutil.copy2(item, installer_dir)
            elif item.is_file() and item.name in ['version.json', '使用说明.txt']:
                shutil.copy2(item, installer_dir)
        
        # 复制必需目录
        for dir_name in ['models', 'ffmpeg', 'deployment']:
            src_dir = self.project_root / dir_name
            if src_dir.exists():
                dst_dir = installer_dir / dir_name
                shutil.copytree(src_dir, dst_dir, dirs_exist_ok=True)
        
        # 创建压缩包
        zip_file = self.dist_dir / "Mimi定制版2.0_完整安装包.zip"
        with zipfile.ZipFile(zip_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for item in installer_dir.rglob('*'):
                if item.is_file():
                    arcname = item.relative_to(installer_dir)
                    zipf.write(item, arcname)
        
        self.log(f"安装包已创建: {zip_file}", "SUCCESS")
    
    def cleanup(self):
        """清理临时文件"""
        self.log("清理临时文件...", "INFO")
        
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
            self.log("临时目录已清理", "SUCCESS")
        
        if self.build_dir.exists():
            shutil.rmtree(self.build_dir)
            self.log("构建目录已清理", "SUCCESS")
    
    def save_build_log(self):
        """保存构建日志"""
        log_file = self.dist_dir / "build_log.txt"
        with open(log_file, 'w', encoding='utf-8') as f:
            f.write("Mimi定制版 2.0 构建日志\n")
            f.write("=" * 50 + "\n")
            f.write(f"构建时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Python版本: {sys.version}\n")
            f.write(f"平台: {sys.platform}\n")
            f.write("\n构建过程:\n")
            f.write("-" * 30 + "\n")
            for message in self.log_messages:
                f.write(message + "\n")
        
        self.log(f"构建日志已保存: {log_file}", "SUCCESS")
    
    def run(self):
        """运行完整打包流程"""
        self.log("🚀 开始Mimi定制版 2.0 完整打包流程", "INFO")
        self.log("=" * 60, "INFO")
        
        try:
            # 1. 检查环境
            if not self.check_environment():
                self.log("环境检查失败，打包终止", "ERROR")
                return False
            
            # 2. 创建目录
            self.create_build_directories()
            
            # 3. 复制文件
            if not self.copy_required_files():
                self.log("文件复制失败，打包终止", "ERROR")
                return False
            
            # 4. 构建主程序
            if not self.build_exe("main"):
                self.log("主程序构建失败", "ERROR")
                return False
            
            # 5. 构建管理工具
            if not self.build_exe("admin"):
                self.log("管理工具构建失败", "ERROR")
                return False
            
            # 6. 创建版本文件
            self.create_version_file()
            
            # 7. 创建使用说明
            self.create_readme()
            
            # 8. 创建安装包
            self.create_installer()
            
            # 9. 保存构建日志
            self.save_build_log()
            
            # 10. 清理临时文件
            self.cleanup()
            
            self.log("=" * 60, "INFO")
            self.log("🎉 Mimi定制版 2.0 打包完成！", "SUCCESS")
            self.log(f"📦 输出目录: {self.dist_dir}", "SUCCESS")
            self.log("📋 包含文件:", "INFO")
            
            for item in self.dist_dir.iterdir():
                if item.is_file():
                    size = item.stat().st_size / (1024 * 1024)  # MB
                    self.log(f"   - {item.name} ({size:.1f} MB)", "INFO")
                elif item.is_dir():
                    self.log(f"   - {item.name}/ (目录)", "INFO")
            
            return True
            
        except Exception as e:
            self.log(f"打包过程中发生错误: {e}", "ERROR")
            import traceback
            traceback.print_exc()
            return False

def main():
    """主函数"""
    packager = MimiPackager()
    
    print("Mimi定制版 2.0 完整打包脚本")
    print("=" * 50)
    print("此脚本将打包主程序和管理工具为EXE文件")
    print("支持中文和表情符号，保留所有功能")
    print("=" * 50)
    
    # 确认继续
    response = input("是否继续打包？(y/N): ").strip().lower()
    if response not in ['y', 'yes', '是']:
        print("打包已取消")
        return
    
    # 运行打包
    success = packager.run()
    
    if success:
        print("\n🎉 打包成功！")
        print("请查看 dist 目录中的文件")
    else:
        print("\n❌ 打包失败！")
        print("请检查错误信息并重试")

if __name__ == "__main__":
    main() 