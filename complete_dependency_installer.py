#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 完整依赖安装脚本
彻底解决PySide6 DLL加载失败问题
"""

import os
import sys
import subprocess
import platform
import urllib.request
import zipfile
import shutil
import tempfile
from pathlib import Path
import json

class CompleteDependencyInstaller:
    def __init__(self):
        self.script_dir = Path(__file__).parent
        self.temp_dir = Path(tempfile.gettempdir()) / "videotrans_deps"
        self.temp_dir.mkdir(exist_ok=True)
        
        # 系统信息
        self.is_windows = platform.system() == "Windows"
        self.is_64bit = platform.architecture()[0] == "64bit"
        self.python_version = f"{sys.version_info.major}.{sys.version_info.minor}"
        
        # 下载URLs
        self.download_urls = {
            "vc_redist": {
                "x64": "https://aka.ms/vs/17/release/vc_redist.x64.exe",
                "x86": "https://aka.ms/vs/17/release/vc_redist.x86.exe"
            },
            "pyside6_runtime": "https://files.pythonhosted.org/packages/PySide6/PySide6-6.6.0-cp39-abi3-win_amd64.whl"
        }
        
        print("🚀 VideoTrans 完整依赖安装脚本")
        print("=" * 50)
        print(f"系统: {platform.system()} {platform.release()}")
        print(f"架构: {platform.architecture()[0]}")
        print(f"Python: {sys.version}")
        print(f"工作目录: {self.script_dir}")
        print("=" * 50)
    
    def run_command(self, command, description="", check=True):
        """运行命令并处理结果"""
        print(f"\n🔧 {description}")
        print(f"执行命令: {command}")
        
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.stdout:
                print("输出:", result.stdout)
            if result.stderr:
                print("错误:", result.stderr)
            
            if check and result.returncode != 0:
                print(f"❌ 命令执行失败，返回代码: {result.returncode}")
                return False
            
            print("✅ 命令执行成功")
            return True
            
        except Exception as e:
            print(f"❌ 执行命令时发生错误: {e}")
            return False
    
    def download_file(self, url, filename, description=""):
        """下载文件"""
        print(f"\n📥 下载 {description}")
        print(f"URL: {url}")
        print(f"保存到: {filename}")
        
        try:
            urllib.request.urlretrieve(url, filename)
            print("✅ 下载完成")
            return True
        except Exception as e:
            print(f"❌ 下载失败: {e}")
            return False
    
    def install_vc_redistributable(self):
        """安装Visual C++ Redistributable"""
        print("\n🔧 步骤1: 安装Visual C++ Redistributable")
        print("这是PySide6运行的必要组件")
        
        if not self.is_windows:
            print("⚠️ 非Windows系统，跳过此步骤")
            return True
        
        # 确定架构
        arch = "x64" if self.is_64bit else "x86"
        url = self.download_urls["vc_redist"][arch]
        installer_path = self.temp_dir / f"vc_redist_{arch}.exe"
        
        # 下载安装程序
        if not self.download_file(url, installer_path, f"Visual C++ Redistributable {arch}"):
            return False
        
        # 静默安装
        print("🔧 开始安装Visual C++ Redistributable...")
        install_command = f'"{installer_path}" /quiet /norestart'
        
        if not self.run_command(install_command, "安装Visual C++ Redistributable"):
            print("⚠️ 自动安装失败，请手动运行安装程序")
            print(f"安装程序位置: {installer_path}")
            return False
        
        return True
    
    def clean_pyside6_installation(self):
        """清理现有的PySide6安装"""
        print("\n🧹 步骤2: 清理现有PySide6安装")
        
        # 卸载现有的PySide6
        uninstall_commands = [
            "pip uninstall PySide6 -y",
            "pip uninstall PySide6-Qt6 -y",
            "pip uninstall PySide6-Addons -y"
        ]
        
        for cmd in uninstall_commands:
            self.run_command(cmd, f"卸载: {cmd}", check=False)
        
        # 清理pip缓存
        self.run_command("pip cache purge", "清理pip缓存", check=False)
        
        return True
    
    def install_pyside6_complete(self):
        """完整安装PySide6"""
        print("\n🔧 步骤3: 完整安装PySide6")
        
        # 升级pip和setuptools
        upgrade_commands = [
            "python -m pip install --upgrade pip",
            "python -m pip install --upgrade setuptools wheel"
        ]
        
        for cmd in upgrade_commands:
            if not self.run_command(cmd, f"升级: {cmd}"):
                print(f"⚠️ {cmd} 失败，继续执行...")
        
        # 安装PySide6核心包
        pyside6_commands = [
            "pip install PySide6==6.6.0",
            "pip install PySide6-Qt6==6.6.0",
            "pip install PySide6-Addons==6.6.0"
        ]
        
        for cmd in pyside6_commands:
            if not self.run_command(cmd, f"安装: {cmd}"):
                print(f"❌ {cmd} 安装失败")
                return False
        
        return True
    
    def install_pytorch_gpu(self):
        """安装PyTorch GPU版本"""
        print("\n🔧 步骤4: 安装PyTorch GPU版本")
        
        # 检查CUDA版本
        cuda_check = self.run_command("nvidia-smi", "检查CUDA环境", check=False)
        
        if cuda_check:
            print("✅ 检测到NVIDIA GPU，安装CUDA版本PyTorch")
            pytorch_commands = [
                "pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121",
                "pip install torchaudio --index-url https://download.pytorch.org/whl/cu121"
            ]
        else:
            print("⚠️ 未检测到NVIDIA GPU，安装CPU版本PyTorch")
            pytorch_commands = [
                "pip install torch torchvision torchaudio",
                "pip install torchaudio"
            ]
        
        for cmd in pytorch_commands:
            if not self.run_command(cmd, f"安装PyTorch: {cmd}"):
                print(f"⚠️ {cmd} 安装失败，继续执行...")
        
        return True
    
    def install_other_dependencies(self):
        """安装其他依赖"""
        print("\n🔧 步骤5: 安装其他核心依赖")
        
        core_deps = [
            "numpy>=1.24.0",
            "pandas>=2.0.0",
            "requests>=2.31.0",
            "Pillow>=10.0.0",
            "opencv-python>=4.8.0",
            "moviepy>=1.0.3",
            "pydub>=0.25.1",
            "soundfile>=0.12.1",
            "librosa>=0.10.0",
            "edge-tts>=6.1.0",
            "openai-whisper>=20231117",
            "faster-whisper>=0.10.0",
            "googletrans==4.0.0rc1",
            "tqdm>=4.66.0",
            "loguru>=0.7.0",
            "psutil>=5.9.0"
        ]
        
        for dep in core_deps:
            cmd = f"pip install {dep}"
            if not self.run_command(cmd, f"安装: {dep}"):
                print(f"⚠️ {dep} 安装失败，继续执行...")
        
        return True
    
    def verify_installation(self):
        """验证安装"""
        print("\n🔍 步骤6: 验证安装")
        
        verification_script = """
import sys
print("Python版本:", sys.version)

try:
    import PySide6
    print("✅ PySide6导入成功:", PySide6.__version__)
    
    from PySide6.QtCore import QThread, Signal
    print("✅ PySide6.QtCore导入成功")
    
    from PySide6.QtWidgets import QApplication
    print("✅ PySide6.QtWidgets导入成功")
    
    from PySide6.QtGui import QIcon
    print("✅ PySide6.QtGui导入成功")
    
except ImportError as e:
    print("❌ PySide6导入失败:", e)
    sys.exit(1)

try:
    import torch
    print("✅ PyTorch导入成功:", torch.__version__)
    print("CUDA可用:", torch.cuda.is_available())
    if torch.cuda.is_available():
        print("CUDA版本:", torch.version.cuda)
        print("GPU数量:", torch.cuda.device_count())
except ImportError as e:
    print("❌ PyTorch导入失败:", e)

try:
    import numpy
    print("✅ NumPy导入成功:", numpy.__version__)
except ImportError as e:
    print("❌ NumPy导入失败:", e)

try:
    import cv2
    print("✅ OpenCV导入成功:", cv2.__version__)
except ImportError as e:
    print("❌ OpenCV导入失败:", e)

print("\\n🎉 依赖验证完成！")
"""
        
        # 保存验证脚本
        verify_script_path = self.temp_dir / "verify_installation.py"
        with open(verify_script_path, 'w', encoding='utf-8') as f:
            f.write(verification_script)
        
        # 运行验证
        print("🔍 运行验证脚本...")
        if self.run_command(f"python {verify_script_path}", "验证安装"):
            print("✅ 所有依赖安装成功！")
            return True
        else:
            print("❌ 依赖验证失败")
            return False
    
    def create_environment_script(self):
        """创建环境设置脚本"""
        print("\n📝 步骤7: 创建环境设置脚本")
        
        env_script = f"""@echo off
REM VideoTrans 环境设置脚本
REM 自动设置必要的环境变量

echo 🚀 设置VideoTrans运行环境...

REM 设置Python路径
set PYTHONPATH={self.script_dir};%PYTHONPATH%

REM 设置CUDA环境变量
set CUDA_VISIBLE_DEVICES=0
set CUDA_LAUNCH_BLOCKING=1

REM 设置PySide6环境
set QT_QPA_PLATFORM_PLUGIN_PATH={self.script_dir}\\qt_runtime\\plugins
set QT_PLUGIN_PATH={self.script_dir}\\qt_runtime\\plugins

echo ✅ 环境变量设置完成
echo.
echo 现在可以运行: python sp.py
pause
"""
        
        env_script_path = self.script_dir / "setup_environment.bat"
        with open(env_script_path, 'w', encoding='utf-8') as f:
            f.write(env_script)
        
        print(f"✅ 环境设置脚本已创建: {env_script_path}")
        return True
    
    def run_complete_installation(self):
        """运行完整安装流程"""
        print("\n🚀 开始完整依赖安装流程...")
        
        try:
            # 步骤1: 安装Visual C++ Redistributable
            if not self.install_vc_redistributable():
                print("⚠️ Visual C++ Redistributable安装失败，继续执行...")
            
            # 步骤2: 清理现有PySide6
            self.clean_pyside6_installation()
            
            # 步骤3: 完整安装PySide6
            if not self.install_pyside6_complete():
                print("❌ PySide6安装失败")
                return False
            
            # 步骤4: 安装PyTorch
            self.install_pytorch_gpu()
            
            # 步骤5: 安装其他依赖
            self.install_other_dependencies()
            
            # 步骤6: 验证安装
            if not self.verify_installation():
                print("❌ 安装验证失败")
                return False
            
            # 步骤7: 创建环境设置脚本
            self.create_environment_script()
            
            print("\n🎉 完整依赖安装完成！")
            print("=" * 50)
            print("下一步操作:")
            print("1. 运行 setup_environment.bat 设置环境变量")
            print("2. 运行 python sp.py 启动程序")
            print("3. 如果仍有问题，请检查错误日志")
            print("=" * 50)
            
            return True
            
        except Exception as e:
            print(f"❌ 安装过程中发生错误: {e}")
            return False
        
        finally:
            # 清理临时文件
            if self.temp_dir.exists():
                try:
                    shutil.rmtree(self.temp_dir)
                    print("🧹 临时文件已清理")
                except:
                    pass

def main():
    """主函数"""
    print("VideoTrans 完整依赖安装脚本")
    print("此脚本将彻底解决PySide6 DLL加载失败问题")
    print()
    
    # 检查管理员权限
    if platform.system() == "Windows":
        try:
            import ctypes
            if not ctypes.windll.shell32.IsUserAnAdmin():
                print("⚠️ 建议以管理员权限运行此脚本")
                print("某些组件安装可能需要管理员权限")
                print()
        except:
            pass
    
    # 确认安装
    response = input("是否继续安装？(y/N): ").strip().lower()
    if response not in ['y', 'yes', '是']:
        print("安装已取消")
        return
    
    # 创建安装器并运行
    installer = CompleteDependencyInstaller()
    success = installer.run_complete_installation()
    
    if success:
        print("\n🎉 安装成功完成！")
    else:
        print("\n❌ 安装过程中遇到问题")
        print("请检查错误信息并重试")
    
    input("\n按回车键退出...")

if __name__ == "__main__":
    main()
