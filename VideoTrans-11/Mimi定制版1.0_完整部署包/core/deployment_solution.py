#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 - 完整部署解决方案
提供一键部署、环境打包、依赖管理和用户友好的安装体验
"""

import os
import sys
import shutil
import zipfile
import subprocess
import json
import platform
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
import tempfile

class DeploymentPackager:
    """部署打包器"""
    
    def __init__(self):
        self.project_root = Path.cwd()
        self.deployment_dir = self.project_root / "deployment"
        self.package_name = "Mimi定制版1.0_完整部署包"
        
    def create_deployment_package(self) -> bool:
        """创建完整的部署包"""
        try:
            print("[CONFIG] 开始创建Mimi定制版1.0完整部署包...")
            
            # 创建部署目录
            self.deployment_dir.mkdir(exist_ok=True)
            package_dir = self.deployment_dir / self.package_name
            
            if package_dir.exists():
                shutil.rmtree(package_dir)
            package_dir.mkdir()
            
            # 1. 复制核心程序文件
            self._copy_core_files(package_dir)
            
            # 2. 创建环境管理脚本
            self._create_environment_scripts(package_dir)
            
            # 3. 生成依赖配置文件
            self._create_dependency_configs(package_dir)
            
            # 4. 创建一键安装脚本
            self._create_installation_scripts(package_dir)
            
            # 5. 生成用户文档
            self._create_user_documentation(package_dir)
            
            # 6. 创建配置文件模板
            self._create_config_templates(package_dir)
            
            # 7. 打包为zip文件
            zip_path = self._create_zip_package(package_dir)
            
            print(f"[OK] 部署包创建完成: {zip_path}")
            print(f"[PACKAGE] 包大小: {zip_path.stat().st_size / (1024*1024):.1f} MB")
            
            return True
            
        except Exception as e:
            print(f"[ERROR] 部署包创建失败: {e}")
            return False
    
    def _copy_core_files(self, package_dir: Path):
        """复制核心程序文件"""
        print("📁 复制核心程序文件...")
        
        # 核心Python文件
        core_files = [
            "sp.py",
            "enhanced_error_system.py",
            "gui_debug_enhancement.py", 
            "layout_optimization.py",
            "gpu_auto_detection.py",
            "batch_processing_optimization.py",
            "smart_model_selection.py",
            "complete_dependency_installer.py"
        ]
        
        for file_name in core_files:
            src_file = self.project_root / file_name
            if src_file.exists():
                shutil.copy2(src_file, package_dir / file_name)
                print(f"  ✓ {file_name}")
        
        # 复制videotrans目录
        videotrans_src = self.project_root / "videotrans"
        if videotrans_src.exists():
            videotrans_dst = package_dir / "videotrans"
            shutil.copytree(videotrans_src, videotrans_dst, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            print(f"  ✓ videotrans/ (完整目录)")
        
        # 复制必要的配置文件
        config_files = ["requirements.txt", "params.json.example"]
        for file_name in config_files:
            src_file = self.project_root / file_name
            if src_file.exists():
                shutil.copy2(src_file, package_dir / file_name)
                print(f"  ✓ {file_name}")
    
    def _create_environment_scripts(self, package_dir: Path):
        """创建环境管理脚本"""
        print("[CONFIG] 创建环境管理脚本...")
        
        # Windows环境检查脚本
        windows_env_script = package_dir / "check_environment.bat"
        with open(windows_env_script, 'w', encoding='utf-8') as f:
            f.write('''@echo off
chcp 65001 > nul
echo ========================================
echo Mimi定制版1.0 环境检查工具
echo ========================================
echo.

echo [SEARCH] 检查Python环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python未安装或未添加到PATH
    echo [TIP] 请访问 https://python.org 下载Python 3.8+
    pause
    exit /b 1
) else (
    python --version
    echo [OK] Python环境正常
)

echo.
echo [SEARCH] 检查pip工具...
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] pip工具未安装
    pause
    exit /b 1
) else (
    echo [OK] pip工具正常
)

echo.
echo [SEARCH] 检查显卡驱动...
nvidia-smi >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARN]  未检测到NVIDIA GPU或驱动
    echo [TIP] 将使用CPU模式运行
) else (
    echo [OK] NVIDIA GPU驱动正常
    nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
)

echo.
echo [SEARCH] 检查FFmpeg...
ffmpeg -version >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARN]  FFmpeg未安装
    echo [TIP] 将尝试自动下载FFmpeg
) else (
    echo [OK] FFmpeg已安装
)

echo.
echo [OK] 环境检查完成！
echo [TIP] 可以运行 install.bat 开始安装
pause
''')
        
        # Linux/Mac环境检查脚本
        unix_env_script = package_dir / "check_environment.sh"
        with open(unix_env_script, 'w', encoding='utf-8') as f:
            f.write('''#!/bin/bash
echo "========================================"
echo "Mimi定制版1.0 环境检查工具"
echo "========================================"
echo

echo "[SEARCH] 检查Python环境..."
if command -v python3 &> /dev/null; then
    python3 --version
    echo "[OK] Python环境正常"
else
    echo "[ERROR] Python3未安装"
    echo "[TIP] 请使用包管理器安装Python 3.8+"
    exit 1
fi

echo
echo "[SEARCH] 检查pip工具..."
if command -v pip3 &> /dev/null; then
    echo "[OK] pip3工具正常"
else
    echo "[ERROR] pip3工具未安装"
    exit 1
fi

echo
echo "[SEARCH] 检查显卡驱动..."
if command -v nvidia-smi &> /dev/null; then
    echo "[OK] NVIDIA GPU驱动正常"
    nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
else
    echo "[WARN]  未检测到NVIDIA GPU或驱动"
    echo "[TIP] 将使用CPU模式运行"
fi

echo
echo "[SEARCH] 检查FFmpeg..."
if command -v ffmpeg &> /dev/null; then
    echo "[OK] FFmpeg已安装"
else
    echo "[WARN]  FFmpeg未安装"
    echo "[TIP] 将尝试自动安装FFmpeg"
fi

echo
echo "[OK] 环境检查完成！"
echo "[TIP] 可以运行 ./install.sh 开始安装"
''')
        
        # 设置执行权限
        unix_env_script.chmod(0o755)
        
        print("  ✓ check_environment.bat")
        print("  ✓ check_environment.sh")
    
    def _create_dependency_configs(self, package_dir: Path):
        """生成依赖配置文件"""
        print("📋 生成依赖配置文件...")
        
        # 完整依赖列表
        dependencies = {
            "core": [
                "PySide6>=6.5.0",
                "numpy>=1.21.0",
                "torch>=2.0.0",
                "torchaudio>=2.0.0",
                "torchvision>=0.15.0"
            ],
            "audio": [
                "pydub>=0.25.1",
                "soundfile>=0.12.1",
                "librosa>=0.10.1",
                "pyaudio>=0.2.11"
            ],
            "video": [
                "opencv-python>=4.8.0",
                "Pillow>=10.0.0",
                "imageio>=2.31.1",
                "imageio-ffmpeg>=0.4.8"
            ],
            "ai": [
                "openai-whisper>=20230918",
                "faster-whisper>=0.9.0",
                "transformers>=4.30.0",
                "sentence-transformers>=2.2.2"
            ],
            "web": [
                "requests>=2.31.0",
                "urllib3>=2.0.0",
                "certifi>=2023.7.22"
            ],
            "utils": [
                "psutil>=5.9.0",
                "zhconv>=1.4.3",
                "chardet>=5.2.0",
                "tqdm>=4.65.0"
            ]
        }
        
        # 生成requirements文件
        requirements_file = package_dir / "requirements_full.txt"
        with open(requirements_file, 'w', encoding='utf-8') as f:
            f.write("# Mimi定制版1.0 完整依赖列表\n")
            f.write("# 生成时间: " + time.strftime('%Y-%m-%d %H:%M:%S') + "\n\n")
            
            for category, packages in dependencies.items():
                f.write(f"# {category.upper()} 模块\n")
                for package in packages:
                    f.write(f"{package}\n")
                f.write("\n")
        
        # 生成分类安装脚本
        install_categories = package_dir / "install_by_category.py"
        with open(install_categories, 'w', encoding='utf-8') as f:
            f.write(f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分类依赖安装脚本
允许用户选择性安装依赖模块
"""

import subprocess
import sys

DEPENDENCIES = {json.dumps(dependencies, indent=4, ensure_ascii=False)}

def install_category(category):
    """安装指定分类的依赖"""
    if category not in DEPENDENCIES:
        print(f"[ERROR] 未知分类: {{category}}")
        return False
    
    packages = DEPENDENCIES[category]
    print(f"[CONFIG] 安装 {{category.upper()}} 模块...")
    
    for package in packages:
        print(f"[PACKAGE] 安装 {{package}}...")
        try:
            result = subprocess.run([
                sys.executable, "-m", "pip", "install", package
            ], check=True, capture_output=True, text=True)
            print(f"[OK] {{package}} 安装成功")
        except subprocess.CalledProcessError as e:
            print(f"[ERROR] {{package}} 安装失败: {{e}}")
            return False
    
    return True

def main():
    print("[CONFIG] Mimi定制版1.0 分类依赖安装器")
    print("=" * 50)
    
    print("📋 可用的依赖分类:")
    for i, category in enumerate(DEPENDENCIES.keys(), 1):
        count = len(DEPENDENCIES[category])
        print(f"  {{i}}. {{category.upper()}} ({{count}} 个包)")
    
    print(f"  {{len(DEPENDENCIES) + 1}}. 全部安装")
    print(f"  0. 退出")
    
    while True:
        try:
            choice = input("\\n请选择要安装的分类 (输入数字): ").strip()
            
            if choice == "0":
                print("👋 安装程序退出")
                break
            elif choice == str(len(DEPENDENCIES) + 1):
                print("[START] 安装所有依赖...")
                for category in DEPENDENCIES.keys():
                    if not install_category(category):
                        print(f"[ERROR] {{category}} 分类安装失败")
                        return
                print("[OK] 所有依赖安装完成！")
                break
            else:
                choice_num = int(choice)
                if 1 <= choice_num <= len(DEPENDENCIES):
                    category = list(DEPENDENCIES.keys())[choice_num - 1]
                    if install_category(category):
                        print(f"[OK] {{category.upper()}} 分类安装完成！")
                    else:
                        print(f"[ERROR] {{category.upper()}} 分类安装失败")
                else:
                    print("[ERROR] 无效选择，请重新输入")
        except (ValueError, KeyboardInterrupt):
            print("\\n👋 安装程序退出")
            break

if __name__ == "__main__":
    main()
''')
        
        print("  ✓ requirements_full.txt")
        print("  ✓ install_by_category.py")
    
    def _create_installation_scripts(self, package_dir: Path):
        """创建一键安装脚本"""
        print("[START] 创建一键安装脚本...")
        
        # Windows一键安装脚本
        windows_install = package_dir / "install.bat"
        with open(windows_install, 'w', encoding='utf-8') as f:
            f.write('''@echo off
chcp 65001 > nul
title Mimi定制版1.0 一键安装器

echo ========================================
echo    Mimi定制版1.0 一键安装器
echo ========================================
echo.
echo [START] 正在准备安装环境...
echo.

:: 检查管理员权限
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [OK] 管理员权限确认
) else (
    echo [WARN]  建议以管理员身份运行以获得最佳体验
)

:: 环境检查
echo 📋 步骤1: 环境检查
call check_environment.bat
if %errorlevel% neq 0 (
    echo [ERROR] 环境检查失败，请解决环境问题后重试
    pause
    exit /b 1
)

echo.
echo [PACKAGE] 步骤2: 依赖安装
echo [CONFIG] 开始安装Python依赖包...

:: 升级pip
python -m pip install --upgrade pip

:: 安装核心依赖
echo [DOWNLOAD] 安装核心依赖...
python -m pip install -r requirements_full.txt --timeout 300

if %errorlevel% neq 0 (
    echo [ERROR] 依赖安装失败
    echo [TIP] 尝试运行 python install_by_category.py 进行分类安装
    pause
    exit /b 1
)

echo.
echo [CONFIG] 步骤3: 配置优化
echo 📋 正在优化系统配置...

:: 运行依赖检查和安装
python complete_dependency_installer.py

echo.
echo [AIM] 步骤4: GPU优化 (可选)
set /p gpu_setup="是否配置GPU加速? (y/N): "
if /i "%gpu_setup%"=="y" (
    echo [START] 配置GPU环境...
    python gpu_auto_detection.py
)

echo.
echo [NOTE] 步骤5: 创建快捷方式
echo [CONFIG] 正在创建桌面快捷方式...

:: 创建启动脚本
echo @echo off > "启动Mimi定制版.bat"
echo cd /d "%cd%" >> "启动Mimi定制版.bat"
echo python sp.py >> "启动Mimi定制版.bat"
echo pause >> "启动Mimi定制版.bat"

:: 复制到桌面
if exist "%USERPROFILE%\\Desktop" (
    copy "启动Mimi定制版.bat" "%USERPROFILE%\\Desktop\\" >nul 2>&1
    echo [OK] 桌面快捷方式已创建
)

echo.
echo [OK] 安装完成！
echo ========================================
echo [SUCCESS] Mimi定制版1.0 安装成功！
echo.
echo [TIP] 使用方法:
echo    1. 双击桌面的"启动Mimi定制版.bat"
echo    2. 或在此目录运行: python sp.py
echo.
echo 📚 更多帮助请参考 用户手册.txt
echo ========================================
echo.
echo 按任意键启动程序...
pause >nul
python sp.py
''')
        
        # Linux/Mac一键安装脚本
        unix_install = package_dir / "install.sh"
        with open(unix_install, 'w', encoding='utf-8') as f:
            f.write('''#!/bin/bash

echo "========================================"
echo "    Mimi定制版1.0 一键安装器"
echo "========================================"
echo

echo "[START] 正在准备安装环境..."
echo

# 检查权限
if [[ $EUID -eq 0 ]]; then
    echo "[WARN]  检测到root权限，建议使用普通用户安装"
fi

# 环境检查
echo "📋 步骤1: 环境检查"
bash check_environment.sh
if [ $? -ne 0 ]; then
    echo "[ERROR] 环境检查失败，请解决环境问题后重试"
    exit 1
fi

echo
echo "[PACKAGE] 步骤2: 依赖安装"
echo "[CONFIG] 开始安装Python依赖包..."

# 升级pip
python3 -m pip install --upgrade pip --user

# 安装核心依赖
echo "[DOWNLOAD] 安装核心依赖..."
python3 -m pip install -r requirements_full.txt --timeout 300 --user

if [ $? -ne 0 ]; then
    echo "[ERROR] 依赖安装失败"
    echo "[TIP] 尝试运行 python3 install_by_category.py 进行分类安装"
    exit 1
fi

echo
echo "[CONFIG] 步骤3: 配置优化"
echo "📋 正在优化系统配置..."

# 运行依赖检查和安装
python3 complete_dependency_installer.py

echo
echo "[AIM] 步骤4: GPU优化 (可选)"
read -p "是否配置GPU加速? (y/N): " gpu_setup
if [[ "$gpu_setup" == "y" || "$gpu_setup" == "Y" ]]; then
    echo "[START] 配置GPU环境..."
    python3 gpu_auto_detection.py
fi

echo
echo "[NOTE] 步骤5: 创建启动脚本"
echo "[CONFIG] 正在创建启动脚本..."

# 创建启动脚本
cat > "启动Mimi定制版.sh" << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
python3 sp.py
EOF

chmod +x "启动Mimi定制版.sh"

# 创建桌面快捷方式 (Linux)
if [ -d "$HOME/Desktop" ]; then
    cp "启动Mimi定制版.sh" "$HOME/Desktop/"
    echo "[OK] 桌面快捷方式已创建"
fi

echo
echo "[OK] 安装完成！"
echo "========================================"
echo "[SUCCESS] Mimi定制版1.0 安装成功！"
echo
echo "[TIP] 使用方法:"
echo "   1. 双击桌面的启动脚本"
echo "   2. 或在此目录运行: python3 sp.py"
echo
echo "📚 更多帮助请参考 用户手册.txt"
echo "========================================"
echo
read -p "按回车键启动程序..." 
python3 sp.py
''')
        
        # 设置执行权限
        unix_install.chmod(0o755)
        
        print("  ✓ install.bat")
        print("  ✓ install.sh")
    
    def _create_user_documentation(self, package_dir: Path):
        """生成用户文档"""
        print("📚 生成用户文档...")
        
        # 用户手册
        user_manual = package_dir / "用户手册.txt"
        with open(user_manual, 'w', encoding='utf-8') as f:
            f.write('''========================================
          Mimi定制版1.0 用户手册
========================================

📋 目录
1. 快速开始
2. 功能介绍  
3. 使用指南
4. 常见问题
5. 技术支持

========================================
1. 快速开始
========================================

[START] 安装步骤:
1. 运行环境检查: check_environment.bat (Windows) 或 check_environment.sh (Linux/Mac)
2. 执行一键安装: install.bat (Windows) 或 install.sh (Linux/Mac)
3. 启动程序: 双击桌面快捷方式或运行 python sp.py

[OK] 系统要求:
- Python 3.8+
- 8GB+ 内存 (推荐16GB)
- 10GB+ 可用磁盘空间
- NVIDIA GPU (可选，支持CUDA加速)

========================================
2. 功能介绍
========================================

[AIM] 核心功能:
- 智能视频翻译配音
- 多语言语音识别 (支持40+语言)
- AI智能翻译 (支持100+语言对)
- 高质量语音合成
- 批量处理支持

[CONFIG] 高级功能:
- GPU自动检测和CUDA优化
- 智能模型选择推荐
- 多线程并行处理
- 实时进度监控
- 错误自动诊断和修复

[DESIGN] 界面功能:
- 现代化响应式UI
- 可折叠区块布局
- 实时调试信息
- 多种布局预设

========================================
3. 使用指南
========================================

[NOTE] 基本操作:
1. 选择视频文件
2. 设置源语言和目标语言
3. 选择输出目录
4. 点击"开始处理"

⚙️ 高级设置:
- 模型选择: 根据视频质量和处理速度需求选择
  * tiny: 速度最快，质量一般
  * base: 平衡选择
  * small: 质量较好
  * medium/large: 质量最佳，速度较慢

- GPU加速: 
  * 自动检测NVIDIA GPU
  * 支持CUDA 11.8/12.1
  * 显著提升处理速度

[REFRESH] 批量处理:
1. 选择"批量模式"
2. 添加多个视频文件
3. 设置统一的处理参数
4. 启动批量处理

========================================
4. 常见问题
========================================

❓ Q: 程序启动失败?
[TIP] A: 
1. 检查Python版本 (需要3.8+)
2. 运行 complete_dependency_installer.py 修复依赖
3. 查看错误日志文件

❓ Q: 处理速度很慢?
[TIP] A:
1. 使用较小的模型 (tiny/base)
2. 启用GPU加速
3. 关闭其他占用资源的程序
4. 使用批量处理模式

❓ Q: GPU加速不工作?
[TIP] A:
1. 确认安装了NVIDIA GPU驱动
2. 运行 gpu_auto_detection.py 检查CUDA环境
3. 重新安装PyTorch GPU版本

❓ Q: 音频质量不佳?
[TIP] A:
1. 使用更大的模型
2. 检查源视频音频质量
3. 调整音频增强设置

❓ Q: 翻译不准确?
[TIP] A:
1. 确认源语言设置正确
2. 尝试不同的翻译引擎
3. 使用AI翻译润色功能

========================================
5. 技术支持
========================================

[CONFIG] 自动诊断:
程序内置智能错误诊断系统，大部分问题可自动检测和修复。

[STATS] 性能监控:
实时显示CPU、内存、GPU使用情况，帮助优化处理参数。

[TOOLS] 故障排除:
1. 查看调试信息面板
2. 检查错误日志文件
3. 运行系统诊断工具

📁 文件位置:
- 程序日志: logs/ 目录
- 错误报告: error_reports.log
- 配置文件: params.json
- 模型缓存: models/ 目录

========================================
版本信息: Mimi定制版1.0
更新日期: ''' + time.strftime('%Y-%m-%d') + '''
========================================
''')
        
        # 故障排除指南
        troubleshooting = package_dir / "故障排除指南.txt"
        with open(troubleshooting, 'w', encoding='utf-8') as f:
            f.write('''========================================
        Mimi定制版1.0 故障排除指南
========================================

[CONFIG] 快速诊断工具
========================================

1. 运行自动诊断:
   python complete_dependency_installer.py

2. 检查系统环境:
   python gpu_auto_detection.py

3. 测试核心功能:
   python sp.py --test

🚨 常见错误及解决方案
========================================

错误: "No module named 'xxx'"
解决方案:
1. pip install xxx
2. 运行 python install_by_category.py
3. 重新安装完整依赖包

错误: "CUDA not available"
解决方案:
1. 检查NVIDIA驱动: nvidia-smi
2. 重装CUDA工具包
3. 重装PyTorch GPU版本: pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

错误: "FFmpeg not found"
解决方案:
1. 下载FFmpeg: https://ffmpeg.org/download.html
2. 添加到系统PATH
3. 重启程序

错误: "Memory error"
解决方案:
1. 使用更小的模型 (tiny/base)
2. 关闭其他程序释放内存
3. 分段处理长视频

错误: "Permission denied"
解决方案:
1. 以管理员身份运行
2. 检查文件夹权限
3. 更改输出目录

[SEARCH] 详细诊断步骤
========================================

1. 检查Python环境:
   python --version
   pip --version

2. 检查关键依赖:
   python -c "import torch; print(torch.__version__)"
   python -c "import PySide6; print('PySide6 OK')"

3. 检查CUDA环境:
   python -c "import torch; print(torch.cuda.is_available())"
   nvidia-smi

4. 检查FFmpeg:
   ffmpeg -version

📋 系统信息收集
========================================

如需技术支持，请提供以下信息:

1. 操作系统版本
2. Python版本
3. 错误信息截图
4. 程序日志文件 (logs/目录下)
5. 系统配置信息

[DESKTOP] 性能优化建议
========================================

1. 硬件优化:
   - 使用SSD硬盘
   - 增加内存到16GB+
   - 使用NVIDIA RTX系列GPU

2. 软件优化:
   - 关闭不必要的后台程序
   - 设置高性能电源模式
   - 禁用实时杀毒扫描临时目录

3. 模型选择:
   - 短视频: tiny/base模型
   - 中等视频: small/medium模型
   - 长视频/高质量: large模型

========================================
版本: Mimi定制版1.0
日期: ''' + time.strftime('%Y-%m-%d') + '''
========================================
''')
        
        print("  ✓ 用户手册.txt")
        print("  ✓ 故障排除指南.txt")
    
    def _create_config_templates(self, package_dir: Path):
        """创建配置文件模板"""
        print("⚙️ 创建配置文件模板...")
        
        # 默认配置模板
        default_config = {
            "app_name": "Mimi定制版1.0",
            "version": "1.0.0",
            "default_settings": {
                "recognition_model": "small",
                "source_language": "auto",
                "target_language": "zh-cn",
                "tts_engine": "edge-tts",
                "output_format": "mp4",
                "gpu_acceleration": True,
                "audio_quality": 7,
                "video_quality": "high",
                "batch_size": 1,
                "thread_count": 4
            },
            "paths": {
                "models_dir": "models",
                "cache_dir": "cache",
                "output_dir": "output",
                "logs_dir": "logs"
            },
            "ui_settings": {
                "theme": "default",
                "layout": "balanced",
                "show_debug_panel": True,
                "auto_save_settings": True
            },
            "advanced": {
                "memory_limit_mb": 8192,
                "processing_timeout": 3600,
                "auto_cleanup": True,
                "error_reporting": True
            }
        }
        
        config_file = package_dir / "default_config.json"
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, ensure_ascii=False, indent=2)
        
        # 创建示例配置说明
        config_readme = package_dir / "配置文件说明.txt"
        with open(config_readme, 'w', encoding='utf-8') as f:
            f.write('''========================================
           配置文件说明
========================================

📁 配置文件位置:
- default_config.json: 默认配置模板
- params.json: 用户配置文件 (自动生成)

⚙️ 主要配置项:

1. 默认设置 (default_settings):
   - recognition_model: 识别模型 (tiny/base/small/medium/large)
   - source_language: 源语言 (auto/zh-cn/en/ja/ko等)
   - target_language: 目标语言
   - tts_engine: 配音引擎 (edge-tts/google-tts等)
   - gpu_acceleration: 是否启用GPU加速

2. 路径设置 (paths):
   - models_dir: 模型存储目录
   - cache_dir: 缓存目录
   - output_dir: 输出目录
   - logs_dir: 日志目录

3. 界面设置 (ui_settings):
   - theme: 界面主题
   - layout: 布局模式 (default/compact/expert)
   - show_debug_panel: 是否显示调试面板

4. 高级设置 (advanced):
   - memory_limit_mb: 内存限制 (MB)
   - processing_timeout: 处理超时时间 (秒)
   - auto_cleanup: 自动清理临时文件

[TIP] 配置修改:
1. 直接编辑 params.json 文件
2. 在程序界面中修改设置
3. 重启程序使配置生效

[WARN] 注意事项:
- JSON格式要求严格，注意语法正确性
- 备份配置文件以防意外丢失
- 某些设置需要重启程序生效
''')
        
        print("  ✓ default_config.json")
        print("  ✓ 配置文件说明.txt")
    
    def _create_zip_package(self, package_dir: Path) -> Path:
        """创建ZIP打包文件"""
        print("[PACKAGE] 创建ZIP打包文件...")
        
        zip_path = self.deployment_dir / f"{self.package_name}.zip"
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zipf:
            for file_path in package_dir.rglob('*'):
                if file_path.is_file():
                    arc_path = file_path.relative_to(package_dir)
                    zipf.write(file_path, arc_path)
        
        return zip_path

if __name__ == "__main__":
    print("[CONFIG] Mimi定制版1.0 - 完整部署解决方案")
    print("=" * 60)
    
    packager = DeploymentPackager()
    
    print("[START] 开始创建部署包...")
    start_time = time.time()
    
    success = packager.create_deployment_package()
    
    end_time = time.time()
    elapsed_time = end_time - start_time
    
    if success:
        print(f"\n[OK] 部署包创建成功！")
        print(f"⏱️  耗时: {elapsed_time:.1f} 秒")
        print(f"📁 位置: {packager.deployment_dir / packager.package_name}.zip")
        
        print(f"\n📋 包含内容:")
        print(f"   • 核心程序文件 (sp.py + 优化模块)")
        print(f"   • videotrans完整目录") 
        print(f"   • 一键安装脚本 (Windows + Unix)")
        print(f"   • 环境检查工具")
        print(f"   • 依赖管理脚本")
        print(f"   • 用户文档和故障排除指南")
        print(f"   • 配置文件模板")
        
        print(f"\n[TIP] 使用方法:")
        print(f"   1. 解压部署包到目标机器")
        print(f"   2. 运行环境检查脚本")
        print(f"   3. 执行一键安装脚本")
        print(f"   4. 启动程序开始使用")
        
        print(f"\n[AIM] 部署特点:")
        print(f"   • 零配置安装")
        print(f"   • 跨平台支持")
        print(f"   • 自动化依赖管理")
        print(f"   • 智能错误诊断")
        print(f"   • 完整用户文档")
        
    else:
        print(f"\n[ERROR] 部署包创建失败！")
        print(f"⏱️  耗时: {elapsed_time:.1f} 秒")
    
    print(f"\n[OK] 部署解决方案处理完成！") 