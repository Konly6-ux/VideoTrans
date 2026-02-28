#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 最终依赖安装器
分步安装，避免依赖冲突
"""

import subprocess
import sys
import os
import urllib.request
from pathlib import Path

def fix_pip():
    """修复 pip 模块"""
    print("🔧 检测并修复 pip...")
    
    try:
        import pip
        print("✅ pip 模块可用")
        return True
    except ImportError:
        print("❌ pip 模块不可用，开始修复...")
    
    # 方法 1: 使用 ensurepip
    print("\n[方法 1] 尝试使用 ensurepip 修复...")
    try:
        subprocess.run([sys.executable, "-m", "ensurepip", "--default-pip"], check=True)
        print("✅ ensurepip 修复成功")
        return True
    except Exception as e:
        print(f"⚠️ ensurepip 修复失败: {e}")
    
    # 方法 2: 下载 get-pip.py
    print("\n[方法 2] 尝试下载 get-pip.py...")
    try:
        get_pip_url = "https://bootstrap.pypa.io/get-pip.py"
        get_pip_file = Path("get-pip.py")
        
        print(f"📥 正在下载: {get_pip_url}")
        urllib.request.urlretrieve(get_pip_url, get_pip_file)
        print("✅ 下载完成")
        
        print("🔧 正在安装 pip...")
        subprocess.run([sys.executable, str(get_pip_file)], check=True)
        print("✅ pip 安装成功")
        
        if get_pip_file.exists():
            get_pip_file.unlink()
        
        return True
    except Exception as e:
        print(f"⚠️ get-pip.py 修复失败: {e}")
    
    print("\n❌ 所有 pip 修复方法都失败了")
    return False

def install_package(package, description=""):
    """安装单个包"""
    if description:
        print(f"\n📦 安装 {description}...")
    else:
        print(f"\n📦 安装 {package}...")
    
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", package],
            check=True,
            capture_output=False
        )
        print(f"✅ {package} 安装成功")
        return True
    except subprocess.CalledProcessError:
        print(f"❌ {package} 安装失败")
        return False

def install_dependencies():
    """分步安装依赖"""
    print("\n" + "=" * 60)
    print("   VideoTrans 最终依赖安装器")
    print("=" * 60)
    print()
    
    # 修复 pip
    if not fix_pip():
        return False
    
    print()
    
    # 升级 pip
    print("📦 升级 pip、setuptools、wheel...")
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", "pip", "setuptools", "wheel"],
            check=True,
            capture_output=True
        )
        print("✅ 基础工具升级完成")
    except Exception as e:
        print(f"⚠️ 升级失败: {e}")
        print("   继续安装依赖...")
    
    print()
    print("=" * 60)
    print("   开始分步安装依赖")
    print("=" * 60)
    
    # 第1步：安装 NumPy（让 pip 自动选择版本）
    print("\n[步骤 1/6] 安装数值计算库...")
    install_package("numpy>=1.20.0", "NumPy")
    
    # 第2步：安装 PyTorch（CPU 版本，兼容性最好）
    print("\n[步骤 2/6] 安装 PyTorch...")
    print("⚠️ 安装 CPU 版本（如需 GPU 版本，请稍后手动安装）")
    install_package("torch>=2.0.0,<3.0.0", "PyTorch")
    install_package("torchaudio>=2.0.0,<3.0.0", "TorchAudio")
    install_package("torchvision>=0.15.0,<1.0.0", "TorchVision")
    
    # 第3步：安装 GUI 框架和数据库
    print("\n[步骤 3/6] 安装 GUI 框架和数据库...")
    install_package("PySide6>=6.6.0,<7.0.0", "PySide6")
    install_package("pymysql>=1.1.0", "PyMySQL")
    
    # 第4步：安装 TTS 和语音识别
    print("\n[步骤 4/6] 安装 TTS 和语音识别...")
    install_package("edge-tts>=7.0.0", "Edge TTS")
    install_package("faster-whisper>=1.0.0", "Faster Whisper")
    
    # 第5步：安装图像和音频处理
    print("\n[步骤 5/6] 安装图像和音频处理...")
    install_package("opencv-python>=4.8.0", "OpenCV")
    install_package("pydub>=0.25.0", "Pydub")
    install_package("librosa>=0.10.0", "Librosa")
    install_package("soundfile>=0.12.0", "SoundFile")
    
    # 第6步：安装其他依赖
    print("\n[步骤 6/6] 安装其他依赖...")
    other_packages = [
        "requests>=2.31.0",
        "aiohttp>=3.9.0",
        "websockets>=12.0",
        "certifi>=2024.0.0",
        "tqdm>=4.66.0",
        "colorama>=0.4.6",
        "zhconv>=1.4.0",
    ]
    
    for pkg in other_packages:
        install_package(pkg)
    
    print()
    print("=" * 60)
    print("   依赖安装完成")
    print("=" * 60)
    
    return True

def verify_installation():
    """验证安装"""
    print()
    print("=" * 60)
    print("   验证依赖安装")
    print("=" * 60)
    print()
    
    key_packages = {
        'PySide6': 'PySide6',
        'edge-tts': 'edge_tts',
        'PyTorch': 'torch',
        'NumPy': 'numpy',
        'OpenCV': 'cv2',
        'pydub': 'pydub',
        'aiohttp': 'aiohttp',
        'websockets': 'websockets',
        'certifi': 'certifi',
        'requests': 'requests',
        'faster-whisper': 'faster_whisper',
    }
    
    failed = []
    
    for name, module in key_packages.items():
        try:
            mod = __import__(module)
            version = getattr(mod, '__version__', '未知')
            print(f"✅ {name:20s} {version}")
        except ImportError:
            print(f"❌ {name:20s} 未安装")
            failed.append(name)
    
    print()
    
    # 检查 CUDA
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✅ CUDA 可用")
            print(f"   GPU 数量: {torch.cuda.device_count()}")
            print(f"   GPU 名称: {torch.cuda.get_device_name(0)}")
        else:
            print(f"⚠️ CUDA 不可用（已安装 CPU 版本）")
            print(f"   如需 GPU 加速，请运行:")
            print(f"   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121")
    except Exception as e:
        print(f"⚠️ 无法检测 CUDA: {e}")
    
    print()
    
    if failed:
        print(f"❌ {len(failed)} 个依赖未正确安装:")
        for pkg in failed:
            print(f"   • {pkg}")
        return False
    else:
        print("✅ 所有关键依赖已正确安装！")
        return True

def main():
    """主函数"""
    success = install_dependencies()
    
    if success:
        verify_installation()
    
    print()
    print("=" * 60)
    if success:
        print("   安装完成！")
        print()
        print("📋 下一步:")
        print("   1. 如需 GPU 加速，运行:")
        print("      pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121")
        print("   2. 运行 '自动检测并更新EdgeTTS.bat' 确保 Edge TTS 可用")
        print("   3. 运行 '启动主程序-源码模式.bat' 启动程序")
    else:
        print("   安装未完全成功，请检查错误信息")
    print("=" * 60)
    print()
    
    input("按回车键退出...")

if __name__ == "__main__":
    main()
