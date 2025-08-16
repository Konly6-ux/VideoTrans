#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 一键部署打包工具
创建可直接分发给用户的完整安装包
"""

import os
import sys
import subprocess
import shutil
import zipfile
import json
from pathlib import Path
import platform
import time

class DeploymentPackager:
    def __init__(self):
        self.base_dir = Path.cwd()
        self.deploy_dir = self.base_dir / "Mimi定制版1.0_部署包"
        self.system = platform.system()
        
        # 清理并重建部署目录
        if self.deploy_dir.exists():
            shutil.rmtree(self.deploy_dir)
        self.deploy_dir.mkdir()
        
        print("🎁 Mimi定制版1.0 部署打包器")
        print("=" * 60)

    def log(self, message, level="INFO"):
        timestamp = time.strftime("%H:%M:%S")
        icons = {"INFO": "[INFO]", "SUCCESS": "[OK]", "WARNING": "[WARN]", "ERROR": "[ERROR]", "PROGRESS": "⏳"}
        icon = icons.get(level, "[NOTE]")
        print(f"[{timestamp}] {icon} {message}")

    def copy_core_files(self):
        """复制核心程序文件"""
        self.log("复制核心程序文件...")
        
        # 核心文件列表
        core_files = [
            "sp.py",
            "auto_dependency_handler.py", 
            "quick_fix.py",
            "diagnostic_tool.py",
            "params.json.example",
            "version.json",
            "README.md"
        ]
        
        # 核心目录
        core_dirs = [
            "videotrans",
            "ffmpeg",
            "models", 
            "styles",
            "logs"
        ]
        
        success_count = 0
        
        # 复制文件
        for file in core_files:
            src = self.base_dir / file
            if src.exists():
                dst = self.deploy_dir / file
                shutil.copy2(src, dst)
                self.log(f"[OK] 复制文件: {file}", "SUCCESS")
                success_count += 1
            else:
                self.log(f"[WARN] 文件不存在: {file}", "WARNING")
        
        # 复制目录
        for dir_name in core_dirs:
            src_dir = self.base_dir / dir_name
            if src_dir.exists():
                dst_dir = self.deploy_dir / dir_name
                shutil.copytree(src_dir, dst_dir, ignore=shutil.ignore_patterns('*.pyc', '__pycache__'))
                self.log(f"[OK] 复制目录: {dir_name}", "SUCCESS")
                success_count += 1
            else:
                # 创建空目录
                (self.deploy_dir / dir_name).mkdir(exist_ok=True)
                self.log(f"📁 创建目录: {dir_name}", "INFO")
        
        self.log(f"[PACKAGE] 核心文件复制完成: {success_count} 项", "SUCCESS")

    def create_requirements(self):
        """创建完整的requirements.txt"""
        self.log("创建完整的依赖列表...")
        
        # 完整的依赖包列表
        requirements = [
            "# Mimi定制版1.0 完整依赖列表",
            "# GUI框架",
            "PySide6>=6.5.0",
            "",
            "# 科学计算基础", 
            "numpy>=1.24.0",
            "scipy>=1.10.0",
            "matplotlib>=3.7.0",
            "",
            "# 音频处理",
            "pydub>=0.25.1", 
            "soundfile>=0.12.1",
            "librosa>=0.10.1",
            "",
            "# 视频处理",
            "opencv-python>=4.8.0",
            "pillow>=10.0.0",
            "",
            "# 网络请求",
            "requests>=2.31.0",
            "aiohttp>=3.8.0",
            "aiofiles>=23.0.0",
            "",
            "# 语音识别", 
            "openai-whisper>=20231117",
            "faster-whisper>=0.10.0",
            "torch>=2.0.0",
            "torchaudio>=2.0.0",
            "",
            "# 文本转语音",
            "edge-tts>=6.1.0",
            "gtts>=2.4.0", 
            "azure-cognitiveservices-speech>=1.34.0",
            "",
            "# 翻译功能",
            "zhconv>=1.4.3",
            "langdetect>=1.0.9",
            "",
            "# 系统工具",
            "psutil>=5.9.0",
            "gradio_client>=0.7.0",
        ]
        
        requirements_file = self.deploy_dir / "requirements_deployment.txt"
        with open(requirements_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(requirements))
        
        self.log("[OK] 部署依赖列表创建完成", "SUCCESS")

    def create_installer_script(self):
        """创建一键安装脚本"""
        self.log("创建一键安装脚本...")
        
        if self.system == "Windows":
            # Windows批处理脚本
            install_script = '''@echo off
chcp 65001 >nul
echo.
echo ========================================
echo    Mimi定制版1.0 一键安装程序
echo ========================================
echo.

echo [SEARCH] 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python未安装，请先安装Python 3.8+
    echo [TIP] 下载地址: https://python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python环境检测通过
echo.

echo [PACKAGE] 安装程序依赖...
python -m pip install --upgrade pip
python -m pip install -r requirements_deployment.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn

echo.
echo [CONFIG] 运行系统检查和修复...
python quick_fix.py --force

echo.
echo [SUCCESS] 安装完成！
echo.
echo [TIP] 使用方法:
echo    1. 双击 启动程序.bat 运行程序
echo    2. 或者在命令行运行: python sp.py
echo.
pause
'''
            
            with open(self.deploy_dir / "一键安装.bat", 'w', encoding='utf-8') as f:
                f.write(install_script)
            
            # 启动脚本
            startup_script = '''@echo off
chcp 65001 >nul
echo [START] 启动 Mimi定制版1.0...
python sp.py
pause
'''
            with open(self.deploy_dir / "启动程序.bat", 'w', encoding='utf-8') as f:
                f.write(startup_script)
                
        else:
            # Unix/Linux/macOS shell脚本
            install_script = '''#!/bin/bash
echo "========================================"
echo "    Mimi定制版1.0 一键安装程序"
echo "========================================"
echo

echo "[SEARCH] 检查Python环境..."
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python3未安装，请先安装Python 3.8+"
    exit 1
fi

echo "[OK] Python环境检测通过"
echo

echo "[PACKAGE] 安装程序依赖..."
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements_deployment.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn

echo
echo "[CONFIG] 运行系统检查和修复..."
python3 quick_fix.py --force

echo
echo "[SUCCESS] 安装完成！"
echo
echo "[TIP] 使用方法:"
echo "   1. 运行: ./启动程序.sh"
echo "   2. 或者: python3 sp.py"
echo
'''
            
            install_file = self.deploy_dir / "一键安装.sh"
            with open(install_file, 'w', encoding='utf-8') as f:
                f.write(install_script)
            install_file.chmod(0o755)
            
            # 启动脚本
            startup_script = '''#!/bin/bash
echo "[START] 启动 Mimi定制版1.0..."
python3 sp.py
'''
            startup_file = self.deploy_dir / "启动程序.sh"
            with open(startup_file, 'w', encoding='utf-8') as f:
                f.write(startup_script)
            startup_file.chmod(0o755)
        
        self.log("[OK] 一键安装脚本创建完成", "SUCCESS")

    def create_readme(self):
        """创建用户说明文档"""
        self.log("创建用户说明文档...")
        
        readme_content = """# Mimi定制版1.0 - 智能视频翻译配音工具

## [AIM] 功能特色

- [CINEMA] **视频处理功能**：抽帧、变速、锐化、重置参数、预览
- [MICROPHONE] **配音参数控制**：语句间隔、速度选择、分段输出间隔控制
- [SOUND] **文本配音功能**：文本转音频、字幕转音频，支持多种格式
- [WEB] **多语言支持**：中文、英语、日语、韩语等多种语言
- 🤖 **智能语音识别**：基于Whisper的高精度语音识别
- [DRAMA] **丰富配音角色**：Edge-TTS、Azure等多种TTS引擎

## [START] 一键安装使用

### Windows用户：
1. 双击 `一键安装.bat` 进行自动安装
2. 安装完成后，双击 `启动程序.bat` 运行程序

### macOS/Linux用户：
1. 运行 `./一键安装.sh` 进行自动安装  
2. 安装完成后，运行 `./启动程序.sh` 启动程序

## 📋 系统要求

- **操作系统**：Windows 10+, macOS 10.15+, Ubuntu 18.04+
- **Python版本**：Python 3.8 或更高版本
- **内存**：建议8GB以上
- **存储空间**：至少2GB可用空间
- **网络**：首次安装需要网络连接下载依赖

## [CONFIG] 手动安装（可选）

如果一键安装遇到问题，可以手动安装：

```bash
# 1. 安装Python依赖
pip install -r requirements_deployment.txt

# 2. 运行修复工具
python quick_fix.py --force

# 3. 启动程序
python sp.py
```

## [TIP] 使用说明

1. **视频输入**：支持MP4、AVI、MOV等常见格式
2. **语言选择**：选择源语言和目标语言
3. **模型选择**：推荐使用Faster-Whisper(本地)
4. **配音设置**：选择合适的配音角色和参数
5. **开始处理**：点击开始按钮进行视频处理

## [TOOLS] 故障排除

### 常见问题：

1. **模块缺失错误**
   - 运行：`python quick_fix.py --force`
   - 重新安装依赖：`pip install -r requirements_deployment.txt`

2. **FFmpeg不可用**
   - 程序会自动下载FFmpeg
   - 或手动安装：Windows下载ffmpeg.exe到ffmpeg目录

3. **模型下载失败** 
   - 程序会自动重试下载Whisper模型
   - 检查网络连接

4. **GPU加速问题**
   - 自动使用CPU模式
   - 如需GPU：安装CUDA版本的PyTorch

## 📞 技术支持

- 程序会自动生成诊断报告：`diagnostic_report.json`
- 查看日志文件：`logs/` 目录
- 崩溃日志：`crash_log.txt`

## [REFRESH] 更新说明

- 版本：1.0
- 更新时间：2024
- 主要改进：自动依赖管理、智能修复、一键部署

---
**Mimi定制版1.0** - 让视频翻译配音变得简单！
"""
        
        with open(self.deploy_dir / "使用说明.md", 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        self.log("[OK] 用户说明文档创建完成", "SUCCESS")

    def create_deployment_info(self):
        """创建部署信息文件"""
        deploy_info = {
            "name": "Mimi定制版1.0",
            "version": "1.0.0",
            "build_time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "platform": platform.platform(),
            "python_version": sys.version,
            "features": [
                "视频处理功能",
                "配音参数控制", 
                "文本配音功能",
                "自动依赖管理",
                "智能错误修复",
                "一键部署安装"
            ],
            "auto_fixes": {
                "dependency_handler": "auto_dependency_handler.py",
                "quick_fix": "quick_fix.py", 
                "diagnostic": "diagnostic_tool.py"
            }
        }
        
        with open(self.deploy_dir / "deploy_info.json", 'w', encoding='utf-8') as f:
            json.dump(deploy_info, f, indent=2, ensure_ascii=False)

    def create_deployment_package(self):
        """创建完整的部署包"""
        self.log("开始创建部署包...", "PROGRESS")
        
        # 执行所有打包步骤
        self.copy_core_files()
        self.create_requirements()  
        self.create_installer_script()
        self.create_readme()
        self.create_deployment_info()
        
        # 计算包大小
        total_size = sum(f.stat().st_size for f in self.deploy_dir.rglob('*') if f.is_file())
        size_mb = total_size / (1024 * 1024)
        
        self.log(f"[SUCCESS] 部署包创建完成！", "SUCCESS")
        self.log(f"📁 位置：{self.deploy_dir}", "INFO")
        self.log(f"[STATS] 大小：{size_mb:.1f} MB", "INFO")
        
        # 生成最终报告
        print("\n" + "=" * 60)
        print("[PACKAGE] 部署包内容:")
        print("=" * 60)
        
        for item in sorted(self.deploy_dir.rglob('*')):
            if item.is_file():
                rel_path = item.relative_to(self.deploy_dir)
                item_size = item.stat().st_size / 1024  # KB
                print(f"  📄 {rel_path} ({item_size:.1f} KB)")
            elif item.is_dir() and item != self.deploy_dir:
                rel_path = item.relative_to(self.deploy_dir)
                print(f"  📁 {rel_path}/")
        
        print("\n" + "=" * 60)
        print("[AIM] 用户使用步骤:")
        print("=" * 60)
        print("1. 将整个文件夹发送给用户")
        print("2. 用户双击 '一键安装' 脚本")
        print("3. 安装完成后双击 '启动程序' 脚本")
        print("4. 程序会自动处理所有依赖和配置问题")
        print("=" * 60)

if __name__ == "__main__":
    packager = DeploymentPackager()
    packager.create_deployment_package()
