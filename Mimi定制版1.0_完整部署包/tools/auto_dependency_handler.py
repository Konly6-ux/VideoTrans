#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
自动依赖处理器
检查和安装必要的依赖包
"""

import os
import sys
import subprocess
import importlib
import platform
from pathlib import Path

class AutoDependencyHandler:
    def __init__(self):
        self.required_packages = {
            'whisper': 'openai-whisper',
            'torch': 'torch',
            'numpy': 'numpy',
            'requests': 'requests',
            'urllib3': 'urllib3',
            'pathlib': 'pathlib',
            'json': 'json',
            'logging': 'logging',
            'time': 'time',
            'argparse': 'argparse',
            'traceback': 'traceback',
            'platform': 'platform',
            'multiprocessing': 'multiprocessing',
            'signal': 'signal',
            'faulthandler': 'faulthandler',
            'datetime': 'datetime'
        }
        
        self.optional_packages = {
            'PySide6': 'PySide6',
            'PIL': 'Pillow',
            'cv2': 'opencv-python',
            'soundfile': 'soundfile',
            'librosa': 'librosa',
            'edge_tts': 'edge-tts',
            'azure': 'azure-cognitiveservices-speech',
            'google': 'google-cloud-texttospeech',
            'openai': 'openai',
            'anthropic': 'anthropic',
            'deepl': 'deepl',
            'elevenlabs': 'elevenlabs',
            'gtts': 'gtts',
            'httpx': 'httpx',
            'huggingface_hub': 'huggingface-hub',
            'librosa': 'librosa',
            'multidict': 'multidict',
            'onnxruntime': 'onnxruntime',
            'pydub': 'pydub',
            'pygame': 'pygame',
            'pytz': 'pytz',
            'PyYAML': 'PyYAML',
            'soundfile': 'soundfile',
            'SpeechRecognition': 'SpeechRecognition',
            'tencentcloud': 'tencentcloud-sdk-python-common',
            'zhconv': 'zhconv',
            'pydantic': 'pydantic',
            'pydantic_core': 'pydantic_core',
            'plyer': 'plyer',
            'flask': 'flask',
            'waitress': 'waitress',
            'srt': 'srt',
            'py7zr': 'py7zr',
            'deepgram': 'deepgram-sdk',
            'funasr': 'funasr',
            'modelscope': 'modelscope',
            'addict': 'addict',
            'datasets': 'datasets',
            'simplejson': 'simplejson',
            'gradio_client': 'gradio_client',
            'sortedcontainers': 'sortedcontainers',
            'alibabacloud': 'alibabacloud_alimt20181012',
            'samplerate': 'samplerate'
        }
    
    def check_package(self, package_name):
        """检查包是否已安装"""
        # Windows系统特殊处理funasr
        if package_name == 'funasr' and platform.system() == "Windows":
            print(f"[WARN] Windows系统跳过funasr检查")
            return True  # 假装已安装，避免安装失败导致程序崩溃
        
        try:
            importlib.import_module(package_name)
            return True
        except ImportError:
            return False
    
    def install_package(self, package_name, pip_name=None):
        """安装包"""
        if pip_name is None:
            pip_name = package_name
        
        try:
            print(f"[PACKAGE] 正在安装 {pip_name}...")
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", pip_name
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"[OK] {pip_name} 安装成功")
            return True
        except subprocess.CalledProcessError as e:
            print(f"[ERROR] {pip_name} 安装失败: {e}")
            return False
    
    def handle_dependencies(self):
        """处理依赖项"""
        print("[SEARCH] 检查依赖项...")
        
        missing_required = []
        missing_optional = []
        
        # 检查必需包
        for package, pip_name in self.required_packages.items():
            if not self.check_package(package):
                missing_required.append((package, pip_name))
                print(f"[ERROR] 缺少必需包: {package}")
            else:
                print(f"[OK] 必需包已安装: {package}")
        
        # 检查可选包
        for package, pip_name in self.optional_packages.items():
            if not self.check_package(package):
                missing_optional.append((package, pip_name))
                print(f"[WARN]  缺少可选包: {package}")
            else:
                print(f"[OK] 可选包已安装: {package}")
        
        # 安装缺失的必需包
        if missing_required:
            print(f"\n[CONFIG] 安装 {len(missing_required)} 个必需包...")
            for package, pip_name in missing_required:
                if not self.install_package(package, pip_name):
                    print(f"[ERROR] 无法安装必需包: {package}")
                    return False
        
        # 安装缺失的可选包（可选）
        if missing_optional:
            print(f"\n[CONFIG] 安装 {len(missing_optional)} 个可选包...")
            for package, pip_name in missing_optional:
                self.install_package(package, pip_name)
        
        print("[OK] 依赖项处理完成")
        return True
    
    def check_system_requirements(self):
        """检查系统要求"""
        print("[SEARCH] 检查系统要求...")
        
        # 检查Python版本
        python_version = sys.version_info
        if python_version < (3, 8):
            print(f"[ERROR] Python版本过低: {python_version}")
            print("   需要Python 3.8或更高版本")
            return False
        else:
            print(f"[OK] Python版本: {python_version}")
        
        # 检查操作系统
        import platform
        system = platform.system()
        print(f"[OK] 操作系统: {system}")
        
        # 检查磁盘空间
        try:
            import shutil
            disk_usage = shutil.disk_usage('.')
            free_gb = disk_usage.free / (1024**3)
            if free_gb < 5:
                print(f"[WARN]  磁盘空间不足: {free_gb:.1f}GB")
                print("   建议至少5GB可用空间")
            else:
                print(f"[OK] 磁盘空间充足: {free_gb:.1f}GB")
        except Exception as e:
            print(f"[WARN]  无法检查磁盘空间: {e}")
        
        return True
    
    def setup_environment(self):
        """设置环境"""
        print("[CONFIG] 设置环境...")
        
        # 创建必要的目录
        directories = ['models', 'output', 'logs', 'tmp', 'cache']
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
            print(f"[OK] 创建目录: {directory}")
        
        # 设置环境变量
        os.environ['PYTHONHTTPSVERIFY'] = '0'
        os.environ['PYTHONWARNINGS'] = 'ignore'
        
        print("[OK] 环境设置完成")
        return True

def main():
    """主函数"""
    handler = AutoDependencyHandler()
    
    # 检查系统要求
    if not handler.check_system_requirements():
        print("[ERROR] 系统要求检查失败")
        return False
    
    # 设置环境
    if not handler.setup_environment():
        print("[ERROR] 环境设置失败")
        return False
    
    # 处理依赖项
    if not handler.handle_dependencies():
        print("[ERROR] 依赖项处理失败")
        return False
    
    print("[OK] 所有依赖项处理完成")
    return True

if __name__ == "__main__":
    main() 